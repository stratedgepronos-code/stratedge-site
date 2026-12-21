from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt,chirp
import numpy as np
from pathlib import Path
Path('render').mkdir(exist_ok=True)
sr=44100;D=30;out=np.zeros((sr*D,2));rng=np.random.default_rng(744)
def axis(d):return np.arange(int(sr*d))/sr
def put(t,a,p=0):
 i=round(t*sr);l=min(len(a),len(out)-i)
 if l>0:out[i:i+l]+=a[:l,None]*[1-p*.5,1+p*.5]
def bp(x,l,h):return sosfilt(butter(2,[l,h],fs=sr,btype='bandpass',output='sos'),x)
def hiss(x,l,h):return bp(rng.normal(size=len(x)),l,h)
def osc(t,n,d,g,kind,p=0):
 x=axis(d);f=440*2**((n-69)/12);q=2*np.pi*f*x;fade=np.minimum(1,x/.009)*np.clip((d-x)/.065,0,1)
 if kind==0:a=np.tanh(1.7*np.sin(q)+.45*np.sin(2*q)+.12*np.sin(3*q))*np.exp(-x*3.2)
 if kind==1:a=np.sin(q+1.6*np.sin(q*2)*np.exp(-6*x))*.68+.27*np.sin(q*2.008)+.17*np.sin(q*.998);a*=np.exp(-x*3.9)
 if kind==2:
  a=sum(np.sin(q*i*det+np.sin(x*26)*.065)/i for i in range(1,7) for det in [.995,1.005])*.38;a*=np.minimum(1,x/.17)
 if kind==3:a=np.sin(q*1.001+.22*np.sin(26*x))*.8+.3*np.sin(q*2)+.18*np.sin(q*3.005)
 put(t,a*fade*g,p)
def beat(t,loud):
 x=axis(.54);put(t,loud*(.65*np.sin(6.283*(46*x+2.35*(1-np.exp(-x*42))))*np.exp(-8*x)+.13*hiss(x,2500,7900)*np.exp(-x*96)))
def sn(t):
 x=axis(.33);put(t,(.23*np.sin(1210*x)*np.exp(-x*34)+.41*hiss(x,700,7800)*np.exp(-x*14)))
def rush(t,d,vol,pan):
 x=axis(d);put(t,vol*(.35*hiss(x,110,5500)+.12*chirp(x,120,d,660,'logarithmic'))*np.sin(np.pi*x/d)**3,pan)
def rev(t,d,lo,hi,pan):
 x=axis(d);q=6.283*(lo*x+(hi-lo)*x*x/(2*d));a=sum(np.sin(q*k)/k**.75 for k in (1,2,3,4,6,9,12));put(t,.133*(np.tanh(a*1.7)+.75*hiss(x,120,2400))*np.sin(np.pi*x/d)**.65,pan)
for t,d,l,h,p in [(0,2.95,29,55,-.3),(2.55,1.65,34,136,.5),(4,2.48,71,198,-.4),(6.1,2.42,113,215,.6),(8.3,1.69,145,55,-.5),(13.7,2.8,46,213,.2),(16.4,1.48,155,48,-.4)]:rev(t,d,l,h,p)
for i,f in enumerate([580,580,580,1180]):
 x=axis(.23 if i<3 else .52);put(.48+i*.8,.18*np.sin(x*f*6.28)*np.minimum(1,x/.012)*np.exp(-x*6))
for t,d in [(2.34,1.3),(5.4,1.67),(8.6,1.18),(13.38,1.32),(16.32,1.92),(18.66,1.4),(22.58,1.17),(26,1.24)]:rush(t,d,.86,.43)
s=.2
for i in range(36):
 t=2.88+i*.8
 if 9.7<t<13.9:continue
 n=[38,34,41,36][(i//2)%4];ns=[n,n+7,n+12,n+15 if n==38 else n+16]
 if i%2==0:
  for j,nn in enumerate(ns):osc(t,nn+12,1.68,.112,2,(j-1.6)*.52)
  x=axis(.94);put(t,.17*hiss(x,5200,14500)*np.exp(-x*4.8),.25)
 for k in range(4):
  a=t+k*s
  if k%2==0:beat(a,1 if k==0 else .60)
  else:sn(a)
  osc(a,n+([0,12,0,7][k] if i>17 else 0),.186,.235,0)
  osc(a+.093,ns[(k+i)%4]+24,.27,.12,1,.48*(-1)**k)
  x=axis(.075);put(a+.1,.112*hiss(x,6800,14800)*np.exp(-x*58),.37*(-1)**k)
 if i>=19:
  melody=[74,77,81,79,77,74,72,69,70,74,77,81,79,76,72,69]
  for k in range(2):
   nn=melody[(i*2+k)%16];osc(t+k*.4,nn,.35,.174,3);osc(t+k*.4+.24,nn,.34,.06,3,-.56)
for t in [2.91,6.42,9.82,14.01,17.92,20.44,26.8]:
 x=axis(1.65);put(t,.45*(np.sin(6.28*(36*x+3.4*(1-np.exp(-x*30))))+.78*hiss(x,90,1600))*np.exp(-x*3.5))
for j in range(40):
 t=rng.uniform(18.25,28.8);x=axis(.17);put(t,.13*hiss(x,440,7000)*np.exp(-x*27),rng.uniform(-1,1))
q=np.arange(len(out))/sr;out*=np.interp(q,[0,.3,9.74,10.03,13.63,14,28.68,30],[0,1,1,.12,.12,1,1,0])[:,None]
out=np.tanh(out*1.3)*.84;write('render/music.wav',sr,(out*32767).astype('int16'))
