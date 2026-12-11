# python3 tests/faces.py '<json fc>' outdir  -> six face photos for the scanner
import json,sys,random
from PIL import Image,ImageDraw,ImageFilter
fc=json.loads(sys.argv[1]);out=sys.argv[2]
BASE=[(222,226,230),(185,28,38),(18,148,72),(228,208,38),(238,106,28),(22,72,188)]
random.seed(7)
for fi,F in enumerate('URFDLB'):
    im=Image.new('RGB',(900,700),(70,60,50));dr=ImageDraw.Draw(im);ox,oy,S=170,70,560;dr.rectangle([ox,oy,ox+S,oy+S],fill=(10,10,12));cs=S/3
    for r in range(3):
        for c in range(3):
            col=BASE[fc[fi*9+r*3+c]];light=0.78+0.25*(c/2)+0.05*random.random()-0.08*(r/2)
            cc=tuple(max(0,min(255,int(v*light+random.randint(-8,8)))) for v in col)
            dr.rounded_rectangle([ox+c*cs+8,oy+r*cs+8,ox+(c+1)*cs-8,oy+(r+1)*cs-8],radius=14,fill=cc)
    im.filter(ImageFilter.GaussianBlur(1.0)).save(f'{out}/face_{F}.jpg',quality=88)
