from PIL import Image, ImageDraw, ImageFont
NOTO='/usr/share/fonts/truetype/noto'
DSEG='/tmp/dseg/fonts-DSEG_v046/DSEG7-Classic/DSEG7Classic-Bold.ttf'
INK=(201,210,192); BLUE=(91,170,255); GREY=(140,150,138)
S=416; cx=208
img=Image.new('RGB',(S,S),(0,0,0)); d=ImageDraw.Draw(img)
def font(p,s): return ImageFont.truetype(p,s)
def fit_box(text,mw,mh,path=DSEG):
    lo,hi=10,400
    while lo<hi:
        mid=(lo+hi)//2
        f=font(path,mid); bb=d.textbbox((0,0),text,font=f)
        if (bb[2]-bb[0])<=mw and (bb[3]-bb[1])<=mh: lo=mid+1
        else: hi=mid
    return font(path,lo)
def tw(f,t):
    bb=d.textbbox((0,0),t,font=f); return bb[2]-bb[0], bb
def dseg(x,y,text,mw,mh,colour,align='left'):
    f=fit_box(text,mw,mh)
    w,bb=tw(f,text)
    if align=='right': x-=w
    if align=='center': x-=w/2
    d.text((x-bb[0],y-bb[1]),text,font=f,fill=colour)
    return w
# date + battery (unchanged elements, current build positions)
fdate=font(f'{NOTO}/NotoSansMono-Bold.ttf',24)
d.text((76,64),'FRI 25 DEC',font=fdate,fill=INK)
bw,bh=13,16; bx0=340-(4*bw+9)
for i in range(4):
    bx=bx0+i*(bw+3)
    d.rectangle([bx,64,bx+bw,64+bh],outline=INK,width=2)
    d.rectangle([bx+2,66,bx+bw-2,64+bh-2],fill=INK)
fsmall=font(f'{NOTO}/NotoSans-CondensedMedium.ttf',13)
w,_=tw(fsmall,'BATT'); d.text((340-w,79),'BATT',font=fsmall,fill=INK)
# time: DSEG, same slot as build (top 100, max width 330)
dseg(cx,100,'07:38',330,112,INK,align='center')
# sunrise rule
d.line([48,226,368,226],fill=INK,width=2)
d.rectangle([358,221,368,231],fill=INK)
fmid=font(f'{NOTO}/NotoSans-CondensedMedium.ttf',16)
d.text((48,230),'SUNRISE',font=fmid,fill=INK)
w,_=tw(fmid,'SUNSET'); d.text((368-w,230),'SUNSET',font=fmid,fill=INK)
# zones
flab=font(f'{NOTO}/NotoSans-CondensedBold.ttf',24)
zones=[('DXB','2338'),('DEL','0108'),('SIN','0338'),('MEL','0638')]
for i,(lab,t) in enumerate(zones):
    x=82+i*84
    w,_=tw(flab,lab); d.text((x-w/2,249),lab,font=flab,fill=BLUE)
    dseg(x,284,t,78,30,INK,align='center')
    if i<3: d.line([x+42,248,x+42,312],fill=GREY,width=1)
d.line([56,322,360,322],fill=INK,width=2)
d.line([208,326,208,372],fill=INK,width=2)
# temperature: DSEG digits, unit and icon placed by measured width as in build
tempW=dseg(68,330,'12',70,42,INK)
funit=font(f'{NOTO}/NotoSansMono-Bold.ttf',16)
ux=68+tempW+6
d.text((ux,334),'°C',font=funit,fill=INK)
uw,_=tw(funit,'°C')
iconCx=min(68+tempW+6+uw+38,174); icy=351
# partly cloudy icon, same shapes as build at 78 percent
sx,sy=iconCx-12,icy-8
for k in range(8):
    import math
    a=k*math.pi/4
    d.line([sx+math.cos(a)*8, sy+math.sin(a)*8, sx+math.cos(a)*11, sy+math.sin(a)*11],fill=INK,width=2)
d.ellipse([sx-5,sy-5,sx+5,sy+5],fill=INK)
ox,oy=iconCx+2,icy+4
d.ellipse([ox-15,oy-2,ox+1,oy+14],fill=INK)
d.ellipse([ox-9,oy-11,ox+13,oy+11],fill=INK)
d.ellipse([ox+4,oy-4,ox+20,oy+12],fill=INK)
d.rounded_rectangle([ox-17,oy,ox+19,oy+9],radius=4,fill=INK)
# steps: DSEG, right aligned ending 336 as in build
dseg(336,334,'8.225',118,34,INK,align='right')
# circular mask: round face, transparent outside
mask=Image.new('L',(S,S),0)
md=ImageDraw.Draw(mask); md.ellipse([0,0,S-1,S-1],fill=255)
out=Image.new('RGBA',(S,S),(0,0,0,0)); out.paste(img,(0,0),mask)
out.save('dseg-preview.png')
print('saved')
