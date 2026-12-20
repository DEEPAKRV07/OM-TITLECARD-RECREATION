"""Optional matched-pose material overrides for a rebuild. Preserve the master atlas and geometry."""
from common import *
def assemble():
    from silver import register
    import cv2
    cfg=load()
    overrides=cfg['assets'].get('portrait_overrides',{})
    meta=load('assets/atelier/registration.json')
    for tag,filename in overrides.items():
        if tag not in meta:raise ValueError('Unknown pose '+tag)
        if not filename:continue
        from PIL import Image
        with Image.open(filename) as src,Image.open(Path('assets/raw')/meta[tag]['source']) as original:
            if src.size!=original.size:raise ValueError(f'{tag} needs the same framing and size as {original.size}')
        src=cv2.imread('assets/meshes/'+tag+'.png',0)
        dst=Path('assets/variants');dst.mkdir(exist_ok=True)
        assert cv2.imwrite(str(dst/(tag+'.png')),register(tag,src,filename))
if __name__=='__main__':assemble()
