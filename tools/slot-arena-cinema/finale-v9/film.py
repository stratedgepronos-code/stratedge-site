from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math,random,subprocess as sp,sys
from scipy.io.wavfile import read
from pathlib import Path
from functools import lru_cache
who=sys.argv[1];assert who in ('alex','marc')
W,H=1280,720;F=30;dest=Path('public_html/tournoi-slots/assets');src=Path('tools/slot-arena-cinema')
atlas=Image.open(src/'finale-v9/grid.webp').convert('RGB');w,h=atlas.size
shots=[atlas.crop((i*(w//2)+6,j*(h//2)+6,(i+1)*(w//2)-6,(j+1)*(h//2)-6)) for j in range(2) for i in range(2)]
def sm(q):q=max(0,min(1,q));return q*q*(3-2*q)
def shot(n,z,px=.5,py=.5):
 im=shots[n];w,h=im.size;a=w/z;b=h/z;x=(w-a)*px;y=(h-b)*py
 return im.resize((W,H),Image.Resampling.BICUBIC,box=(x,y,x+a,y+b))
@lru_cache(None)
def font(n):return ImageFont.truetype(str(dest/'race.ttf'),n)
def text(d,x,y,s,n,co='#fff8e6',anchor='mm',sw=3):d.text((x+4,y+6),s,font=font(n),anchor=anchor,fill='#0a1818',stroke_width=sw+1,stroke_fill='#0a1818');d.text((x,y),s,font=font(n),anchor=anchor,fill=co,stroke_width=sw,stroke_fill='#071a1a')
def band(d,x,y,w,h,co):d.polygon([(x+25,y),(x+w+25,y),(x+w,y+h),(x,y+h)],fill=co)
def label(d,x,y,w,s):band(d,x,y,w,42,'#07221f');text(d,x+w/2+12,y+20,s,29,'#fff8dd',sw=0)
def streaks(d,t,speed,seed=8):
 for j in range(42):
  v=(j*97+seed)%722;xx=1350-((t*(1120+j%8*168)+j*193)%1650);k=(j%11+2)*12*speed
  d.polygon([(xx,v),(xx+k,v-12),(xx+k*.7,v-6+j%3)],fill=['#f89432','#d5d9bb','#0e201f','#fde49c'][j%4])
random.seed(19);sparks=[(random.uniform(-1,1),random.uniform(.32,1.08),random.uniform(1,5),random.random()) for _ in range(165)]
def blast(d,t):
 for u,v,r,q in sparks:
  k=(t*.69+q)%1;xx=640+u*k*997;yy=400+((v-.7)*1110*k)+156*k*k
  if 0<xx<W and 0<yy<H:d.line((xx,yy,xx-u*r*8,yy-(v-.6)*r*14),fill=['#fbeccc','#e87813','#ffca51'][int(q*3)],width=1+int(q*2))
def portrait():
 o=Image.open(src/'roast-v5'/f'{who}.webp').convert('RGB').resize((540,810));c=Image.open(src/'talking-v6'/f'closed-{who}.webp').convert('RGB').resize((540,810));x0,y0=(274,443) if who=='alex' else (232,411);y,x=np.mgrid[0:810,0:540];mask=Image.fromarray(np.uint8(255*np.clip((1.17-((x-x0)/123)**2-((y-y0)/88)**2)/.54,0,1)))
 frames=[Image.composite(Image.blend(c,o,j/14),o,mask).crop((0,0,540,720)) for j in range(15)];return frames
faces=portrait();voice=src/'talking-v6'/f'voice-{who}.wav';rate,a=read(voice);a=a.astype(float)/32768;k=rate//F
env=np.array([np.sqrt(np.mean(a[i:i+k]**2)) for i in range(0,len(a),k)]);env=np.convolve(np.clip((env/np.percentile(env,83))**.75,0,1),[.14,.72,.14],'same')
def face(im,t):
 i=int((t-10.36)*F);j=round(14*env[i]) if 0<=i<len(env) else 14
 u=t-9.90;z=1.025+.055*math.sin(3*u)**2+.08*sm(u/3.9);pic=faces[j].rotate(2.65*math.sin(u*6),Image.Resampling.BICUBIC);p=pic.resize((round(540*z),round(720*z)));x=int(733+600*(1-sm(u/.26))-35*math.sin(3*u));d=ImageDraw.Draw(im);d.polygon([(x+98,0),(1280,0),(1280,720),(x-22,720)],fill='#ff7422')
 mask=Image.new('L',p.size);ImageDraw.Draw(mask).polygon([(115,0),(p.width,0),(p.width,p.height),(-15,720)],fill=255);im.paste(p,(x,-25),mask)
def draw(t):
 if t<2.88:
  im=shot(0,1.01+.12*sm(t/2.9),.38,.54);d=ImageDraw.Draw(im);label(d,70,410,269,'SLOT ARENA     /     09');text(d,70,523,'PLEIN GAZ.',125,anchor='lm')
  for j in range(3):d.ellipse((87+58*j,615,124+58*j,652),fill='#ff472b' if t>.48+j*.8 else '#29383a',outline='#fff2ca',width=2)
 elif t<6.38:
  u=t-2.88;im=shot(1,1.24-.20*sm(u/3.5),.44+.13*math.cos(u),.42);d=ImageDraw.Draw(im);streaks(d,t,.8);blast(d,t)
  if u<1.12:text(d,640,335,'GO !',int(163+70*u),'#ff823a',sw=7)
 elif t<9.90:
  u=t-6.38;im=shot(2,1.04+.26*sm(u/3.5),.25+.46*u/3.5,.57);d=ImageDraw.Draw(im);streaks(d,t,1.2);label(d,67,536,227,'DERNIER TOUR');text(d,78,625,str(int(217+u*36))+' KM/H',79,anchor='lm')
 elif t<14.02:
  im=shot(1,1.28,.53,.42).point(lambda i:int(i*.36));face(im,t);d=ImageDraw.Draw(im);label(d,80,164,300,'RADIO DU PILOTE');text(d,79,315,who.upper(),162,'#ff852c',anchor='lm')
  txt='« C’EST MOI QUI AI' if t>=11.28 else '« OUAAAAAIS ! »';text(d,84,465,txt,63,anchor='lm')
  if t>=11.28:text(d,84,539,'GAGNÉÉÉÉ ! »',67,anchor='lm')
  for i in range(85):
   k=round((t-10.36)*F);v=3+int(30*abs(math.sin(i*.27+t*12))*(env[k] if 0<=k<len(env) else .08));d.line((94+i*6,623-v,94+i*6,623+v),fill='#f99454',width=3)
 elif t<17.93:
  u=t-14.02;im=shot(2,1.46-.41*sm(u/3.9),.63-.48*sm(u/3.9),.55);d=ImageDraw.Draw(im);streaks(d,t,1.56)
  if u<2.6:
   label(d,66,100,242,'MESSAGE DES STANDS');text(d,68,205,'FREINE, '+who.upper()+' !',88,anchor='lm')
  else:text(d,640,355,'TROP TARD.',148,'#ff903c',sw=6)
 else:
  u=t-17.93;im=shot(3,1.35-.32*sm(u/3.2)+.052*sm((u-3.2)/8),.54,.48);d=ImageDraw.Draw(im);blast(d,t)
  if u<1.5:streaks(d,t,1.2)
  if u>1.3:
   x=int(66-650*(1-sm((u-1.3)/.45)));label(d,x,103,236,'PHOTO-FINISH');text(d,x,224,who.upper(),139,anchor='lm');text(d,x+4,338,'CHAMPION !',93,'#ff8339',anchor='lm')
  if u>3.1:
   d.rectangle((0,637,1280,720),fill='#062220')
   for k in range(23):
    xx=int((t*160+k*66)%1518)-140
    for j in range(2):d.polygon([(xx+j*33,637+33*j),(xx+34+j*33,637+33*j),(xx+26+j*33,670+33*j),(xx-8+j*33,670+33*j)],fill='#e8dbbd')
 for cut in (2.88,6.38,9.90,14.02,17.93):
  if abs(t-cut)<.145:
   k=(t-cut+.145)/.29;xx=int(k*1850)-540
   for a,b,col in [(0,416,'#062421'),(18,306,'#f57825'),(41,143,'#ffe8ab')]:d.polygon([(xx+a,0),(xx+b,0),(xx+b-233,720),(xx+a-233,720)],fill=col)
 return im
mix="[1:a]volume=.83[m];[2:a]volume=1.5,adelay=10360:all=1[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.94:level=0[a]"
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-i','render/music.wav','-i',str(voice),'-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-threads','4','-preset','fast','-crf','20','-maxrate','2400k','-bufsize','3600k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest/f'arena-v9-{who}.mp4')]
enc=sp.Popen(cmd,stdin=sp.PIPE)
for i in range(900):
 im=draw(i/30);enc.stdin.write(im.tobytes())
 if i==874:im.save(dest/f'arena-v9-{who}.jpg',quality=89)
 if i==1 and who=='alex':im.save(dest/'arena-v9-intro.jpg',quality=85)
enc.stdin.close();sys.exit(enc.wait())
