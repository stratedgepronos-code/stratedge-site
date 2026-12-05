from pathlib import Path
import numpy as np,math,subprocess as sp,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.io import wavfile
from functools import lru_cache
who=sys.argv[1];assert who in ('alex','marc');W,H=1120,630;FPS=24;dest=Path('public_html/tournoi-slots/assets');dest.mkdir(exist_ok=True,parents=True);src=Path('tools/slot-arena-cinema')
color='#d8f7f9';gold='#ffc079';grey='#aac0ca';ice='#83e2eb';D=ImageDraw.Draw
fonts='/usr/share/fonts/opentype/urw-base35/'
@lru_cache(None)
def font(n,kind):return ImageFont.truetype(fonts+{'big':'NimbusSansNarrow-Bold','mono':'NimbusMonoPS-Regular','bold':'NimbusMonoPS-Bold','serif':'NimbusRoman-Italic'}[kind]+'.otf',n)
def txt(d,x,y,txt,n,kind='mono',c=color,an='lm'):d.text((x,y),txt,font=font(n,kind),fill=c,anchor=an,stroke_width=1 if n>37 else 0,stroke_fill='#14202c')
def clamp(x):return min(1,max(0,x))
def smooth(x):x=clamp(x);return x*x*(3-2*x)
def lines(d,x,y,w,h,co):
 for xx,a in [(x,1),(x+w,-1)]:
  for yy,b in [(y,1),(y+h,-1)]:d.line([(xx+16*a,yy),(xx,yy),(xx,yy+13*b)],fill=co,width=2)
def box(d,xy,c):d.rectangle(xy,fill=c)
def label(d,x,y,num,words):
 box(d,(x,y,x+43,y+19),'#acdce1');txt(d,x+21,y+11,num,15,'bold','#0c1b26','mm');txt(d,x+54,y+10,words,16,'bold','#c9e6e8')
def head(d,t,cue):
 txt(d,54,46,'S / A',22,'bold',color);d.line((122,37,122,55),fill=grey);txt(d,139,47,'DIRECTION DES ANOMALIES',14,'mono',grey)
 txt(d,1065,47,cue,14,'bold',gold,'rm')
def transmit():
 im1=Image.open(src/'roast-v5'/f'{who}.webp').convert('RGB').resize((384,576))
 im0=Image.open(src/'talking-v6'/f'closed-{who}.webp').convert('RGB').resize((384,576))
 y,x=np.mgrid[0:576,0:384];cx,cy=((195,314) if who=='alex' else (165,294))
 mask=Image.fromarray(np.uint8(255*np.clip((1.15-((x-cx)/88)**2-((y-cy)/66)**2)/.58,0,1)))
 rate,a=wavfile.read(src/'talking-v6'/f'voice-{who}.wav');a=a.astype('f')/32768;k=rate//FPS
 en=np.array([np.sqrt(np.mean(a[i:i+k]**2)) for i in range(0,len(a),k)]);en=np.convolve(np.clip((en/np.percentile(en,83))**.75,0,1),[.13,.74,.13],'same')
 states=[]
 for j in range(15):
  b=np.array(Image.composite(Image.blend(im0,im1,j/14),im1,mask)).astype('f');b=b*.85+np.array([2,12,19]);b[::4]*=.84;states.append(Image.fromarray(np.uint8(np.clip(b,0,255))))
 return states,en
states,en=transmit()
voice=src/'talking-v6'/f'voice-{who}.wav'
def frame(im,t):
 d=D(im)
 if t<5.4:
  head(d,t,'ARCHIVE  //  008')
  if t>0.65:
   x=int(80+16*(1-smooth((t-.65)/.6)));label(d,x,355,'01','ORBITE TERRESTRE')
   txt(d,x,425,'PLUS AUCUN',82,'big');txt(d,x,496,'SIGNAL.',82,'big',gold)
   txt(d,x,568,'DERNIÈRE ÉMISSION   /   SLOT ARENA',16,'mono',grey)
  # Tracking mark over orbital anomaly.
  x=755+int(12*math.sin(t*.75));y=217+int(7*math.cos(t));lines(d,x-26,y-17,52,34,ice)
 elif t<10.6:
  u=t-5.4;head(d,t,'POURSUITE  //  TÉLÉMÉTRIE')
  for i in range(11):
   p=((u*.49+i/11)%1);r=int(20+p*p*420);x=560+int(math.sin(u*.75)*50*(1-p));y=315-int(math.cos(u*.93)*32*(1-p))
   for angle in (0,90,180,270):
    start=angle+6+int(u*6);d.arc((x-r,y-r//2,x+r,y+r//2),start,start+9,fill=tuple(int(j*(.50+.5*p)) for j in (172,202,218)),width=1)
  label(d,78,471,'02','VITESSE DE FUITE');txt(d,78,535,f'{int(2300+u*u*317):05d}',71,'big');txt(d,290,553,'KM / S',17,'bold',ice)
 elif t<17.8:
  u=t-10.6;head(d,t,'CONTACT  //  HORIZON')
  txt(d,76,462,'OBJET 777',66,'big',color);txt(d,79,526,('MASSE : IMPOSSIBLE' if u<3.7 else 'QUELQUE CHOSE NOUS RÉPOND.'),22,'bold',gold)
  for k in range(64):
   v=2+int(13*abs(math.sin(k*.23+u*3)*math.sin(k*.63-u*1.7)));d.line((81+k*3,570-v,81+k*3,570+v),fill='#a4c2c9')
 elif t<22.2:
  u=t-17.8;head(d,t,'CANAL OUVERT  //  DIRECT');scope=(165,79,528,558)
  d.rounded_rectangle(scope,8,fill='#0c1d24',outline='#628893',width=2)
  idx=int((t-18.43)*FPS);opening=round(14*en[idx]) if 0<=idx<len(en) else 14
  portrait=states[opening];angle=1.8*math.sin(u*6) if 0<=idx<len(en) else 0
  portrait=portrait.rotate(angle,Image.Resampling.BICUBIC).crop((12,6,372,483)).resize((339,447))
  im.paste(portrait,(177,91));lines(d,177,91,339,447,ice)
  # Sliding scan across the broadcast, no fullscreen flashes.
  yy=98+int((u*.65%1)*422);d.line((181,yy,511,yy),fill='#78b5b5')
  label(d,566,166,'03','SIGNAL DÉCODÉ');txt(d,565,252,who.upper(),86,'big',gold)
  txt(d,569,326,'PILOTE NON AUTORISÉ',21,'bold');txt(d,570,365,'Transmission entrante…',23,'serif',grey)
  for k in range(43):
   e=en[min(len(en)-1,max(0,idx))] if 0<=idx<len(en) else .03
   v=2+int((2+e*27)*abs(math.sin(k*.38+u*11)*math.cos(k*.25-u*9)));d.line((572+k*6,431-v,572+k*6,431+v),fill=ice,width=3)
 elif t<26.4:
  u=t-22.2;head(d,t,'RUPTURE  //  EXFILTRATION')
  label(d,80,443,'04','PROTOCOLE DE RETOUR')
  txt(d,78,518,'ACCROCHEZ-VOUS.',68,'big',color)
  d.rectangle((80,569,511,574),fill='#294554');d.rectangle((80,569,80+int(431*smooth(u/4.15)),574),fill=gold)
 else:
  # Final trophy plate holds a clean lower third for the live champion name and score.
  head(d,t,'DOSSIER 008  //  CLASSÉ')
  if t>28:
   txt(d,118,200,'P I L O T E',15,'bold',grey);txt(d,114,250,who.upper(),56,'big',color)
   if who=='alex':one,two='PERMIS','SUSPENDU'
   else:one,two='PILOTAGE','À VUE'
   txt(d,1005,200,one,16,'bold',grey,'rm');txt(d,1008,245,two,35,'big',gold,'rm')
 return im
read=sp.Popen(['ffmpeg','-v','error','-i','.v8/plate.mp4','-pix_fmt','rgb24','-f','rawvideo','-threads','2','-'],stdout=sp.PIPE)
mix="[1:a]volume='1-.79*max(0,min(1,min((t-18.03)/.34,(22.09-t)/.42)))':eval=frame[m];[2:a]volume=1.40,adelay=18430:all=1[v];[m][v]amix=inputs=2:duration=first:normalize=0,alimiter=limit=.94:level=0[a]"
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','.v8/score.wav','-i',str(voice),'-filter_complex',mix,'-map','0:v','-map','[a]','-c:v','libx264','-threads','4','-preset','fast','-crf','21','-maxrate','1850k','-bufsize','3000k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',str(dest/f'arena-v8-{who}.mp4')]
enc=sp.Popen(cmd,stdin=sp.PIPE)
for i in range(38*24):
 data=read.stdout.read(W*H*3);assert len(data)==W*H*3
 im=frame(Image.frombytes('RGB',(W,H),data),i/24);enc.stdin.write(im.tobytes())
 if i==846:im.save(dest/f'arena-v8-{who}.jpg',quality=87)
 if i==8 and who=='alex':im.save(dest/'arena-v8-intro.jpg',quality=82)
enc.stdin.close();assert read.wait()==0;sys.exit(enc.wait())
