from common import *
from PIL import Image,ImageDraw,ImageFont
ss=sorted(Path('output/preview').glob('0*.png'))
qa=Image.new('RGB',(1440,217*((len(ss)+2)//3)))
draw=ImageDraw.Draw(qa)
for i,s in enumerate(ss):
    xy=i%3*480,i//3*217
    qa.paste(Image.open(s).resize((478,203),Image.Resampling.LANCZOS),xy)
    draw.text((xy[0]+3,xy[1]+202),str(round(int(s.stem)/60,3)))
qa.save('cache/grid.jpg',quality=94)

