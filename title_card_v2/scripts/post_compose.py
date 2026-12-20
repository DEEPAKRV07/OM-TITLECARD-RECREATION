from pathlib import Path
def audio(cfg):
    src=cfg['audio']['path']
    return 'assets/audio/score.wav' if src=='auto' else src
def encode(level,crf,abr,output):
    return ['-c:v','libx264','-preset','veryfast','-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709','-profile:v','high','-level:v',str(level),'-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-aac_coder','fast' if abr==320 else 'twoloop','-b:a',str(abr)+'k','-movflags','+faststart',output]
def pipe(c,res,mode):
    draft=mode=='preview';p=c['project'];a=c['audio'];d=a['beats']['end'];fade=a['fade_out']
    cmd=['ffmpeg','-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgba','-video_size','%dx%d'%res,'-framerate',str(p['fps']),'-i','pipe:0','-ss',str(a['start_offset']),'-i',audio(c),'-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1','-af',f'apad,atrim=duration={d},afade=t=out:st={d-fade}:d={fade}','-t',str(d)]+(encode(4.2,19,192,'output/preview/preview_720p.mp4') if draft else encode(5.2,16,320,'output/final/title_card_4k_master.mp4'))


    if not draft:
        uw,uh=p['resolutions']['universal_1080p']
        scale=f'scale=w={uw}:h={uh}:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1'
        cmd+=['-map','0:v','-map','1:a','-vf',scale,'-af',f'apad,atrim=duration={d},afade=t=out:st={d-fade}:d={fade}','-t',str(d)]+encode(4.2,19,192,'output/final/title_card_universal_1080p.mp4')
    return cmd
