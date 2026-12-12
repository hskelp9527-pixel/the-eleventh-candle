layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in float slot;
struct Surface{mat4 world;vec4 base;vec4 spec;vec4 tag;};
layout(std430,binding=2) readonly buffer Objects { Surface data[]; };
layout(std430,binding=3) readonly buffer Previous { mat4 oldWorld[]; };
out vec4 oldClip, hereClip;
uniform mat4 lastVP;
uniform mat4 vp;uniform float frame,press,stage;
out vec3 wp,N,local;
flat out vec4 albedo,opt,attr;
void main(){
  Surface s=data[int(slot+.1)];
  int type=int(s.tag.x);
  vec3 p=position;
  if(stage>=0.&&s.tag.y<.5&&s.tag.w==2.)p.xy*=vec2(4.8,4.3);
  if(stage>=0.&&s.tag.y<.5&&s.tag.w==3.){p.z+=p.x/7.;p.x*=2.;}
  if(type==42){
    float u=clamp(.5+p.y/38.,0.,1.);
    p.x*=.43+.54*pow(1.-u,3.)+.16*pow(u,18.);
    p.z+=1.32*sin(u*3.141593);
  }
  if(type==2||type==3){
    p.x*=1.-press*.15*pow(abs(p.x)/21.,2.);
    p.z*=1.+press*.032;
  }
  if(type==8||type==9){
    float q=p.z/3.95;
    p.x+=(sin(frame*.21+slot*5.29)*.2+.08*sin(frame*.46+slot))*q*q;
    p.y+=.12*sin(slot+frame*.41)*q*q;
  }
  vec3 w=(s.world*vec4(p,1.)).xyz;
  vec3 n=mat3(s.world)*(normal/max(vec3(.00000001),vec3(dot(s.world[0].xyz,s.world[0].xyz),dot(s.world[1].xyz,s.world[1].xyz),dot(s.world[2].xyz,s.world[2].xyz))));
  if(s.tag.y==1.&&w.y>25.)w.y=25.+.007*(w.y-25.);
  if(type==14)w.z+=.044*sin(w.x*4.+frame*.17)*cos(w.y*4.-frame*.071);
  if(type==35&&frame>3450.)w.x+=.03*p.z*sin(frame*.225+w.y);
  wp=w;local=p;N=n;attr=s.tag;albedo=s.base;opt=s.spec;
  gl_Position=vp*vec4(w,1.);
  hereClip=gl_Position;
  vec3 old=(oldWorld[int(slot+.1)]*vec4(p,1.)).xyz;
  if(s.tag.y==1.&&old.y>25.)old.y=25.+.007*(old.y-25.);
  oldClip=lastVP*vec4(old,1.);
  if(stage==9.&&frame>=2029.&&s.tag.y>.5)gl_Position=vec4(3.,3.,3.,1.);
  if(s.tag.w< -2.5&&frame>=780.&&frame<1720.)gl_Position=vec4(3.,3.,3.,1.);
  if(s.spec.z>0.&&s.spec.w==0.&&frame<=s.spec.z)gl_Position=vec4(3.,3.,3.,1.);
  if(dot(s.world[0].xyz,s.world[0].xyz)<1e-9)gl_Position=vec4(3.,3.,3.,1.);
}
