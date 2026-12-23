"""Generate editable RGBA texture atlases for the five student designs."""
from pathlib import Path
import json
import math
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "textures"
OUT.mkdir(exist_ok=True)
if any(OUT.glob("*.png")):
    raise FileExistsError("Generate in a fresh folder to preserve hand-edited textures.")
SIZE = 256

def atlas(draw_frame, name):
    output = Image.new("RGBA", (SIZE * 4, SIZE))
    for frame in range(4):
        tile = Image.new("RGBA", (512, 512))
        draw_frame(ImageDraw.Draw(tile), frame)
        output.paste(tile.resize((SIZE, SIZE), Image.Resampling.LANCZOS), (frame*SIZE, 0))
    output.save(OUT / name)

def eye(draw, frame, color, brow):
    # Open, blink, squint, glance. Eyebrows are painted into the eye atlas.
    draw.line([(92,124),(161,95),(245,84),(333,99),(410,126)],fill=brow,width=18,joint="curve")
    if frame == 1:
        draw.arc((92,205,420,350),0,180,fill=(52,31,27,255),width=14)
        return
    top = 212 if frame == 2 else 177
    bottom = 313 if frame == 2 else 339
    shape = [(90,257),(125,top+32),(200,top+5),(256,top),(312,top+5),
             (385,top+32),(422,257),(385,bottom-28),(312,bottom-7),
             (256,bottom),(200,bottom-7),(125,bottom-28)]
    draw.polygon(shape,fill=(246,238,223,255))
    draw.line(shape+[shape[0]], fill=(86,55,46,255),width=7,joint="curve")
    iris = 298 if frame == 3 else 256
    radius=56 if frame!=2 else 44
    draw.ellipse((iris-radius,257-radius,iris+radius,257+radius),fill=color,outline=(40,34,30,255),width=6)
    draw.ellipse((iris-26,231,iris+26,283),fill=(24,23,27,255))
    draw.ellipse((iris-29,222,iris-9,242),fill=(255,253,242,255))
    draw.line(shape[:7],fill=(61,40,34,255),width=10,joint="curve")

def mouth(draw, frame):
    dark=(94,45,39,255)
    lip=(157,76,63,255)
    if frame==0:
        draw.arc((102,159,410,320),6,174,fill=dark,width=13)
        draw.arc((155,201,357,321),18,162,fill=lip,width=6)
    elif frame==1:
        draw.ellipse((135,172,377,342),fill=dark,outline=lip,width=8)
        draw.rounded_rectangle((164,184,348,219),radius=13,fill=(250,237,213,255))
        draw.ellipse((208,286,304,326),fill=(187,90,87,255))
    elif frame==2:
        draw.arc((113,221,399,361),182,358,fill=dark,width=14)
    else:
        draw.ellipse((194,171,318,341),fill=dark,outline=lip,width=9)
        draw.ellipse((213,292,299,327),fill=(169,78,74,255))

def hair_texture(name, scalp=False):
    # Strands are drawn along the length of the card. Alpha tapers at the tip.
    rng=random.Random(17 if scalp else 24)
    w,h=512,1024
    image=Image.new("RGBA",(w,h))
    draw=ImageDraw.Draw(image)
    if scalp:
        draw.rectangle((0,0,w,h-95),fill=(170,170,170,255))
    for i in range(180 if scalp else 130):
        x=rng.uniform(0,w)
        width=rng.randint(3,12) if scalp else rng.randint(4,15)
        shade=rng.randint(115,242)
        end=h-rng.randint(0,120 if scalp else 220)
        points=[]
        for y in range(0,end,24):
            t=y/h
            shift=(w/2-x)*(.13 if scalp else .72)*t
            xx=x+shift+rng.uniform(-2,2)+6*math.sin(t*4+i)
            points.append((xx,y))
        if len(points)>1:
            draw.line(points,fill=(shade,shade,shade,255),width=width,joint="curve")
    image.save(OUT/name)

for row in json.loads((ROOT/"cast.json").read_text()):
    atlas(lambda d,f:eye(d,f,"#"+row["eyes"],"#"+row.get("brows",row["hair"])),
          row["name"].lower()+"_eyes.png")
atlas(mouth,"mouth.png")
detail=Image.new("RGBA",(256,256))
d=ImageDraw.Draw(detail)
d.ellipse((110,43,145,192),fill=(91,45,37,30))
d.ellipse((82,156,174,206),fill=(108,58,42,35))
detail=detail.filter(ImageFilter.GaussianBlur(9))
detail.save(OUT/"nose.png")
hair_texture("hair_cards.png")
hair_texture("hair_scalp.png",True)
