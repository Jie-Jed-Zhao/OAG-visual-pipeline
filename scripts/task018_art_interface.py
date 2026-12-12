"""Small reusable Task018 PNG validator and alpha-preserving BC3 block encoder.
No I/O except explicitly supplied PNG paths. Does not patch packages itself.
"""
import etcpak,texture2ddecoder,struct
from PIL import Image

def load_art(original_path, editable_mask_path, art_path):
    original=Image.open(original_path);mask=Image.open(editable_mask_path);art=Image.open(art_path)
    if original.mode!='RGBA' or art.mode!='RGBA' or mask.mode!='L':raise ValueError('Require RGBA PNG and L mask')
    if art.size!=original.size or mask.size!=original.size:raise ValueError('Logical canvas size changed')
    if original.getchannel('A').tobytes()!=art.getchannel('A').tobytes():raise ValueError('Alpha changed')
    if any(a!=b and not m for a,b,m in zip(original.get_flattened_data(),art.get_flattened_data(),mask.get_flattened_data())):raise ValueError('RGB changed outside editable mask')
    return art

def encode_rgb_block(original_bc3_block, rgba_4x4):
    if len(original_bc3_block)!=16 or rgba_4x4.mode!='RGBA' or rgba_4x4.size!=(4,4):raise ValueError('Require one BC3 block and 4x4 RGBA pixels')
    pixels=[p[:3] for p in rgba_4x4.get_flattened_data()]
    def evaluate(rgb):
        result=original_bc3_block[:8]+rgb
        decoded=Image.frombytes('RGBA',(4,4),texture2ddecoder.decode_bc3(result,4,4),'raw','BGRA')
        errors=[abs(p[i]-q[i]) for p,q in zip(pixels,decoded.get_flattened_data()) for i in range(3)]
        return result,errors
    result,errors=evaluate(etcpak.compress_bc3(rgba_4x4.tobytes(),4,4)[8:])
    if max(errors)>32:
        # Small bounded fallback: fit endpoints along the farthest RGB pair.
        # Unlike channel-wise extrema, this handles negatively correlated colors.
        c0,c1=max(((p,q) for p in pixels for q in pixels),key=lambda pair:sum((pair[0][i]-pair[1][i])**2 for i in range(3)))
        pack=lambda p:(round(p[0]*31/255)<<11)|(round(p[1]*63/255)<<5)|round(p[2]*31/255)
        e0,e1=sorted((pack(c0),pack(c1)),reverse=True)
        unpack=lambda v:(((v>>11)&31)*255//31,((v>>5)&63)*255//63,(v&31)*255//31)
        a,b=unpack(e0),unpack(e1)
        palette=[a,b,tuple((2*a[i]+b[i])//3 for i in range(3)),tuple((a[i]+2*b[i])//3 for i in range(3))]
        selectors=sum(min(range(4),key=lambda j:sum((p[k]-palette[j][k])**2 for k in range(3)))<<(2*i) for i,p in enumerate(pixels))
        alternate,err=evaluate(struct.pack('<HHI',e0,e1,selectors))
        if max(err)<max(errors):result,errors=alternate,err
    # A quality gate, not a promise that arbitrary artwork fits a BC3 palette.
    if max(errors)>32:raise ValueError('BC3 RGB error exceeds per-channel max32 gate')
    return result
