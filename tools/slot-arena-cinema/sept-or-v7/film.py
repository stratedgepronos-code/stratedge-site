from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np, math,subprocess,sys,random,wave
from pathlib import Path
from functools import lru_cache
import scipy.io.wavfile as wav
W,H=1280,720;fps=24
who=sys.argv[1]; dest=Path('public_html/tournoi-slots/assets');dest.mkdir(parents=True,exist_ok=True)
A=Image.open('tools/slot-arena-cinema/sept-or-v7/art.png').convert('RGB');ww,hh=A.size
shots=[A.crop((i*(ww//2)+2,j*(hh//2)+2,(i+1)*(ww//2)-2,(j+1)*(hh//2)-2)) for j in range(2) for i in range(2)]
Froot='/usr/share/fonts/opentype/urw-base35/'
@lru_cache(None)
def font(n,face='serif'):return ImageFont.truetype(Froot+{'serif':'NimbusRoman-Regular','sans':'NimbusSansNarrow-Bold','ital':'NimbusRoman-Italic'}[face]+'.otf',n)
def clamp(v):return max(0,min(1,v))
def smooth(v):v=clamp(v);return v*v*(3-2*v)
def bg(ix,z,px=.5,py=.5):
 im=shots[ix];w,h=im.size;cw=w/z;ch=h/z;x=(w-cw)*px;y=(h-ch)*py
 return im.resize((W,H),Image.Resampling.BICUBIC,box=(x,y,x+cw,y+ch))
def line(d,xy,col,width=1):d.line(xy,fill=col,width=width)
def title(d,x,y,txt,size,face='serif',color='#ffe7ac',anchor='mm'):
 d.text((x+1,y+2),txt,font=font(size,face),fill='#281b17',anchor=anchor,stroke_width=1,stroke_fill='#251a15')
 d.text((x,y),txt,font=font(size,face),fill=color,anchor=anchor)
def spark(d,x,y,r,light): 
 c=tuple(int(a*light) for a in (255,219,145))
 d.polygon([(x,y-r),(x+r*.15,y-r*.14),(x+r*.65,y),(x+r*.15,y+r*.14),(x,y+r),(x-r*.15,y+r*.14),(x-r*.65,y),(x-r*.15,y-r*.14)],fill=c)
random.seed(290)
conf=[(random.randrange(W),random.uniform(0,800),random.uniform(38,118),random.random()*6,random.choice(['#f8cb77','#c49b58','#f2d89e','#af4649','#d5a28b'])) for _ in range(128)]
burst=[(x,y,t,[(random.uniform(0,6.283),random.uniform(36,130),random.random()) for _ in range(53)]) for x,y,t in [(213,235,19.65),(1068,215,21),(248,190,25.8),(1020,150,28.4),(265,235,31.4)]]
base=Path('tools/slot-arena-cinema');closed=Image.open(base/'talking-v6'/f'closed-{who}.webp').convert('RGB').resize((400,600));opened=Image.open(base/'roast-v5'/f'{who}.webp').convert('RGB').resize((400,600))
y,x=np.mgrid[0:600,0:400];cx,cy=(204,329) if who=='alex' else (172,305)
mask=Image.fromarray((255*np.clip((1.14-((x-cx)/88)**2-((y-cy)/66)**2)/.48,0,1)).astype('uint8'))
states=[Image.composite(Image.blend(closed,opened,i/18),opened,mask) for i in range(19)]
rate,voice=wav.read(base/'talking-v6'/f'voice-{who}.wav');a=voice.astype(float)/32768;en=np.array([np.sqrt(np.mean(a[i:i+rate//fps]**2)) for i in range(0,len(a),rate//fps)]);en=np.convolve(np.clip((en/(np.percentile(en,84)+1e-8))**.75,0,1),[.14,.72,.14],'same')
def cameo(im,t):
 # A miniature framed screen; pin its top edge so the crown stays clear of result text.
 u=t-14;rel=t-15.5;i=int(rel*fps);active=rel>=0 and i<len(en);v=en[i] if active else 1
 sz=int(268+16*smooth(u/3)+6*math.sin(u*.5));oh=int(sz*1.5)
 left=(W-sz)//2;top=43+int(4*math.cos(u*.6));pic=states[round(18*v)]
 if active:pic=pic.rotate(1.7*math.sin(rel*7),Image.Resampling.BICUBIC,center=(200,312))
 pic=pic.resize((sz,oh),Image.Resampling.LANCZOS)
 mask2=Image.new('L',(sz,oh));dm=ImageDraw.Draw(mask2);dm.rounded_rectangle((1,1,sz-2,oh-2),radius=sz//2,fill=255)
 d=ImageDraw.Draw(im)
 # Stepped, lacquered Deco mounts and warm polished medal rim.
 for k,col in [(17,'#251321'),(13,'#ad7f3b'),(10,'#392831'),(8,'#f3d9a1'),(4,'#785733')]:
  d.rounded_rectangle((left-k,top-k,left+sz+k,top+oh+k),radius=sz//2+k,fill=col)
 im.paste(pic,(left,top),mask2)
 for sign in (-1,1):
  for j in range(4):
   xx=640+sign*(sz/2+12+j*4);yy=top+oh*.53;line(d,[(xx,yy-49+j*8),(xx+sign*(42-j*8),yy),(xx,yy+49-j*8)],'#d0a45f',2)
def emcee(d,t):
 # Sealed-envelope typography and ornaments sit in the dedicated lower band.
 if 9.25<t<11.7:
  x=640;y=536;d.rounded_rectangle((413,505,867,566),radius=3,fill='#22161a',outline='#bb9557',width=2)
  title(d,x,y,'LE JURY A TRANCHÉ',27,'sans')
def night(t):
 if t<4.5:im=bg(0,1.01+.12*smooth(t/4.5),.40,.53)
 elif t<8.5:im=bg(2,1.14-.125*smooth((t-4.5)/4),.49,.46).point(lambda i:int(i*.76))
 elif t<11.85:im=bg(1,1.01+.19*smooth((t-8.5)/3.35),.53,.52)
 elif t<14:im=bg(3,1.14-.13*smooth((t-11.85)/2.15),.53,.52)
 else:im=bg(2,1.035+.035*math.sin((t-14)*.22),.5,.52)
 d=ImageDraw.Draw(im)
 if t<4.5:
  for i in range(37):
   xx=(i*89+t*115)%W; yy=(i*79+t*(295+i*4))%H
   if yy>300:line(d,[(xx,yy),(xx-2,yy+8)],'#817574')
  for i in range(10):
   phase=t-(.35+i*.38);r=19*math.exp(-max(0,phase)*22) if 0<=phase<.2 else 0
   if r>2:spark(d,185+(i*193)%920,478+(i*47)%58,r,1)
 if 8.5<t<13.7:emcee(d,t)
 if t>=14:
  cameo(im,t)
  for xx,yy,tt,part in burst:
   z=t-tt
   if 0<z<2.1:
    for th,vel,q in part:
     x=xx+math.cos(th)*vel*z;y=yy+math.sin(th)*vel*z+28*z*z
     if (q+z)%1>.13:line(d,[(x,y),(x-math.cos(th)*4,y-math.sin(th)*4)],(int(254*(1-z/3)),int(205*(1-z/2.7)),int(124*(1-z/2.5))),2)
  if t>19:
   for x,y,v,p,c in conf:
    xx=(x+26*math.sin(t*1.2+p))%W;yy=(y+(t-19)*v)%800-45
    if 472<xx<807 and yy<520:continue
    k=3.4*math.sin(t*4+p);d.polygon([(xx-k,yy-2),(xx+k,yy+1),(xx+k+1,yy+4),(xx-k+1,yy+1)],fill=c)
  # Each winner has a different mock jury citation engraved on the stage.
  if t>20.2:
   label='PRIX DU SOURIRE LE PLUS RISQUÉ' if who=='alex' else 'PRIX DU REGARD PANORAMIQUE'
   title(d,267,340,who.upper(),63,'serif');title(d,267,386,'LAURÉAT',21,'sans');title(d,1010,338,'PRIX SPÉCIAL',21,'sans');title(d,1010,378,'DU SOURIRE' if who=='alex' else 'DU REGARD',30,'ital')
 # Filmic transitions: dip at the cut, gold aperture release, warm but no hard strobe.
 fade=smooth(t/.65)
 for cut,half in [(4.5,.22),(8.5,.24),(11.85,.17)]:fade*=.25+.75*smooth(abs(t-cut)/half)
 if fade<1:im=Image.blend(Image.new('RGB',(W,H),'#09070b'),im,fade)
 if 13.72<t<14.42:
  k=.64*(1-abs(t-14.03)/.40);im=Image.blend(im,Image.new('RGB',(W,H),'#efc581'),clamp(k))
 return im
voicepath=str(base/'talking-v6'/f'voice-{who}.wav')
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','-','-i','tools/slot-arena-cinema/sept-or-v7/music.wav','-i',voicepath,'-filter_complex',"[1:a]volume='1-0.8*max(0,min(1,min((t-15.1)/0.38,(19.12-t)/0.48)))':eval=frame[m];[2:a]volume=1.38,adelay=15500:all=1[sp];[m][sp]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.93:level=0[a]",'-map','0:v','-map','[a]','-c:v','libx264','-preset','veryfast','-threads','3','-crf','22','-maxrate','2400k','-bufsize','3600k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest/f'sept-or-{who}-v7.mp4')]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for f in range(816):
 im=night(f/fps)
 if f==788:im.save(dest/f'sept-or-{who}-v7.jpg',quality=86)
 if f==48 and who=='alex':im.save(dest/'sept-or-palace-v7.jpg',quality=82)
 p.stdin.write(im.tobytes())
p.stdin.close();sys.exit(p.wait())
