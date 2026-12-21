"""Map settings shared by the illustration and Blender. Metres right and DOWN from top left."""
from math import sin, cos, pi, hypot
from random import Random

width, height = 2100, 1500
castle = (1000, 810)
pitch = (650, 435)
willow = (1240, 555)
hut = (1330, 395)
# Centre, horizontal and vertical radii. Working sites for Chapter 78.
clearings = [(1570, 515, 75, 55), (1810, 375, 55, 45), (1850, 705, 95, 70)]
shore = [(160,600),(230,380),(420,340),(535,495),(480,680),
         (570,805),(710,845),(860,930),(1100,905),(1260,990),
         (1460,1030),(1480,1210),(1240,1380),(970,1290),(800,1350),
         (590,1280),(440,1130),(360,890),(190,820)]
forest = [(1250,0),(2100,0),(2100,1500),(1700,1500),(1610,1190),
          (1580,990),(1420,890),(1510,705),(1320,620),(1430,470),(1260,310)]
roads = {
    'Carriage road': [(210,187),(365,225),(560,200),(770,220),(1000,255),(1000,730)],
    'Station road': [(210,187),(140,340),(75,535),(85,810),(200,985),(303,1130)],
    'Landing walk': [(303,1130),(355,1095),(428,1080)],
    'Pier': [(747,850),(747,873)],
    'Pitch walk': [(1000,405),(850,385),(740,435)],
    'Forest walk': [(1000,630),(1120,515),(1200,430),hut],
    'Kitchen path': [(1110,764),(1260,740),(1350,806)],
    'Cliff descent': [(890,795),(790,765),(720,810),(747,850)],
    'Woodland trail': [hut,(1440,395),clearings[0][:2],(1700,495),clearings[1][:2]],
    'Ravine trail': [(1700,495),(1720,645),clearings[2][:2]],
}
boats = [(428,1080),(480,1040),(545,944),(640,895),(747,873)]
rail = [(0,1450),(138,1350),(270,1180),(345,1110),(369,1020)]
wall = [(169,293),(200,283),(535,263),(980,255),(1020,255),(1250,240)]
# name, centre x/y, footprint width/depth, wall height
buildings = [
    ('Entrance range',1000,748,220,36,35),('Lake range',1000,868,220,34,40),
    ('West range',904,810,30,100,32),('East range',1096,810,30,100,32),
    ('Great Hall shell',1150,823,64,108,33),('Gatehouse',1000,728,44,26,43),
    ('Hagrid hut',*hut,19,16,6),('Boathouse',747,850,36,18,8),
    ('Station',303,1115,55,17,8),('Broom shed',768,485,24,12,5)]
buildings += [('Glasshouse '+str(i+1),1250+i*34,795,23,60,7) for i in range(4)]
towers = [(890,745,21,65),(1110,745,22,73),(890,870,25,85),(1110,870,20,60),
          (970,860,24,96),(1040,750,16,58)]
rng = Random(78)
for i in range(24):
    buildings.append(('Village house %02d'%i,108+40*(i%6)+rng.randint(-6,6),
                      105+31*(i//6)+(22 if i>=12 else 0),rng.randint(16,28),14,rng.randint(5,11)))

def smooth(points):
    for _ in range(3):
        points = [(.75*a[0]+.25*b[0],.75*a[1]+.25*b[1])
                  for u,v in zip(points,points[1:]+points[:1]) for a,b in ((u,v),(v,u))]
    return [(round(x,2),round(y,2)) for x,y in points]

def oval(x,y,a,b):
    return [(round(x+a*cos(i*pi/40),2), round(y+b*sin(i*pi/40),2)) for i in range(80)]

def inside(x,y,poly):
    return sum((b>y)!=(d>y) and x<(c-a)*(y-b)/(d-b)+a
               for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]))%2

lake = smooth(shore)
trees = []
def on_path(x,y):
    for path in roads.values():
        for (a,b),(c,d) in zip(path,path[1:]):
            u,v=c-a,d-b
            t=max(0,min(1,((x-a)*u+(y-b)*v)/(u*u+v*v)))
            if hypot(x-a-t*u,y-b-t*v)<13:
                return True
    return False

for y in range(12,height-10,17):
    for x in range(12,width-10,17):
        u,v = x+rng.randint(-6,6), y+rng.randint(-6,6)
        if inside(u,v,forest) and not any(((u-a)/w)**2+((v-b)/h)**2<1 for a,b,w,h in clearings):
            if hypot(u-hut[0],v-hut[1])>33 and not on_path(u,v):
                trees.append((u,v,rng.randint(13,28)))
for y in range(285,700,27):
    for x in (977,1023):
        if min(abs(y-i) for i in (405,630))>16:
            trees.append((x,y,16))
