#version 330
uniform float t;
uniform vec2 res;
out vec4 frag;
const float PI=3.141593;
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float hash(vec2 p){vec3 p3=fract(vec3(p.xyx)*.1031);p3+=dot(p3,p3.yzx+33.33);return fract((p3.x+p3.y)*p3.z);}
float noise2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
float fb(vec2 p){float v=0.,w=.55;for(int j=0;j<4;j++){v+=noise2(p)*w;p=rot(.54)*p*2.05+3.2;w*=.5;}return v;}
float stars(vec2 p,float sc,float thresh){p*=sc;vec2 id=floor(p),f=fract(p)-.5;float n=hash(id);vec2 shift=vec2(hash(id+67.),hash(id-29.))-.5;float d=length(f-shift*.63);return smoothstep(thresh,1.,n)*exp(-d*d*140.);}
vec3 space(vec2 uv,float drift){vec2 p=uv+vec2(.013*drift,-.004*drift);float dust=pow(fb(p*2.6+3.),2.8)*exp(-abs(p.y+.4*p.x-.12)*2.);return vec3(.006,.009,.023)+dust*vec3(.36,.19,.51)+(stars(p,109.,.91)*.8+stars(p,51.,.964)*1.4+stars(p,219.,.84)*.37)*vec3(.83,.89,1);}
float sdBox(vec2 p,vec2 b){vec2 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,q.y),0.);}
float bar(vec2 p,vec2 a,vec2 b,float w){vec2 d=b-a;return sdBox(vec2(dot(p-(a+b)/2.,normalize(d)),dot(p-(a+b)/2.,normalize(vec2(-d.y,d.x)))),vec2(length(d)/2.,w));}
float seven(vec2 p){return min(sdBox(p-vec2(0,.67),vec2(.53,.136)),bar(p,vec2(.42,.65),vec2(-.24,-.7),.139));}
float objectSDF(vec3 p){
 float angl=-.29+sin(t*.75)*.17+1.7*exp(-max(0.,t-26.)*1.5);
 p.xz=rot(angl)*p.xz;p.yz=rot(-.04)*p.yz;
 vec3 a=p;float x=clamp(round(a.x/1.18),-1.,1.);a.x-=1.18*x;
 float d=seven(a.xy),z=abs(a.z)-.135;float bevel=length(max(vec2(d,z),0.))+min(max(d,z),0.)-.037;
 vec2 c=vec2(length(p.xz/vec2(1.,.48))-2.01,abs(p.y+.94)-.095);
 return min(bevel,length(max(c,0.))+min(max(c.x,c.y),0.)-.045);}
vec3 norm(vec3 p){vec2 e=vec2(.001,0);return normalize(vec3(objectSDF(p+e.xyy)-objectSDF(p-e.xyy),objectSDF(p+e.yxy)-objectSDF(p-e.yxy),objectSDF(p+e.yyx)-objectSDF(p-e.yyx)));}
vec3 bh(vec2 uv,float T,bool finale){
 vec2 center=finale?vec2(.0,-.42):vec2(.19-.085*(T-10.),.13);vec2 p=uv-center;
 float zoom=finale?1.56:1.+.044*(T-10.);p/=zoom;p*=rot(finale?.10:-.24+.012*(T-10.));
 float rad=finale?.65:.33,r=length(p);vec3 bg=space(uv+(p/max(r,.08))*.043/max(r,.10),T);
 float ring=exp(-abs(r-rad)*110.)+.26*exp(-abs(r-rad)*18.);
 float shadow=smoothstep(rad*.96,rad*1.08,r);
 vec3 col=bg*shadow;vec3 hot=vec3(1.75,.60,.14),flame=vec3(1.5,1.13,.63);
 // Tilted accretion disk plus the far side folded around the photon sphere.
 float bend=rad*.86*exp(-pow(p.x/(rad*.91),2.));float y=p.y-bend;float h=.045+.066*abs(p.x);
 float grain=fb(vec2(p.x*13.+T*.28,y*75.-T*.51));float band=exp(-abs(y)/h*2.2);
 float jet=band*(.35+grain*1.9)*exp(-abs(p.x)*1.55)*smoothstep(rad*.78,rad*1.13,r);
 float ry=p.y+.045+.027*sin(p.x*2.);float width=.012+.11*abs(p.x);
 float field=fb(vec2(p.x*7.2+T*.24,ry*68.-T*.53));float ribbon=exp(-abs(ry)/width*1.8)*(.2+field*1.7)*exp(-abs(p.x)*1.14);
 col+=mix(hot,flame,grain)*jet*1.75+mix(hot,flame,field)*ribbon*2.7+hot*ring*.85;
 col+=vec3(1.,.37,.12)*exp(-abs(p.y)/.009)*exp(-abs(p.x)*2.1)*.33;
 return col;}
void main(){
 vec2 uv=(gl_FragCoord.xy-.5*res)/res.y;vec3 c=vec3(0);float T=t;
 if(T<5.4){
  vec2 p=uv*rot(-.23+.018*T);vec2 cc=vec2(.24-.034*T,-1.57-.013*T);float R=1.61;vec2 d=p-cc;float r=length(d),z=sqrt(max(0.,R*R-r*r));vec3 n=normalize(vec3(d,z));vec3 l=normalize(vec3(-.71,.50,-.33));float light=max(0.,dot(n,l));float rim=exp(-abs(r-R)*85.);
  c=space(p,T);float tex=fb(vec2(atan(n.x,n.z)*4.+T*.024,asin(n.y)*6.));float clouds=fb(vec2(atan(n.x,n.z)*10.+T*.05,asin(n.y)*14.));float night=stars(n.xy*1.8,350.,.92)*smoothstep(.39,.55,tex);
  if(r<R)c=vec3(.006,.018,.053)+light*mix(vec3(.034,.11,.17),vec3(.45,.50,.48),smoothstep(.42,.63,tex))+pow(light,.7)*pow(clouds,2.)*.50+night*vec3(.81,.34,.08)*.7;
  c+=rim*vec3(.22,.55,.98)*(.44+light*1.5);vec2 sun=p-vec2(-.40+.03*T,-.078);float sl=length(sun);c+=vec3(1,.56,.24)*(.032/(sl+.016)+.28*exp(-abs(sun.y)*95.-abs(sun.x)*2.));
 }else if(T<10.6|| (T>=22.2&&T<26.4)){
  bool fast=T>20.;float s=fast?T-22.2:T-5.4;
  vec2 p=uv-vec2(.1*sin(s*.75),.075*cos(s*.93));p*=rot((fast?-.32:.17)*s);float r=max(length(p),.004);float ang=atan(p.y,p.x);float z=1./r;
  float depth=z+(fast?10.:4.)*s+s*s*.8;vec2 g=vec2((ang/6.283+.5)*32.,depth*.55);float cell=hash(floor(g));vec2 f=fract(g);float grid=exp(-min(f.y,1.-f.y)*22.)+exp(-min(f.x,1.-f.x)*35.)*.4;
  float edge=exp(-abs(fract(depth*.26)-.5)*43.);float rays=pow(.5+.5*cos(ang*183.+sin(ang*39.)),19.)*pow(r,.85);
  vec3 a=fast?vec3(.22,.87,1.):vec3(.16,.58,1.);vec3 b=fast?vec3(1.6,.53,.15):vec3(1.31,.37,.09);
  c=space(uv,T)*.4+mix(a,b,step(.70,cell))*(.035+cell*.19+grid*.67)*smoothstep(.04,.7,r)+b*edge*(.18+r*.9)+a*rays*.65;
  c+=a*exp(-r*21.)*(fast?.9:.40);
 }else if(T<17.8){c=bh(uv,T,false);}
 else if(T<22.2){c=space(uv*1.3,T)*.6+vec3(.03,.21,.25)*exp(-abs(uv.y+.1)*3.);}
 else{
  c=bh(uv,17.,true)*.83;vec2 p=uv-vec2(0,.13);float pull=1.+.52*exp(-max(0.,T-26.4)*.7);vec3 ro=vec3(0,.20,4.9/pull);vec3 rd=normalize(vec3(p*2.28,-1.46));float travel=0.;bool hit=false;
  if(abs(p.x)<.88&&abs(p.y)<.55){for(int i=0;i<48;i++){float h=objectSDF(ro+rd*travel);if(h<.0018){hit=true;break;}travel+=h*.88;if(travel>9.)break;}}
  if(hit){vec3 pt=ro+rd*travel,n=norm(pt),rf=reflect(rd,n);float fres=pow(1.-max(dot(n,-rd),0.),3.);float str=pow(.5+.5*sin(rf.y*13.+rf.x*4.+T*.34),4.);
  float key=pow(max(dot(rf,normalize(vec3(-.42,.35,1))),0.),22.);float bevel=pow(max(dot(n,normalize(vec3(-.5,.72,.6))),0.),2.);
  float mir=.12+.40*str+.62*bevel+1.4*key+.42*fres;vec3 gold=vec3(1.,.55,.15);
  c=gold*mir+vec3(1.,.89,.59)*(key*1.7+fres*.28)+vec3(.08,.13,.23)*max(0.,rf.x)*.8;}
 }
 float v=clamp(1.-.34*dot(uv,uv),.40,1.);c=1.-exp(-c*1.32);c=pow(max(c,0.),vec3(.86))*v;
 float fade=smoothstep(0.,.7,T);for(int i=0;i<3;i++){float cut=i==0?5.4:i==1?10.6:17.8;fade*=.20+.8*smoothstep(0.,.16,abs(T-cut));}
 c*=fade;frag=vec4(c,1.);
}
