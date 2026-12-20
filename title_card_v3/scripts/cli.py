"""Rebuild Deepak from config.json. Run from any working directory."""
from common import *
import argparse,importlib.util

def run(args):
    print(' '.join(map(str,args)),flush=True);sp.run(args,check=True)
def before():
    for name in ['assets/raw','assets/audio','assets/cutouts','assets/depth','assets/qa','assets/fx','cache','logs','output/final/stills','output/preview','analysis/ref_frames','blender_project/cast']:
        Path(name).mkdir(exist_ok=True,parents=True)
    if not (shutil.which('ffmpeg') and shutil.which('ffprobe')):raise RuntimeError('Add FFmpeg and FFprobe to PATH.')
    try: blender()
    except Exception as e:raise RuntimeError('Set BLENDER to the path to blender.exe.') from e
    for name in ['numpy','scipy','PIL','cv2','onnxruntime','moderngl','uharfbuzz','trimesh','skimage','fast_simplification','networkx']:
        if importlib.util.find_spec(name) is None:
            run([sys.executable,'-m','pip','install','-r','requirements.txt','--target','cache/lib','--upgrade'])
            break
    if not (list(Path('cache/gpu').glob('moderngl/*.pyd')) or list(Path('cache/gpu').glob('moderngl/*.so'))):
        data=sp.check_output([blender(),'-b','--factory-startup','--python-expr',"import sys;print('ABI='+str(sys.version_info.major)+'.'+str(sys.version_info.minor))"],text=True)
        abi=next(v[4:]for v in data.splitlines()if v.startswith('ABI='))
        run([sys.executable,'-m','pip','install','--target','cache/gpu','--only-binary=:all:','--python-version',abi,'moderngl','glcontext','Pillow'])
def backend(script,*args,existing=True):
    cmd=[blender(),'-b']+(['blender_project/title_card_master.blend'] if existing else ['--factory-startup'])
    run(cmd+['--python-exit-code','1','-P','scripts/blender/'+script+'.py','--',*args])

def prep():
    from typography import build
    from weather import weather
    audit()
    if not Path('assets/audio/score.wav').exists() and load()['audio']['path']=='auto':
        run(['ffmpeg','-loglevel','error','-y','-i',str(source()),'-vn','-c:a','pcm_s24le','assets/audio/score.wav'])
    if not Path('assets/fx/bolt2.png').exists():weather()
    for tag in load('assets/atelier/registration.json'):
        if not Path('assets/meshes/'+tag+'.npz').exists():
            run([sys.executable,'scripts/sculpt.py',tag])
    from variant import assemble
    assemble()
    build()
    target=Path('blender_project/title_card_master.blend')
    if target.exists():shutil.copy2(target,'cache/before_rebuild.blend')
    backend('build_scene',existing=False)
    backend('cast_library')
def preview():
    from qa import check,pairs,grid,edge
    backend('render','stills')
    pairs();grid();edge()
    backend('render','preview')
    path='output/preview/preview_720p.mp4'
    check(path)
    from inspection import collect
    from check_blocks import scan
    collect(path,'preview');scan(path,'preview')
def render():
    from qa import check
    backend('render','master')
    for filename in ['title_card_4k_master.mp4','title_card_universal_1080p.mp4']:
        path=Path('output/final')/filename
        check(path)
        from check_blocks import scan
        hits=scan(path,'master' if '4k' in filename else 'universal')
        if hits:print('Review pale regions',hits[:8])
    from inspection import collect
    from reel_sheet import proof
    collect('output/final/title_card_universal_1080p.mp4','universal');proof()
    if load()['project']['fps']==60 and load()['audio']['beats']['end']>=28:
        from compare import faces
        faces(True)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['prep','preview','render','export-glb','all'])
    parser.add_argument('--use-blend',action='store_true',help='Use saved scene without rebuilding geometry or prepared images')
    args=parser.parse_args();before()
    if not args.use_blend or args.action=='prep':prep()
    backend('check_rail')
    if args.action in ['preview','all']:preview()
    if args.action in ['render','all']:render()
    if args.action in ['export-glb','all']:
        backend('export_glb');backend('verify')
    print('Complete. See output and logs.')
if __name__=='__main__':main()

