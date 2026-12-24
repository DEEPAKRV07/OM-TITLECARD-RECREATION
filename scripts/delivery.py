"""Check the archival baseline, export inventory, and technical delivery constraints."""
from common import *
import hashlib,struct
def sha(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def original():
    m=load('../backups/v1_manifest.json')
    assert sha('../backups/title_card_v1.zip')==m['sha256']
    drift=[f for f,checksum in m['files'].items() if not (P.parent/f).exists() or sha(P.parent/f)!=checksum]
    check=dict(archive_sha256=m['sha256'],matched=len(m['files'])-len(drift),modified=drift)
    print(check)
    save('logs/frozen_v1.json',check)
def seal():
    c=load('config.json');fps=c['project']['fps'];frames=round(fps*c['audio']['beats']['end'])
    clips=sorted(Path('output/final').glob('*.mp4'));assert len(clips)==2
    reports={}
    for path in clips:
        q=load('logs/'+path.stem+'_qa.json')
        assert q['frames_decoded']==frames and q['audio_lag_s']==0
        assert q['faststart'] and not q['near_black_active'] and not q['static_active_pairs']
        assert q['final_black']<1 and all(a['solid_border_pixels']==0 for a in q['matte_checks'].values())
        fix=load('logs/'+('master' if '4k' in path.name else 'universal')+'_blocks.json')
        assert fix['decoded']==frames and not fix['events']
        reports[path.name]=dict(video=q['video'],audio=q['audio'],lag=q['audio_lag_s'],frames=frames,sha256=sha(path))
    result=load('logs/scene_validation.json')
    assert not result['unpacked'] and result['imported_cameras']==1
    assert len(result['finale_cast'])==1+len(c['assets']['finale_flank_slots'])
    with open('output/final/title_card_scene.glb','rb') as f:
        magic,ver,size,js,kind=struct.unpack('<4s4I',f.read(20));g=json.loads(f.read(js))
        assert len(g['animations'])==len(g['cameras'])==1
        assert all('bufferView' in image for image in g['images'])
        portable={k:len(g[k])for k in ['meshes','materials','animations','cameras','images']}
        times=[g['accessors'][s['input']]['max'][0] for s in g['animations'][0]['samplers']]
        portable['animation_end']=max(times)
        assert abs(max(times)-(frames-1)/fps)<.03
    sources=load('assets/manifest.json')
    assert set(sources)=={o.split(' •')[0]for o in result['relief_vertices']}
    assert all(sha(Path('assets/raw')/d['source'])==d['source_sha256'] for d in sources.values())
    assert all(load('logs/reproducibility.json').values())
    assert load('logs/frozen_v1.json')['modified']==[]
    paths=[p for p in sorted(P.rglob('*')) if p.is_file() and p.relative_to(P).parts[0] not in ['cache','logs'] and '__pycache__' not in p.parts and p.name!='DELIVERY.json']
    inventory={p.relative_to(P).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p)}for p in paths}
    save('analysis/DELIVERY.json',dict(v1=load('logs/frozen_v1.json'),films=reports,portable=portable,validation=result,camera=load('logs/continuity.json'),files=inventory))
    print('Delivery verified',len(paths),'files',portable)
if __name__=='__main__':
    if '--original' in sys.argv:original()
    else:seal()
