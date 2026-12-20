from pathlib import Path
import sys, os, json, subprocess as sp, shutil
P=Path(__file__).resolve().parents[1]
os.chdir(P)
sys.path.insert(0,str(P/'cache/lib'))
def load(name='config.json'): return json.loads(Path(name).read_text(encoding='utf-8-sig'))
def save(name,data): Path(name).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def blender():
    if os.getenv('BLENDER'): return os.environ['BLENDER']
    if shutil.which('blender'): return 'blender'
    return str(sorted((Path(os.environ['ProgramFiles'])/'Blender Foundation').glob('*/blender.exe'))[-1])
def source():return next(P.parent.glob('InShot_20261218_132029585.mp4'))
def probe(f):return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',f]))
def audit():
    from importlib import metadata
    import moderngl
    c=moderngl.create_standalone_context()
    rows=[sys.version,'OpenGL: '+c.info['GL_RENDERER']]
    c.release()
    for cmd in ([blender(),'--version'],['ffmpeg','-version'],['ffprobe','-version']):
        rows.append(str(shutil.which(cmd[0]))+' | '+sp.check_output(cmd,text=True).splitlines()[0])
    for p in Path('requirements.txt').read_text(encoding='utf-8-sig').split()+['librosa','rembg']:
        p=p.split('>=')[0]
        try: rows.append(p+' '+metadata.version(p))
        except: rows.append(p+' unavailable. Using SciPy flux and direct ONNX/GrabCut matting.')
    rows.append(sp.check_output([blender(),'-b','--factory-startup','--python-expr',"import bpy;p=bpy.context.preferences.addons['cycles'].preferences;p.refresh_devices();print([(d.name,d.type) for d in p.devices])"],text=True))
    Path('logs/env_report.txt').write_text('\n'.join(rows),encoding='utf8')
if __name__=='__main__':audit()

