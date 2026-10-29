from PIL import Image, ImageDraw, ImageFont
D = '/app/memory/fonts/'
INK=(13,13,13); MARI=(255,180,0); TEAL=(0,161,154); TANG=(255,122,26); CREAM=(255,247,232)
old=Image.open(D+'og-old.png').convert('RGB')
def tile(img, cx, cy, size, bg, ch, rot):
    t=Image.new('RGBA',(size*2,size*2),(0,0,0,0)); d=ImageDraw.Draw(t)
    o=size//2; b=max(3,size//18)
    d.rounded_rectangle([o,o,o+size,o+size],radius=size//12,fill=bg,outline=INK,width=b)
    f=ImageFont.truetype(D+'YatraOne.ttf',int(size*0.74))
    d.text((size,size+size*0.04),ch,font=f,fill=CREAM,anchor='mm',stroke_width=max(2,size//28),stroke_fill=INK)
    t=t.rotate(-rot,resample=Image.BICUBIC)
    img.paste(t,(int(cx-size),int(cy-size)),t)
def title(img, x, y, fs):
    d=ImageDraw.Draw(img); f=ImageFont.truetype(D+'Bowlby.ttf',fs); ts=int(fs*0.92); gap=int(fs*0.06); lh=int(fs*1.06)
    def word(s,x,yy):
        d.text((x,yy),s,font=f,fill=INK,anchor='lm'); return x+d.textlength(s,font=f)
    cy=y+lh//2
    xx=word('RA',x,cy)+gap; tile(img,xx+ts/2,cy,ts,TEAL,'\u092C',-4); xx+=ts+gap; word('E',xx,cy)
    cy2=cy+lh
    tile(img,x+ts/2,cy2,ts,TANG,'\u0917',5); word('AITER',x+ts+gap,cy2)
og=old.copy(); d=ImageDraw.Draw(og)
d.rectangle([0,44,1200,586],fill=MARI)
title(og,90,95,150)
sf=ImageFont.truetype(D+'Schib.ttf',30); sf.set_variation_by_name('ExtraBold')
d.text((92,450),'bata kya banna hai,',font=sf,fill=INK); d.text((92,490),'sabki tippadi hum pehle hi bata denge',font=sf,fill=INK)
faces=[old.crop((258,340,408,490)),old.crop((436,340,586,490)),old.crop((614,340,764,490)),old.crop((792,340,942,490))]
for fc,p in zip(faces,[(820,110),(985,110),(820,270),(985,270)]):
    m=Image.new('L',fc.size,0); ImageDraw.Draw(m).ellipse([1,1,148,148],fill=255); og.paste(fc,p,m)
og.save('/app/frontend/public/og-image.png')
fv=Image.new('RGB',(512,512),MARI)
tile(fv,170,256,230,TEAL,'\u092C',-5); tile(fv,342,256,230,TANG,'\u0917',5)
fv.save('/app/frontend/public/favicon.png')
print('ok')
