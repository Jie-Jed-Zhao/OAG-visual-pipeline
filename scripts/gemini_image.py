"""Generate one PNG with the Gemini Developer API."""

import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
from io import BytesIO
import json
import logging
import os
from pathlib import Path
import sys


DEFAULT_MODEL = "gemini-3.1-flash-lite-image"
API_VERSION = "v1beta"
INPUT_MIME = {"PNG": "image/png", "JPEG": "image/jpeg", "WEBP": "image/webp"}
PRICING_URL = "https://ai.google.dev/gemini-api/docs/pricing#gemini-3.1-flash-lite-image"


def estimate_usd(model, image_size, usage, image_count):
    if model != DEFAULT_MODEL or image_size != "1K" or not image_count:
        return None
    input_tokens = usage.get("prompt_token_count")
    output_tokens = usage.get("candidates_token_count")
    details = usage.get("candidates_tokens_details") or []
    image_tokens = sum((item.get("token_count") or 0) for item in details if item.get("modality") == "IMAGE")
    text_tokens = sum((item.get("token_count") or 0) for item in details if item.get("modality") == "TEXT")
    thinking_tokens = usage.get("thoughts_token_count") or 0
    return {
        "amount": round(
            (image_tokens * 30 if image_tokens else image_count * 33_600)
            / 1_000_000
            + ((input_tokens or 0) * 0.25 + (text_tokens + thinking_tokens) * 1.50) / 1_000_000,
            8,
        ),
        "output_image_basis": "reported_tokens" if image_tokens else "listed_1k_unit_price",
        "partial": input_tokens is None or output_tokens != image_tokens + text_tokens,
        "source": PRICING_URL,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default=DEFAULT_MODEL, help="Gemini model ID")
    parser.add_argument("--check-model", action="store_true", help="Fetch model metadata only")
    parser.add_argument("--prompt", help="Generation or editing instructions")
    parser.add_argument("--reference", type=Path, help="Reference PNG, JPEG, or WebP")
    parser.add_argument("--output", type=Path, help="New output .png path")
    parser.add_argument("--image-size", default="1K", choices=("512", "1K", "2K", "4K"))
    parser.add_argument("--aspect-ratio", default="1:1")
    args = parser.parse_args()
    args.model = args.model.removeprefix("models/")
    if args.check_model:
        if args.prompt is not None or args.reference is not None or args.output is not None:
            parser.error("--check-model cannot be combined with generation inputs")
    elif not (args.prompt and args.prompt.strip() and args.output and args.output.suffix.lower() == ".png"):
        parser.error("generation requires a nonblank --prompt and a new .png --output")
    elif args.model in (DEFAULT_MODEL, "gemini-2.5-flash-image") and args.image_size != "1K":
        parser.error("the selected model requires --image-size 1K")

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        parser.exit(1, "GEMINI_API_KEY is missing from the process environment.\n")

    from google import genai
    from google.genai import errors, types
    from PIL import Image

    logging.disable(logging.CRITICAL)
    http_options = types.HttpOptions(
        base_url="https://generativelanguage.googleapis.com",
        api_version=API_VERSION,
        timeout=120_000,
        retry_options=types.HttpRetryOptions(attempts=1),
        client_args={"follow_redirects": False},
    )
    stage = "configure_client"
    metadata = None
    record = {}
    try:
        with genai.Client(api_key=api_key, enterprise=False, http_options=http_options) as client:
            if args.check_model:
                stage = "get_model"
                model = client.models.get(model=args.model)
                print(json.dumps({"name": model.name, "supported_actions": model.supported_actions}))
                return 0

            stage = "prepare_generation"
            output = args.output
            metadata_path = output.with_suffix(".json")
            if output.exists():
                raise FileExistsError("Output already exists")
            parts = [types.Part.from_text(text=args.prompt)]
            reference = None
            if args.reference:
                data = args.reference.read_bytes()
                with Image.open(BytesIO(data)) as source:
                    mime_type = INPUT_MIME.get(source.format)
                    source.verify()
                if mime_type is None:
                    raise ValueError("Unsupported reference image format")
                parts.append(types.Part.from_bytes(data=data, mime_type=mime_type))
                reference = {
                    "path": str(args.reference),
                    "mime_type": mime_type,
                    "bytes": len(data),
                    "sha256": hashlib.sha256(data).hexdigest(),
                }

            image_config = types.ImageConfig(aspect_ratio=args.aspect_ratio, image_size=args.image_size)
            if args.model == "gemini-2.5-flash-image":
                image_config = types.ImageConfig(aspect_ratio=args.aspect_ratio)
            config = types.GenerateContentConfig(response_modalities=["IMAGE"], image_config=image_config)
            output.parent.mkdir(parents=True, exist_ok=True)
            metadata = metadata_path.open("x+", encoding="utf-8")
            record = {
                "started_at_utc": datetime.now(timezone.utc).isoformat(),
                "status": "dispatching",
                "sdk_version": version("google-genai"),
                "api_version": API_VERSION,
                "model": args.model,
                "prompt": args.prompt,
                "reference": reference,
                "output_path": str(output),
                "config": config.model_dump(mode="json", exclude_none=True),
                "http_attempt_limit": 1,
                "generate_content_calls": 1,
            }
            json.dump(record, metadata, ensure_ascii=False, indent=2)
            metadata.flush()

            stage = "generate_content"
            response = client.models.generate_content(model=args.model, contents=parts, config=config)
            stage = "save_response"
            usage = response.usage_metadata.model_dump(mode="json", exclude_none=True) if response.usage_metadata else {}
            image_parts = [
                part.inline_data for part in (response.parts or [])
                if not part.thought and part.inline_data and part.inline_data.data
                and (part.inline_data.mime_type or "").startswith("image/")
            ]
            record.update(
                response_id=response.response_id,
                model_version=response.model_version,
                usage=usage,
                finish_reasons=[str(candidate.finish_reason) for candidate in (response.candidates or [])],
                prompt_block_reason=str(response.prompt_feedback.block_reason) if response.prompt_feedback else None,
                images_returned=len(image_parts),
                estimated_cost_usd=estimate_usd(args.model, args.image_size, usage, len(image_parts)),
            )
            if not image_parts:
                raise ValueError("Response contains no image")
            blob = image_parts[0]
            with Image.open(BytesIO(blob.data)) as generated:
                generated.load()
                width, height = generated.size
                png = blob.data
                if generated.format != "PNG":
                    encoded = BytesIO()
                    generated.save(encoded, format="PNG")
                    png = encoded.getvalue()
            with output.open("xb") as stream:
                stream.write(png)
            record.update(
                status="success",
                image={
                    "response_mime_type": blob.mime_type,
                    "width": width,
                    "height": height,
                    "bytes": len(png),
                    "sha256": hashlib.sha256(png).hexdigest(),
                },
            )
    except Exception as exc:
        failure = {"stage": stage, "type": type(exc).__name__}
        if isinstance(exc, errors.APIError) and isinstance(exc.code, int):
            failure["http_status"] = exc.code
        record.update(status="failed", error=failure)
        # SDK errors can contain request details. Report only the exception class and HTTP status.
        print(json.dumps(failure), file=sys.stderr)
        return 1
    finally:
        if metadata is not None:
            with metadata:
                metadata.seek(0)
                json.dump(record, metadata, ensure_ascii=False, indent=2)
                metadata.write("\n")
                metadata.truncate()

    print(json.dumps({"output": str(output), "metadata": str(metadata_path)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
