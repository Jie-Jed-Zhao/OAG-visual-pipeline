"""Inspect existing Task028 atlas and mesh metadata without running production."""
from pathlib import Path


def main():
    import UnityPy
    from UnityPy.helpers.MeshHelper import MeshHandler

    package = Path(__file__).resolve().parents[1] / 'artifacts/task028/package'
    for index, ids in [(1, (1796,)), (2, (1422, 2130))]:
        data = (package / f'sharedassets{index}.assets').read_bytes()
        assets = UnityPy.load(data).file
        for pid in ids:
            obj = assets.objects[pid]
            sprite = obj.read()
            atlas = sprite.m_SpriteAtlas.deref_parse_as_object()
            rects = dict(atlas.m_RenderDataMap)
            print(f'S{index}:{pid}', 'atlas', sprite.m_SpriteAtlas.m_PathID)
            for pointer in atlas.m_PackedSprites:
                key = pointer.deref_parse_as_object().m_RenderDataKey
                rect = rects[key].textureRect
                print(pointer.m_PathID, *(round(x) for x in
                                          (rect.x, rect.y, rect.width, rect.height)))
            rd = sprite.m_RD
            mesh = MeshHandler(rd, obj.version)
            mesh.process()
            print(rd.m_VertexData.m_Channels, type(rd.m_VertexData.m_DataSize),
                  type(rd.m_IndexBuffer), mesh.get_triangles()[0][:2], obj.byte_start)
            print(rd.textureRect, rd.atlasRectOffset)


if __name__ == '__main__':
    main()
