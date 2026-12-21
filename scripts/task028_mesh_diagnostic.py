"""Explicit historical mesh diagnostic. Rebuilding writes Task028 production outputs."""
import argparse
import runpy
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rebuild', action='store_true', required=True,
                        help='Run the original Task028 build before inspecting meshes')
    parser.parse_args()
    state = runpy.run_path(str(Path(__file__).with_name('task028.py')))
    for key, _ in state['pl']:
        if not key or key.startswith('R'):
            continue
        _, sprite, mesh = state['get'](key)
        atlas = sprite.m_SpriteAtlas.deref_parse_as_object()
        tri = mesh.get_triangles()[0][0]
        x, y, z = (complex(*mesh.m_Vertices[v][:2]) for v in tri)
        print(key, ((y-x).conjugate()*(z-x)).imag > 0, mesh.m_Vertices[0],
              mesh.m_UV0[0], sprite.m_RD.m_SubMeshes[0].indexCount)
        for obj in (sprite, atlas):
            reader = obj.object_reader
            raw = reader.get_raw_data()
            obj.save()
            print(len(raw), reader.get_raw_data() == raw, reader.data == raw)


if __name__ == '__main__':
    main()
