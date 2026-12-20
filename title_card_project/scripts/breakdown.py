from common import *
def breakdown():
    info=load('analysis/scene_breakdown.json')
    b=load()['audio']['beats']
    rows=[]
    for i,(t,x) in enumerate(zip(b['letters'],[.149,.287,.429,.574,.714,.857])):
        rows.append([t,(b['letters']+[b['rise']])[i+1],'ΛSURΛN'[i],f'Locked at x={x:.3f}, y=0.505, crimson individual flash with a dim ember halo, fades into pure black.'])
    starts=[396,456,572,746,770,825,896,970,980,1014,1030,1088,1100,1122,1158,1176,1327,1340,1358,1586,1708,1766,1787]
    labels=[
    ('Rise','Rapid vertical reveal from nearly black foreground rock through silver haze; edge silhouettes cross at different speeds.'),
    ('Horizon','White lightning flash behind a seated figure, gradual decay to charcoal. Low lateral dolly with shallow focus, ash drifting in backlight.'),
    ('Sky','Tilt up through standing figures, tracking across the ridge under a smoky sky. Small distant fireworks and a drifting leaf.'),
    ('Near pass','Fast approach past a seated figure. Shallow focus picks up the foreground, silver shoulder highlight.'),
    ('Trail','Track an angled luminous object over a layered valley. Narrow white trail, dark crowd below.'),
    ('Flare','Curving lateral move past a bright projectile, white smoke suspended against dark rocks.'),
    ('Thunder','Brief overcast white pulse and changing perspective to a centered group. Dark foreground frames the horizon.'),
    ('Insert I','Short side detail lit at the edge, sharp focus against black.'),
    ('Stance','Ease into front-facing wide stance. Pale haze behind shoulders, isolated sparks.'),
    ('Insert II','Fast dark metal detail, small narrow highlights.'),
    ('Countermove','Lateral weave back past frontal figure. Silver light rises behind head.'),
    ('Metal','Curved reflective detail under a short cool burst.'),
    ('Valley','Track to group in silhouette against grey sky and mist.'),
    ('Strike','Bright lightning behind a perched figure. Silver outline blooms then falls away.'),
    ('Macro','Very tight contrasting detail against black. Reinterpreted with diagonal rain on sunglasses.'),
    ('Canyon','Slow centered move between large flank silhouettes into deep black, minimal drifting dust.'),
    ('Red onset','Dark red rises from horizon, sparkle intensifies, flank figures catch a hot edge.'),
    ('Wipe','Branch lightning and a brilliant moving title edge in front of the storm.'),
    ('Title','Rapid burst into slower pullback. Warm speculars on metal, giant central silhouette, gold sparks.'),
    ('Tamil','Language change with gentle continued pullout, luminous edges and slow red cloud movement.'),
    ('Fade','Decelerating drift, red and silver decay together to black.'),
    ('Black','Hold black through audio tail.')]
    for i,(label,desc) in enumerate(labels):rows.append([round(starts[i]/60,4),round(starts[i+1]/60,4),label,desc])
    info.update(reference_shots=rows,production_cues=b,notes='Nominal 60 Hz grid, estimated fine cuts to nearest source picture. See measurements.csv for decoder timestamps. Three short inserts are combined into a continuous glide and one sunglasses macro. The output uses the requested 40:17 canvas.')
    save('analysis/scene_breakdown.json',info)
    lines=['# Shot notes','',info['notes'],'','1920 × 804 H.264, nominal 60 Hz, 44.1 kHz stereo AAC. Measured score attacks include 7.625, 15.185, 18.965, 19.665, 22.745 and 26.525 s. The storm builds ahead of the bass hit. The source changes script slightly before the next hit. See the JSON for the full onset series.','','Start (s) | End (s) | Cue | Reference movement and light','---|---|---|---']
    Path('analysis/SCENE_BREAKDOWN.md').write_text('\n'.join(lines+[' | '.join(map(str,r)) for r in rows]),encoding='utf8')
if __name__=='__main__':breakdown()

