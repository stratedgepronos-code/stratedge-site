import ctypes as C, numpy as np
from scipy.io.wavfile import write
from scipy.signal import butter,sosfilt
from pathlib import Path
L=C.CDLL('libfluidsynth.so.3'); P=C.c_void_p; I=C.c_int; D=C.c_double; S=C.c_char_p
def fn(n, ret, *args):
 f=getattr(L,n);f.argtypes=args;f.restype=ret;return f
settings=fn('new_fluid_settings',P)();fn('fluid_settings_setnum',I,P,S,D)(settings,b'synth.sample-rate',44100.);fn('fluid_settings_setnum',I,P,S,D)(settings,b'synth.gain',0.85)
s=fn('new_fluid_synth',P,P)(settings);sf=fn('fluid_synth_sfload',I,P,S,I)(s,b'/usr/share/sounds/sf2/TimGM6mb.sf2',1)
sel=fn('fluid_synth_program_select',I,P,I,I,I,I);on=fn('fluid_synth_noteon',I,P,I,I,I);off=fn('fluid_synth_noteoff',I,P,I,I);render=fn('fluid_synth_write_float',I,P,I,P,I,I,P,I,I)
for ch,pr in enumerate([48,49,60,56,46,47,42,11,0,0,52]):sel(s,ch,sf,128 if ch==9 else 0,pr)
events=[]
def note(t,c,n,d,v):
 events.extend([(max(0,t),1,c,n,v),(t+d,0,c,n,0)])
def chord(t,c,ns,d,v):
 for j,n in enumerate(ns):note(t+.012*j,c,n,d,v-j)
# Original through-composed cue: loss of signal, engine breakbeat, silent bridge, final cadence.
from scipy.signal import chirp
sr=44100;dur=38;N=sr*dur
notes=[[38,45,53,57],[34,41,50,53],[31,38,46,53],[33,40,49,52]]
for j in range(4):
 t=.45+2.5*j;ns=notes[j];chord(t,1,ns,2.42,57+j*5);note(t,6,ns[0],2.35,86)
 for k in range(5):note(t+.31*k,4,ns[(k+j)%4]+24,.4,42+k*5)
for j in range(12):
 t=10.62+j*.57;ns=notes[(j//3)%4];note(t,5,ns[0]+12,.4,77+j*2)
 for k in range(3):note(t+k*.19,0,ns[(j+k)%4]+24,.17,64+k*8)
 if j%3==0:chord(t,2,[ns[1]+12,ns[2]+12],1.18,78+j)
for j in range(7):
 t=22.35+j*.535;note(t,6,38+j//2,.45,92);note(t,0,62+j,.43,75+j)
for i,ns in enumerate([[38,45,54,57],[35,42,50,54],[31,38,47,54],[33,40,49,52],[38,45,54,62]]):
 t=26.43+i*2.1;chord(t,1,[n+12 for n in ns],2.04,82);note(t,6,ns[0],1.98,104)
 for k,n in enumerate([[69,74,78],[78,76,74],[71,74,79],[76,73,69],[74,78,81]][i]):
  note(t+.48*k,2,n-12,.55,105-k*4);note(t+.48*k,3,n,.51,85-k*2)
 chord(t+1.41,2,[ns[1]+12,ns[2]+12],.53,91)
 for k in range(8):note(t+k*.26,0,ns[k%4]+24,.20,80+k%3*5)
chord(36.93,2,[50,57,62,66],.9,96);note(36.95,7,86,.95,75)
out=np.zeros((N,2),'f');pos=0
for t,b,c,n,v in sorted(events+[(dur,0,0,0,0)]):
 idx=min(N,int(t*sr));block=out[pos:idx]
 if len(block):render(s,len(block),block.ctypes.data,0,2,block.ctypes.data,1,2)
 (on(s,c,n,v) if b else off(s,c,n));pos=idx
out*=.68; rng=np.random.default_rng(840)
def fx(t,sig,pan=0):
 a=int(t*sr);l=min(len(sig),N-a)
 out[a:a+l]+=sig[:l,None]*np.array([1-pan*.58,1+pan*.58])
def axis(d):return np.arange(int(d*sr))/sr
def noise(x,lo,hi):return sosfilt(butter(3,[lo,hi],fs=sr,btype='bandpass',output='sos'),rng.normal(size=len(x)))
def hit(t,amp=1):
 x=axis(1.45);fx(t,amp*(np.sin(2*np.pi*(37*x+4.2*(1-np.exp(-x*20))))*np.exp(-x*3.1)*.55+noise(x,65,2800)*np.exp(-x*9)*.33))
def rise(t,d,p):
 x=axis(d);env=(x/d)**2;fx(t,(noise(x,240,6300)*.35+chirp(x,68,d,640,'logarithmic')*.16)*env,p)
def pulse(t,n,vol):
 x=axis(.33);f=440*2**((n-69)/12);phase=2*np.pi*f*x
 fx(t,vol*np.tanh(1.85*(np.sin(phase)+.4*np.sin(2*phase)+.27*np.sin(3*phase)))*np.exp(-x*9)*np.minimum(1,x/.009))
x=axis(5.3);fx(.02,(.1*np.sin(2*np.pi*42*x)+.032*noise(x,180,1100))*np.sin(np.pi*x/5.3))
for t,amp in [(1.1,.55),(5.4,1.1),(10.6,1.28),(14.2,.71),(17.78,.44),(22.2,1.2),(26.4,1.5),(28.52,.85),(32.72,.94),(36.95,1.2)]:hit(t,amp)
for t,d,p in [(3.8,1.55,-.7),(8.65,1.92,.72),(15.6,2.13,-.6),(24.05,2.32,.42)]:rise(t,d,p)
for start,end,step in [(5.42,10.58,.23),(10.65,17.5,.285),(22.27,26.3,.138),(26.55,36.78,.264)]:
 for j,t in enumerate(np.arange(start,end,step)):
  pulse(t,[38,38,50,41,38,45,36,43][j%8],.102 if j%4 else .17);x=axis(.085);fx(t,noise(x,5200,12500)*np.exp(-x*53)*(.13 if j%2 else .085),.6*(-1)**j)
  if j%4==2:
   x=axis(.20);fx(t,(noise(x,130,7000)*.38+np.sin(2*np.pi*190*x)*.11)*np.exp(-x*21))
for t,f in [(17.99,710),(18.20,1024),(21.83,490)]:
 x=axis(.10);fx(t,.09*np.sin(2*np.pi*f*x)*np.sin(np.pi*x/.10)**2)
x=axis(4.2);fx(17.93,noise(x,360,2900)*.026*np.sin(np.pi*x/4.2),-.28)
out=np.tanh(out*1.24);out*=.90/np.max(np.abs(out));out[-22050:]*=np.linspace(1,0,22050)[:,None]
write('.v8/score.wav',sr,(out*32767).astype('int16'))
