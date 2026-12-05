from pathlib import Path
import moderngl as gl,subprocess as sp,sys,time
folder=Path(__file__).resolve().parent;out=Path('.v8');out.mkdir(exist_ok=True)
w,h=1120,630;g=gl.create_standalone_context(backend='egl');fb=g.simple_framebuffer((w,h),components=3);fb.use()
p=g.program(vertex_shader='#version 330\nvoid main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*p-1.,0.,1.);}',fragment_shader=(folder/'space.frag').read_text());v=g.vertex_array(p,[]);p['res'].value=(w,h)
enc=sp.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-vf','vflip','-c:v','libx264','-preset','ultrafast','-crf','12','-threads','3','-pix_fmt','yuv420p',str(out/'plate.mp4')],stdin=sp.PIPE)
for i in range(38*24):
 p['t'].value=i/24;v.render(vertices=3);enc.stdin.write(fb.read(components=3,alignment=1))
 if i%120==0:print('Rendered',i,flush=True)
enc.stdin.close();sys.exit(enc.wait())
