#!/usr/bin/env python3
"""The Cat Is Innocent - stdlib-only 1024x1024 PNG."""
import math, os, struct, sys, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    for y in range(max(0,y0), min(H,y1)):
        base = y * W * 3
        row = bytes(c) * (min(W,x1)-max(0,x0))
        buf[base+max(0,x0)*3:base+min(W,x1)*3] = row

def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy-R), int(cy+R+1)):
        for x in range(int(cx-R), int(cx+R+1)):
            dx, dy = x-cx, y-cy
            u = dx*cr + dy*sr
            v = -dx*sr + dy*cr
            if (u/rx)**2 + (v/ry)**2 <= 1.0:
                px(x, y, c)

def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)

def tri(p1, p2, p3, c):
    xs = [p1[0],p2[0],p3[0]]; ys = [p1[1],p2[1],p3[1]]
    def sign(a,b,p): return (p[0]-b[0])*(a[1]-b[1])-(a[0]-b[0])*(p[1]-b[1])
    for y in range(min(ys), max(ys)+1):
        for x in range(min(xs), max(xs)+1):
            p=(x,y); d1,d2,d3=sign(p1,p2,p),sign(p2,p3,p),sign(p3,p1,p)
            if not ((d1<0 or d2<0 or d3<0) and (d1>0 or d2>0 or d3>0)):
                px(x,y,c)

def polygon(pts, c):
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    for y in range(min(ys), max(ys)+1):
        for x in range(min(xs), max(xs)+1):
            inside=False; j=len(pts)-1
            for i in range(len(pts)):
                xi,yi=pts[i]; xj,yj=pts[j]
                if ((yi>y)!=(yj>y)) and (x < (xj-xi)*(y-yi)/(yj-yi)+xi):
                    inside=not inside
                j=i
            if inside: px(x,y,c)

def line(x0,y0,x1,y1,w,c):
    R=int(w/2)+2
    for y in range(min(y0,y1)-R, max(y0,y1)+R+1):
        for x in range(min(x0,x1)-R, max(x0,x1)+R+1):
            dx,dy=x1-x0,y1-y0; L=dx*dx+dy*dy
            t=0 if L==0 else max(0,min(1,((x-x0)*dx+(y-y0)*dy)/L))
            if math.hypot(x-(x0+t*dx), y-(y0+t*dy)) <= w/2:
                px(x,y,c)

def arc(cx,cy,r,w,c,a0,a1):
    steps=200
    prev=None
    for i in range(steps+1):
        a=a0+(a1-a0)*i/steps
        p=(int(cx+r*math.cos(a)), int(cy+r*math.sin(a)))
        if prev: line(prev[0],prev[1],p[0],p[1],w,c)
        prev=p

# palette
CREAM=(250,238,210); FLOOR=(72,52,44); FLOOR2=(92,68,54)
ORANGE=(244,146,44); ORANGE_D=(214,106,24); CREAM_CAT=(255,226,180)
BLUE=(20,110,230); BLUE_D=(12,70,180); PINK=(244,140,160)
DARK=(38,28,24); WHITE=(255,255,255); GREY=(170,175,185)

def pawprint(cx,cy,scale,rot,c=BLUE):
    # pad + 4 toes, rotated; forward = rot direction
    cr,sr=math.cos(rot),math.sin(rot)
    def place(dx,dy,rx,ry):
        ellipse(cx+dx*cr-dy*sr, cy+dx*sr+dy*cr, rx, ry, c, rot)
    place(0, 10*scale, 26*scale, 20*scale)
    for dx,dy in [(-30,-14),(-11,-24),(11,-24),(30,-14)]:
        place(dx*scale, dy*scale, 10*scale, 14*scale)

def draw():
    rect(0,0,W,H,CREAM)
    rect(0,700,W,724,(255,250,235))          # skirting board
    rect(0,720,W,H,FLOOR)
    rect(0,720,W,738,FLOOR2)
    for y in (800,880,960):                   # floorboards
        rect(0,y,W,y+6,(60,42,36))
    for x,y in ((180,800),(520,880),(860,800),(340,960),(700,960)):
        rect(x,y-80,x+6,y,(60,42,36))
    ellipse(800,945,230,42,(58,40,34))        # soft shadow under cat
    ellipse(220,875,215,40,(58,40,34))        # shadow under can/spill
    # wall picture frame (empty, prim)
    rect(90,90,330,300,(120,84,56)); rect(112,112,308,278,(240,248,240))
    circle(210,180,42,(250,200,70))
    polygon([(112,278),(190,205),(250,250),(308,215),(308,278)],(120,190,120))

    # paint spill + tipped can on left
    ellipse(230,830,190,52,BLUE)
    ellipse(330,855,110,34,BLUE)
    ellipse(150,800,80,28,BLUE)
    # can tipped on its side, open mouth facing right/down toward spill
    polygon([(105,665),(285,625),(330,755),(150,805)],GREY)
    polygon([(105,665),(285,625),(300,665),(122,710)],(205,212,222))  # top sheen
    # blue label band wrapped around the cylinder (follows its tilt)
    polygon([(165,652),(225,638),(262,772),(202,790)],BLUE)
    polygon([(165,652),(225,638),(233,668),(174,684)],BLUE_D)
    # closed bottom end (left) and open rim (right)
    ellipse(128,735,30,72,GREY,rot=0.22)
    ellipse(128,735,20,56,(195,202,212),rot=0.22)
    ellipse(308,690,34,70,(120,128,140),rot=0.22)
    ellipse(308,690,25,58,BLUE_D,rot=0.22)
    ellipse(312,700,17,44,BLUE,rot=0.22)
    # wire handle flopped on the floor
    arc(215,700,95,7,(110,115,125),math.radians(195),math.radians(330))
    # paint pouring from mouth into the puddle
    polygon([(300,735),(338,740),(345,835),(300,840)],BLUE)
    ellipse(322,838,42,16,BLUE)

    # pawprint trail: alternating steps curving from spill to the cat's blue paw
    trail=[(420,925,1.1,0.55),(500,870,1.1,0.95),(575,930,1.15,0.55),
           (650,875,1.15,0.95),(718,932,1.2,0.6)]
    for x,y,s,r in trail:
        pawprint(x,y,s,r)
    # guilty "signature" pawprints stamped on the wall, climbing away
    pawprint(450,320,1.25,0.3)
    pawprint(535,235,0.95,0.55)

    # ---- CAT right side, sitting upright ----
    cx=800
    # tail curled neatly around the side, tip tucked by the clean paw
    arc(cx+10,790,205,44,ORANGE,math.radians(-5),math.radians(150))
    arc(cx+10,790,205,44,ORANGE_D,math.radians(128),math.radians(150))
    arc(cx+10,790,205,44,ORANGE_D,math.radians(100),math.radians(112))
    # haunches + body
    ellipse(cx,700,175,190,ORANGE)
    ellipse(cx-130,800,90,80,ORANGE)
    ellipse(cx+130,800,90,80,ORANGE)
    ellipse(cx,720,105,145,CREAM_CAT)
    # front legs
    rect(cx-78,700,cx-28,875,ORANGE)
    rect(cx+28,700,cx+78,875,ORANGE)
    ellipse(cx-53,882,46,28,CREAM_CAT)   # clean paw, primly placed
    for dx in (-22,0,22):
        line(cx-53+dx,868,cx-53+dx,884,5,ORANGE_D)
    # THE blue paw: dipped in paint, dripping, impossible to deny
    ellipse(cx+53,882,48,30,BLUE)
    ellipse(cx+53,872,40,20,BLUE)
    for dx in (-24,0,24):
        line(cx+53+dx,866,cx+53+dx,884,5,BLUE_D)
    ellipse(cx+30,918,10,16,BLUE)        # drips
    ellipse(cx+72,924,8,13,BLUE)
    ellipse(cx+53,940,26,9,BLUE)         # little puddle under it
    # head
    circle(cx,430,155,ORANGE)
    # ears
    tri((cx-135,360),(cx-150,190),(cx-35,300),ORANGE)
    tri((cx+135,360),(cx+150,190),(cx+35,300),ORANGE)
    tri((cx-118,335),(cx-128,235),(cx-60,300),PINK)
    tri((cx+118,335),(cx+128,235),(cx+60,300),PINK)
    # muzzle
    ellipse(cx,500,88,62,CREAM_CAT)
    # halo, floating primly between the ears
    ellipse(cx,178,92,26,(250,196,48))
    ellipse(cx,178,68,15,CREAM)
    ellipse(cx,172,92,22,(255,214,84))
    ellipse(cx,172,68,12,CREAM)
    # eyes looking innocently AWAY from the crime scene (up and to the right)
    ellipse(cx-62,425,27,31,WHITE); ellipse(cx+62,425,27,31,WHITE)
    circle(cx-48,410,13,DARK); circle(cx+76,410,13,DARK)
    circle(cx-43,405,4,WHITE); circle(cx+81,405,4,WHITE)
    # raised, butter-wouldn't-melt eyebrows
    arc(cx-62,392,30,7,DARK,math.radians(200),math.radians(335))
    arc(cx+62,392,30,7,DARK,math.radians(205),math.radians(340))
    # nose + mouth
    polygon([(cx-18,478),(cx+18,478),(cx,500)],PINK)
    arc(cx-22,498,22,6,DARK,math.radians(10),math.radians(160))
    arc(cx+22,498,22,6,DARK,math.radians(20),math.radians(170))
    # whiskers
    for dy in (-18,0,18):
        line(cx-70,485+dy,cx-210,470+dy*2,5,DARK)
        line(cx+70,485+dy,cx+210,470+dy*2,5,DARK)
    # stripes on forehead
    for dx in (-50,0,50):
        line(cx+dx,300,cx+dx,350,14,ORANGE_D)
    # body stripes down both flanks
    for i,yy in enumerate((620,680,740)):
        line(cx-168+i*8,yy,cx-118+i*8,yy+22,16,ORANGE_D)
        line(cx+168-i*8,yy,cx+118-i*8,yy+22,16,ORANGE_D)
    # one blue paint splatter on the cheek - further evidence
    circle(cx-118,468,13,BLUE); circle(cx-98,488,7,BLUE); circle(cx-132,490,6,BLUE)
    # a single blue-tipped whisker
    line(cx-70,503,cx-150,518,5,DARK)
    line(cx-150,518,cx-212,528,6,BLUE)

def write_png(path):
    raw=b''.join(b'\x00'+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t,data):
        c=struct.pack('>I',len(data))+t+data
        return c+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'
    png+=chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))
    png+=chunk(b'IDAT',zlib.compress(raw,9))
    png+=chunk(b'IEND',b'')
    d=os.path.dirname(os.path.abspath(path)); os.makedirs(d,exist_ok=True)
    with open(path,'wb') as f: f.write(png)

if __name__=='__main__':
    draw()
    write_png(sys.argv[1] if len(sys.argv)>1 else '/output/entry.png')
