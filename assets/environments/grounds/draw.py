"""Run with Python 3 to make an editable SVG."""
from pathlib import Path
from grounds import *

ink, cream, gold = '#183b39','#fff4d8','#b97239'
out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2180 1770" width="2180" height="1770">']
add = out.append
def group(name):
    add(f'<g id="{name}">')
def end():
    add('</g>')
def rect(x,y,w,h,c,s='none',t=1):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" stroke="{s}" stroke-width="{t}"/>')
def ellipse(x,y,a,b,c,s='none',t=1):
    add(f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" stroke="{s}" stroke-width="{t}"/>')
def line(points,c,t,fill='none',dash='',close=False):
    d='M'+' '.join(f'{x},{y}' for x,y in points)+('Z' if close else '')
    add(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{t}" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{dash or "none"}"/>')
def label(x,y,text,size=25,c=ink,halo='#eee4bb',anchor='middle',font='Georgia',space=0):
    add(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{font}" font-size="{size}" letter-spacing="{space}" fill="{c}" stroke="{halo}" stroke-width="6" stroke-linejoin="round" paint-order="stroke">{text}</text>')
rect(0,0,2180,1770,ink)
label(48,94,'Hogwarts  /  The grounds',67,cream,'none','start')
label(2130,87,'THE HPMOR   •   EXTERIOR STUDY   /   REV0',24,'#e7bc80','none','end','Arial',4)
add('<defs><clipPath id="frame"><rect width="2100" height="1500"/></clipPath></defs><g transform="translate(40 140)" clip-path="url(#frame)">')
group('Meadows')
rect(0,0,width,height,'#e9dfb8')
for x,y,a,b in [(1020,810,362,233),(635,429,220,181),(1250,1160,410,300),(210,100,333,177)]:
    for i in range(6):
        ellipse(x,y,a+22*i,b+20*i,'none','#d5c99e',2)
for _ in range(3200):
    x,y=rng.randrange(width),rng.randrange(height)
    line([(x,y),(x+2,y-4)],'#c7bd91',1.6)
end()
group('Water')
for w,c in [(32,'#d5c293'),(19,'#fff0cc'),(6,'#28616b')]:
    line(lake,c,w,'#367986',close=True)
for i in (0.96,0.92,0.88):
    line([(round(800+(x-800)*i),round(965+(y-965)*i)) for x,y in lake],'#62979a',2,close=True)
for _ in range(410):
    x,y=rng.randrange(150,1500),rng.randrange(320,1390)
    if inside(x,y,lake) and inside(x+20,y,lake):
        line([(x,y),(x+14,y)],'#60969a',2)
end()
group('Canopy')
line(forest,'#67895c',12,'#436b52',close=True)
for a,b,w,h in clearings:
    ellipse(a,b,w,h,'#c4c988')
for x,y,h in trees:
    r=h*.52
    ellipse(x,y,r,r,'#2c5343')
    ellipse(x-2,y-3,r*.87,r*.87,rng.choice(['#668657','#77955e','#4c754f','#819958']))
    line([(x-5,y-3),(x-2,y-7),(x+1,y-5)],'#a0b272',1.7)
end()
group('Routes')
for section in [wall[:4],wall[4:]]:
    line(section,ink,7)
    line(section,'#c69761',3)
for name,pts in roads.items():
    w=11 if 'road' in name else 6
    line(pts,'#a2754b',w+3)
    line(pts,'#fff2ca',w)
line(rail,ink,7)
line(rail,cream,3,dash='5 8')
line(boats,cream,4,dash='12 12')
end()
group('Landmarks')
x,y=pitch
ellipse(x,y,73,106,'#a35d3d',ink,4)
ellipse(x,y,57,91,'#92a464',cream,4)
line([(x-57,y),(x+57,y)],cream,3)
ellipse(x,y,21,21,'none',cream,3)
for i in range(12):
    a,b=x+72*cos(i*pi/6),y+105*sin(i*pi/6)
    rect(a-7,b-7,14,14,cream,ink,3)
for name,x,y,w,d,h in buildings:
    rect(x-w/2+5,y-d/2+6,w,d,'#aa956c')
    rect(x-w/2,y-d/2,w,d,'#97c6b6' if 'Glass' in name else '#bb6341',ink,3)
    line([(x-w/2,y-d/2),(x,y),(x+w/2,y-d/2)],'#f3c589',2)
for x,y,r,h in towers:
    ellipse(x,y,r,r,'#214b54',cream,4)
    ellipse(x-4,y-4,r*.5,r*.5,'#55808a')
x,y=willow
for i in range(9):
    ellipse(x+12*cos(i*.7),y+12*sin(i*.7),13,13,'#859546',ink,2)
ellipse(x,y,17,17,'#a3ab51')
end()
group('Names')
for x,y,t in [(212,72,'Hogsmeade'),(295,1178,'Station'),(651,590,'Quidditch pitch'),(1000,224,'School gates'),
              (1300,351,'Hagrid’s hut'),(1265,613,'Whomping Willow'),(1310,869,'Greenhouses'),
              (680,791,'Boathouse'),(797,517,'Flying lawn'),(1060,476,'Drive'),(403,262,'Carriage road')]:
    label(x,y,t,25)
label(1000,684,'HOGWARTS',37,ink,'#eee4bb','middle','Georgia',5)
label(954,969,'Lake cliffs',24,cream,'#367986')
label(901,1136,'THE GREAT LAKE',45,cream,'#367986','middle','Georgia',7)
label(506,1008,'Boat crossing',24,cream,'#367986')
label(1710,185,'FORBIDDEN FOREST',38,cream,ink,'middle','Georgia',4)
for i,(x,y,w,h) in enumerate(clearings):
    ellipse(x,y,24,24,ink,cream,3)
    label(x,y+10,'ABC'[i],29,cream,'none')
rect(1580,1120,464,320,ink,cream,2)
label(1612,1172,'CHAPTER 78',23,'#e7bc80','none','start','Arial',4)
label(1612,1222,'Proposed clearings',35,cream,'none','start')
for i,name in enumerate(['Ground duel','Potion preparation','Broom chase']):
    label(1612,1285+52*i,'ABC'[i]+'     '+name,26,cream,'none','start')
end()
end()
rect(40,140,width,height,'none','#e7bc80',4)
label(48,1717,'LOCAL GRID    /    Entrance up    •    Compass unresolved',25,cream,'none','start','Arial',1)
for i in range(5):
    rect(1580+100*i,1695,100,14,cream if i%2==0 else ink,cream,2)
for i,t in [(0,'0'),(2,'200'),(5,'500 m')]:
    label(1580+i*100,1744,t,23,cream,'none')
add('</svg>')
Path(__file__).with_name('Grounds.svg').write_text('\n'.join(out),encoding='utf8')
