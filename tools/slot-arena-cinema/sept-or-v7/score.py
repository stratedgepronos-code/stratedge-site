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
# Original overture in D minor, an unsettled dominant and a D-major closing fanfare.
prog=[[50,53,57,64],[46,53,58,62],[43,50,55,58],[45,52,57,61],[50,57,62,65],[48,55,60,64],[46,53,58,62],[45,52,57,61]]
for i,ns in enumerate(prog):
 t=.15+i*1.65;chord(t,1,ns,1.56,55+i*3)
 note(t,6,ns[0]-12,1.48,76)
 for j in range(6):
  note(t+j*.275,4,ns[[0,1,2,3,2,1][j]]+12,.35,46+i*3+j*2)
 if i in (0,2,4,6):note(t,5,38,.85,69+i*3)
 if i>=3:
  for j in range(3):note(t+j*.55,0,ns[j]+12,.35,66+2*i)
for t,n,d in [(1.15,62,.6),(1.96,65,.4),(2.65,69,.9),(4.1,67,.4),(4.65,65,.8),(6.1,62,1.35),(8.42,65,.75),(9.5,69,1.1),(11,70,.6),(12.2,73,.8)]:note(t,2,n,d,76)
for j in range(18):note(12.55+j*.065,9,38,.06,26+3*j)
note(14,9,49,.9,98);chord(14,2,[50,57,62,65],1.2,98);note(14,5,38,1.1,108)
for i,n in enumerate([86,81,77]):note(14.03+i*.15,7,n,1,86)
# Leave space for the acceptance speech; woodblock rimshot immediately after it.
for i,n in enumerate([76,77,81]):note(19.05+i*.13,9,[37,38,49][i],.2,88)
mel=[[69,74,78],[76,74,71],[69,73,76],[74,78,81],[79,78,76],[74,73,69],[71,73,76],[78,76,74]]
for i,ns in enumerate([[50,54,57,62],[43,50,55,59],[45,52,57,61],[50,54,57,62],[47,54,59,62],[42,49,54,57],[45,52,57,61],[50,57,62,66]]):
 t=19.75+i*1.59;chord(t,1,ns,1.53,79);note(t,6,ns[0]-12,1.48,93);note(t,5,38 if i%2==0 else 45,.6,83)
 for j in range(3):
  note(t+j*.53,2,mel[i][j]-12,.44,89);note(t+j*.53,3,mel[i][j],.43,79)
  note(t+j*.53,0,ns[1+j]+12,.46,84)
 for j in range(6):note(t+j*.265,4,ns[(j+i)%4]+12,.32,75)
 if i%2==0:note(t,9,49,.4,62)
chord(32.46,2,[50,57,62,66],1.0,98);chord(32.48,0,[66,69,74],1.1,95);note(32.5,7,86,1.3,83);note(32.47,9,49,.9,95)
N=34*44100;out=np.zeros((N,2),'f');pos=0
for t,b,c,n,v in sorted(events+[(34,0,0,0,0)]):
 idx=min(N,int(t*44100));block=out[pos:idx]
 if len(block):render(s,len(block),block.ctypes.data,0,2,block.ctypes.data,1,2)
 (on(s,c,n,v) if b else off(s,c,n));pos=idx
rng=np.random.default_rng(42)
def fx(t,d,lo,hi,g,env,pan=0):
 k=int(d*44100);q=np.arange(k)/44100;noise=sosfilt(butter(3,[lo,hi],fs=44100,btype='bandpass',output='sos'),rng.normal(size=k));sig=noise*env(q/d)*g; a=int(t*44100);out[a:a+k]+=sig[:,None]*np.array([1-pan*.6,1+pan*.6])
fx(0,4.4,1100,6500,.027,lambda x:np.sin(x*np.pi))
for j in range(19):
 t=rng.uniform(.25,4.2);fx(t,.085,1800,6800,.1,lambda x:np.exp(-x*39)+.5*np.exp(-abs(x-.46)*48),rng.uniform(-1,1))
fx(12.25,1.65,520,7000,.23,lambda x:x**3)
for t,p in [(19.65,-.7),(21,.6),(25.8,-.4),(28.4,.7),(31.4,-.5)]:
 fx(t,.65,210,7200,.23,lambda x:np.exp(-x*6),p)
for j in range(620):
 t=rng.uniform(19.5,32.5);fx(t,.105,800,4000,.055,lambda x:np.exp(-x*13),rng.uniform(-1,1))
out*=.81/max(.01,np.abs(out).max());out[-22050:]*=np.linspace(1,0,22050)[:,None]
write('tools/slot-arena-cinema/sept-or-v7/music.wav',44100,(out*32767).astype('int16'))
