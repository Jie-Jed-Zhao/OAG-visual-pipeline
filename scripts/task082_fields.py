"""Focused typed check of the two apparent secondary references and variable Sprite offsets."""
from task082_base import *
def inspect_fields(pkg):
    result={}
    for code in [1631,1598,1776,2291,2313,1562,2136,2288]:
        o=pkg.obj[key(code)]
        raw=o.get_raw_data()
        d=o.read_typetree()
        rd=d['m_RD']
        t=rd['texture']
        pos=raw.index(struct.pack('<iq',t['m_FileID'],t['m_PathID'])) if t['m_PathID'] else None
        group=rd['m_SubMeshes'][0]
        row=dict(name=d['m_Name'],primary=t,offset=pos,vertexCount=group['vertexCount'],firstVertex=group['firstVertex'],
            alpha=rd['alphaTexture'],secondary=len(rd['secondaryTextures']),firstByte=group['firstByte'],indexCount=group['indexCount'],
            atlas=pkg.ref(key(code),o.read().m_SpriteAtlas),actualTexture=pkg.sprite(key(code))[2],
            words=struct.unpack_from('<9I',raw,180 if code==2136 else pos+28))
        result[key(code)]=row
    return result
if __name__=='__main__':
    h=package(P)
    assert identity(h)==PARENT
    print(json.dumps(inspect_fields(Package(P,h))))
