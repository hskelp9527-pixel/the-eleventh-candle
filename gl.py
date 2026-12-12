"""Small Windows offscreen GL driver. A hidden context, VAOs and floating point FBOs."""
from ctypes import *
import numpy as np
u,g,o=windll.user32,windll.gdi32,windll.opengl32
P,I,U,F,B,S=c_void_p,c_int,c_uint,c_float,c_ubyte,c_char_p
def fn(lib,name,out,*args):
 f=getattr(lib,name); f.restype=out; f.argtypes=args;return f
h=fn(u,'CreateWindowExW',P,U,c_wchar_p,c_wchar_p,U,I,I,I,I,P,P,P,P)(0,'STATIC','GL',0,0,0,8,8,None,None,None,None)
dc=fn(u,'GetDC',P,P)(h)
pfd=create_string_buffer(40)
pfd[0]=40;pfd[2]=1;pfd[4]=36;pfd[9]=32;pfd[23]=24
fmt=fn(g,'ChoosePixelFormat',I,P,P)(dc,pfd)
assert fn(g,'SetPixelFormat',I,P,I,P)(dc,fmt,pfd)
rc=fn(o,'wglCreateContext',P,P)(dc)
assert fn(o,'wglMakeCurrent',I,P,P)(dc,rc)
proc=fn(o,'wglGetProcAddress',P,S)
def reg(name,sig='',out=None):
 a=[dict(p=P,i=I,u=U,b=B,s=S,f=F,l=c_size_t)[t] for t in sig]
 n='gl'+name; addr=proc(n.encode())
 globals()[name]=WINFUNCTYPE(out,*a)(addr) if addr else fn(o,n,out,*a)
for n,sig in [('CreateShader','u'),('CreateProgram',''),('GetError','')]:reg(n,sig,U)
reg('GetString','u',S)
reg('GetUniformLocation','us',I)
for line in """ShaderSource uipp
CompileShader u
GetShaderiv uup
GetShaderInfoLog uipp
AttachShader uu
DeleteShader u
LinkProgram u
GetProgramiv uup
GetProgramInfoLog uipp
UseProgram u
Uniform1f if
Uniform2f iff
Uniform3f ifff
Uniform4f iffff
Uniform1i ii
UniformMatrix4fv iibp
GenBuffers ip
BindBuffer uu
BufferData ulpu
GenVertexArrays ip
BindVertexArray u
VertexAttribPointer uiu bip
VertexAttribDivisor uu
EnableVertexAttribArray u
GenTextures ip
ActiveTexture u
BindTexture uu
TexImage2D uiiiii uup
TexParameteri uui
GenerateMipmap u
CopyTexSubImage2D uiiiiiii
GenFramebuffers ip
BindFramebuffer uu
FramebufferTexture2D uuuui
DrawBuffers ip
Clear u
ClearColor ffff
Viewport iiii
DrawArrays uii
DrawArraysInstanced uiii
DrawElementsInstanced uiupi
ReadPixels iiiiuup
Enable u
Disable u
DepthMask b
BlendFunc uu
BlendFuncSeparate uuuu
Finish
PixelStorei ui""".splitlines():
 n,*s=line.split();reg(n,''.join(s))
print(GetString(0x1f01),GetString(0x1f02),flush=True)
def gen(f):
 i=U();f(1,byref(i));return i.value
class Program:
 def __init__(self,vs,fs):
  self.id=CreateProgram();self.locs={}
  for t,src in [(35633,vs),(35632,fs)]:
   sh=CreateShader(t);src='#version 450 core\n'+src
   ShaderSource(sh,1,byref(S(src.encode())),None);CompileShader(sh)
   status=I();GetShaderiv(sh,35713,byref(status))
   if not status.value:
    log=create_string_buffer(5000);GetShaderInfoLog(sh,5000,None,log)
    print('\n'.join(str(i+1)+' '+x for i,x in enumerate(src.splitlines())));raise RuntimeError(log.value)
   AttachShader(self.id,sh);DeleteShader(sh)
  LinkProgram(self.id);status=I();GetProgramiv(self.id,35714,byref(status))
  if not status.value:
   log=create_string_buffer(5000);GetProgramInfoLog(self.id,5000,None,log);raise RuntimeError(log.value)
 def __call__(self,**kw):
  UseProgram(self.id)
  for k,v in kw.items():
   if k not in self.locs:self.locs[k]=GetUniformLocation(self.id,k.encode())
   l=self.locs[k]
   if l<0:continue
   if isinstance(v,Tex):
    ActiveTexture(33984+v.unit);BindTexture(3553,v.id);Uniform1i(l,v.unit)
   elif isinstance(v,np.ndarray) and v.size==16:
    a=np.ascontiguousarray(v,'f');UniformMatrix4fv(l,1,1,a.ctypes.data)
   elif np.isscalar(v):Uniform1f(l,v)
   else:[None,Uniform1f,Uniform2f,Uniform3f,Uniform4f][len(v)](l,*v)
class Tex:
 def __init__(self,unit,w,h,kind=34842,data=None,mip=False):
  self.id=gen(GenTextures);self.unit=unit
  ActiveTexture(33984+unit);BindTexture(3553,self.id)
  self.w=w;self.h=h
  d=kind==36012
  TexImage2D(3553,0,kind,w,h,0,6402 if d else 6408,5121 if data is not None else 5126,None if data is None else data.ctypes.data)
  if mip:GenerateMipmap(3553)
  for k,v in [(10241,9987 if mip else 9729),(10240,9729),(10242,33071),(10243,33071)]:TexParameteri(3553,k,v)
class Target:
 def __init__(self,w,h,unit,depth=True,kind=34842):
  self.id=gen(GenFramebuffers);self.w=w;self.h=h
  self.c=Tex(unit,w,h,kind);self.bind(False)
  FramebufferTexture2D(36160,36064,3553,self.c.id,0)
  if depth:self.d=Tex(unit+1,w,h,36012);FramebufferTexture2D(36160,36096,3553,self.d.id,0)
 def bind(self,clear=True):
  BindFramebuffer(36160,self.id);Viewport(0,0,self.w,self.h)
  if clear:Clear(16640)
 def read(self):
  self.bind(False);a=np.empty((self.h,self.w,3),'u1');ReadPixels(0,0,self.w,self.h,6407,5121,a.ctypes.data)
  return a[::-1].copy()
class Mesh:
 def __init__(self,dims,inst=[]):
  self.va=gen(GenVertexArrays);BindVertexArray(self.va)
  self.buf=gen(GenBuffers);self.idx=gen(GenBuffers);self.ins=gen(GenBuffers);self.n=0;self.e=0
  i=0
  for b,dd in [(self.buf,dims),(self.ins,inst)]:
   BindBuffer(34962,b);p=0
   for x in dd:
    EnableVertexAttribArray(i);VertexAttribPointer(i,x,5126,0,sum(dd)*4,p*4);VertexAttribDivisor(i,int(b==self.ins));p+=x;i+=1
 def send(self,data,inds=None):
  BindVertexArray(self.va);a=np.ascontiguousarray(data,'f');self.n=len(a)
  BindBuffer(34962,self.buf);BufferData(34962,a.nbytes,a.ctypes.data,35040)
  self.e=0
  if inds is not None:
   a=np.ascontiguousarray(inds,'uint32');self.e=a.size;BindBuffer(34963,self.idx);BufferData(34963,a.nbytes,a.ctypes.data,35040)
  return self
 def draw(self,instances=None,mode=4):
  BindVertexArray(self.va);n=1
  if instances is not None:
   a=np.ascontiguousarray(instances,'f');n=len(a)
   if not n:return
   BindBuffer(34962,self.ins);BufferData(34962,a.nbytes,a.ctypes.data,35040)
  if self.e:DrawElementsInstanced(mode,self.e,5125,None,n)
  else:DrawArraysInstanced(mode,0,self.n,n)
if __name__=='__main__':
 a=Target(1920,1080,0);ClearColor(1,0,.3,1);a.bind();print(a.read()[0,0],GetError())
