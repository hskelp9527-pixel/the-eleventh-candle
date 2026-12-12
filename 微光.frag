in vec3 wp,N,local;
flat in vec4 albedo,opt,attr;
layout(location=0) out vec4 pixel;
in vec4 oldClip,hereClip;
layout(location=1) out vec2 velocity;
uniform vec3 eye;
uniform float frame,pass,scaleShadow,night;
uniform mat4 lightVP,mirrorVP;
uniform sampler2D shadowTex,mirrorTex;
uniform vec4 candles[11];
uniform vec3 cursor,feetA,feetB,headXYZ;
uniform vec4 guide,voice0,voice1,voice2;
uniform float stage;
uniform vec4 motes[10];
const vec3 L=vec3(.543,-.488,.683);
const vec3 rim=vec3(-.614,.728,.305);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float hash(vec3 p){p=fract(p*.1031);p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float noise3(vec3 p){
 vec3 i=floor(p),w=fract(p); w=w*w*(3.-2.*w);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),w.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),w.x),w.y),
 mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),w.x),mix(hash(i+vec3(0,1,1)),hash(i+1.),w.x),w.y),w.z);
}
#include "雨幕.glsl"
#include "针脚.glsl"
#include "屏中画.glsl"
float shadow(vec3 n){
 vec3 v=(lightVP*vec4(wp+n*scaleShadow*.00071,1.)).xyz*.5+.5;
 if(any(greaterThan(abs(v.xy-.5),vec2(.499))))return 1.;
 float d=0.,r=1./float(textureSize(shadowTex,0).x);
 float bias=.000025+scaleShadow*.00024/700.;
 vec2 spun=vec2(1.,0.);
 for(int i=0;i<14;i++){
  float l=texture(shadowTex,v.xy+spun*r*sqrt(float(i)+.5)*1.15).x;
  d+=smoothstep(-bias,bias,l-v.z+2.*bias);
  spun=mat2(-.7374,.6755,-.6755,-.7374)*spun;
 }
 return d/14.;
}
vec3 studio(vec3 r,float rough){
 float h=smoothstep(-.58,.65,r.z);
 vec3 c=mix(vec3(.085,.042,.023),vec3(.16,.235,.44),h);
 float b=.022+rough*.11;
 vec2 p=r.xz/max(.04,abs(r.y));
 float k=(1.-smoothstep(.15,.15+b,abs(p.x+.63)))*(1.-smoothstep(.62,.62+b,abs(p.y-.66)));
 k+=.61*(1.-smoothstep(.05,.05+b,abs(p.x+.33)))*(1.-smoothstep(.62,.62+b,abs(p.y-.66)));
 return c+k*vec3(1.7,2.51,3.7)+vec3(3.2,1.52,.39)*pow(max(dot(r,L),0.),mix(70.,6.,rough))+
  vec3(1.12,1.41,2.3)*pow(max(dot(r,rim),0.),mix(48.,5.,rough));
}
vec3 specular(vec3 n,vec3 v,vec3 l,vec3 f0,float r){
 vec3 h=normalize(v+l);float nl=sat(dot(n,l)),nv=max(.04,dot(n,v)),nh=sat(dot(n,h)),vh=sat(dot(v,h));
 float a2=sq(r*r),D=a2/(3.14159*sq(nh*nh*(a2-1.)+1.));
 float k=sq(r+1.)*.125;
 return (f0+(1.-f0)*pow(1.-vh,5.))*D*nl/max(.08,4.*mix(nv,1.,k)*mix(nl,1.,k));
}
void main(){
 velocity=vec2(0.);
 if(oldClip.w>.000001)velocity=.50*(hereClip.xy/hereClip.w-oldClip.xy/oldClip.w);
 if(dot(velocity,velocity)>.0064)velocity=vec2(0.);
 int m=int(attr.x);
 if(opt.z>0.&&opt.w==0.&&frame<=opt.z)discard;
 if(m==22&&attr.y>.5&&frame>=1080.)discard;
 if(stage>=0.&&attr.y<.5&&attr.w>.5&&abs(local.y-7.92)<.0001)discard;
 vec3 v=normalize(eye-wp);
 vec3 n=normalize(N);
 if(dot(n,v)<0.)n=-n;
 vec3 p=local,c=albedo.rgb;
 if(frame<641.&&attr.y>.5&&wp.y>24.92){
    if(m==3)discard;
    pixel=flatHero(m,int(attr.w),c,local,wp,(inHood*vec4(wp,1.)).xyz);
    return;
 }
 float rough=albedo.a,metal=opt.x,glow=opt.y,alpha=1.;
 float nv=sat(dot(n,v)),fres=pow(1.-nv,3.);
 float micro=hash(floor(p*21.))-.5;
 vec3 r=reflect(-v,n);
 if(m==8||m==9){
    float y=sat(p.z/3.93);
    vec3 foot=(m==8)?vec3(.088,.043,.51):vec3(.04,.16,1.6);
    vec3 tip=(m==8)?vec3(3.3,.217,.007):vec3(.012,.65,3.71);
    vec3 core=(m==8)?vec3(9.2,5.22,1.35):vec3(.37,3.2,7.);
    vec3 color=mix(foot,mix(tip,core,smoothstep(.03,.75,nv)*(1.-smoothstep(.27,.98,y))),smoothstep(.025,.28,y));
    pixel=vec4(color*(.44+.75*nv)*(.8+.2*sin(frame*.21+wp.y)),1.);return;
 }
 if(m==1){
    vec3 q=p*vec3(.025,.76,1.);
    float b=noise3(q*.51);
    float t=sin(q.y*5.3+b*12.+noise3(q*2.)*.95);
    c=mix(vec3(.047,.012,.006),vec3(.213,.070,.025),.14+.52*b+.13*t+.105*micro);
    c*=.91+.14*noise3(q*vec3(1.9,22.,5.));
    rough=.47+.13*t;
 }
 if(m==6){
    vec3 col=nightglass(r,wp.xz);
    if(frame<639.)col=mix(paperNight(wp.xz),col,smoothstep(486.,639.,frame));
    vec2 d=(wp.xz-guide.xz);
    col+=vec3(.86,.28,.047)*exp(-length(d)*.16)*smoothstep(0.,3.,guide.w)*.53;
    pixel=vec4(col,1.);return;
 }
 if(m==7){
    // Thin dielectric highlight, clear at normal incidence.
    vec3 col=studio(r,.12);
    float edge=pow(1.-nv,4.);
    float a=.009+.24*edge+.04*smoothstep(.4,2.,col.r);
    if(frame>=841.&&frame<=2160.)a*=.63;
    pixel=vec4(.51*col+vec3(.09,.17,.22)*edge,a);return;
 }
 if(m==10){
    float grain=noise3(p*2.43)*.75+noise3(p*8.7)*.25;
    c=mix(vec3(.41,.134,.039),vec3(.92,.504,.207),grain);c*=.92+.17*micro;
    float holes=smoothstep(.625,.85,noise3(p*2.3))*smoothstep(.33,.58,noise3(p*5.));
    c*=1.-.66*holes-.38*smoothstep(.63,.85,noise3(p*7.3));
 }
 if(m==11)c=mix(vec3(.87,.616,.372),vec3(1.,.933,.795),.53+.26*noise3(p*4.3))*(.99+.064*micro);
 if(m==12){
    float h=p.z+.47*(noise3(p*2.5)-.5);
    float d=noise3(p*7.6);
    c=mix(vec3(.93,.176,.044),vec3(.79,.008,.022),smoothstep(-.65,1.8,h));
    c=mix(c,vec3(.36,.002,.021),smoothstep(2.1,5.5,h))*(.72+.49*d);
    rough=.29+.11*d;
 }
 if(m==13){
    c*=.96+.15*micro+.052*noise3(p*6.);
    if(wp.x<0.)c*=vec3(1.,.89,.72);
 }
 if(m==14){
    vec3 g=vec3(.10*sin(3.*p.x+frame*.15),.14*cos(3.7*p.y+frame*.07),0.);
    n=normalize(n+g);
    c=mix(vec3(.002,.063,.161),vec3(.018,.43,.52),noise3(p*2.+frame*.008));rough=.22;
 }
 if(m==15)c*=.96+.105*micro;
 if(m==26)c*=.83+.16*sin(local.x*30.+local.z*2.);
 if(m==27){
    vec3 aurora=mix(vec3(.058,.62,.29),vec3(.26,.066,.7),.5+.5*sin(wp.x*.57+frame*.034+wp.z*1.75));
    pixel=vec4(aurora*(1.55+.45*sin(wp.x*6.2+frame*.1)),1.);return;
 }
 if(m==28){c=vec3(.006,.012,.041);rough=.84;metal=0.;}
 if(m==29)c=vec3(.25,.38,.52);
 if(m==16){
    if(pass<.5&&frame>2770.&&frame<2838.){
      vec3 dir=normalize(wp-vec3(104,-66,19.265));
      vec4 st=mirrorVP*vec4(vec3(104,-66,19.265)+normalize(r)*57.,1.);
      vec2 uv=st.xy/st.w*.5+.5;
      vec3 col=studio(r,.08);
      if(st.w>0.&&max(abs(uv.x-.5),abs(uv.y-.5))<.5)col=mix(col,texture(mirrorTex,uv).rgb,.97);
      pixel=vec4(col*vec3(.94,.97,1.05)+.046,1.);return;
    }
 }
 if(m==18){pixel=vec4(vec3(.052,.59,1.46)*2.,1.);return;}
 if(m==19)c=vec3(1.,.49,.16);
 if(m==20){
    float sweep=frame-3208.-(wp.x-42.)*.143;
    if(sweep<0.||frame>=3315.&&frame<3521.)discard;
    float a=smoothstep(.0,9.,sweep);
    if(frame<3315.)a*=1.-smoothstep(3301.,3314.,frame);
    if(frame>=3521.)a*=smoothstep(3521.,3534.,frame);
    pixel=vec4(mix(vec3(.006,.013,.038),vec3(2.,1.48,.765)+vec3(1.5,.66,.09)*exp(-abs(sweep-8.)*.12),a),1.);return;
 }
 if(m==38){
    float count=clamp(1.-abs(wp.x+75.)/26.,0.,1.);
    float t=smoothstep(249.+count*87.,259.+count*87.,frame);
    glow+=t*(2.3+sin(wp.x*3.+frame*.076));
 }
 if(m==39||m==40){
    float pulse=(m==39?exp(-abs(frame-382.)*.048)+exp(-abs(frame-2679.)*.056):exp(-abs(frame-2631.)*.055)+smoothstep(2937.,3011.,frame)*.6);
    if(m==39){c=vec3(.013,.054,.094);glow=0.;}
    if(m==40)c=vec3(.024,.007,.008);
    c+=vec3(.001,.45,1.32)*pulse;
 }
 if(m==21)c*=.93+.12*micro;
 if(m==23)c*=.82+.31*noise3(p*10.);
 float sh=shadow(n);
 float nl=max(0.,dot(n,L));
 float back=sat(dot(n,rim));
 vec3 bounce=mix(vec3(.265,.102,.048),vec3(.16,.42,.68),n.z*.5+.5);
 vec3 area=mix(vec3(1.51,1.075,.65),vec3(.41,.276,.198),night);
 vec3 lit=bounce*(.49-.23*night)+area*(.07+.79*sh)*nl+vec3(.095,.263,.524)*back;
 lit+=vec3(.20,.305,.448)*sat(dot(n,vec3(-.483,-.74,.468)))*(.89-.49*night);
 if(attr.y>.5)lit+=vec3(.035,.068,.121)+vec3(.093,.13,.173)*fres;
 if(attr.z>.5&&wp.z<14.3){
    float i=mod(opt.z*.11,2.);
    float f0=opt.z;
    if(f0>0.&&frame>f0)lit+=mix(vec3(1.,.51,.16),vec3(.084,.674,1.),step(1.,i))*(.17+1.01*exp(-abs(f0+7.-frame)*.022))*(.34+.66*nv);
    lit+=vec3(.16,.2,.24)*(.7+.3*n.z);
 }
 if(stage>=0.){
    vec3 key=mix(vec3(.11,.42,.69),vec3(1.5,.54,.094),sat(.5+.52*sin(stage*2.48+1.)));
    lit=lit*.79+key*pow(sat(dot(n,normalize(vec3(-.62,.72,.31)))),1.9)*1.44;
    if(m==28||m==14||m==23)lit*=.68;
    if(m==14){
        float caustic=pow(sat(.54+.35*sin(2.*wp.x+.52*sin(5.*wp.y)+frame*.065)+.32*cos(2.1*wp.y+frame*.058)),6.);
        c+=vec3(.008,.118,.137)*caustic;
    }
 }
 if(m==11||m==12||m==10||m==13)lit+=vec3(.154,.095,.042)*(.35+.65*fres);
 vec3 f0=mix(vec3(.037),c,metal);
 vec3 spec=specular(n,v,L,f0,.205+rough*.66)*area*(.08+.87*sh)+specular(n,v,rim,f0,.281+rough*.52)*vec3(.34,.61,1.);
 vec3 env=studio(r,rough)*(f0+(1.-f0)*pow(1.-nv,5.))*(1.-.8*rough);
 if(m==5){env*=.83;env+=vec3(.026,.052,.099)*(.38+.62*n.z);spec*=.46;}
 vec3 hot=vec3(0);
 if(frame>2330.&&frame<3500.&&wp.x>69.){
   for(int i=0;i<11;i++){
    vec4 a=candles[i];if(a.w<.001)continue;
    vec3 d=a.xyz-wp;float dd=dot(d,d);vec3 l=d*inversesqrt(max(.00001,dd));
    vec3 e=(i==10?vec3(.007,.384,1.)*88.:vec3(1.,.302,.041)*22.)*a.w/(dd+1.84);
    float pr=(m==5?.17:rough*.71+.23);
    hot+=e*(sat(dot(n,l))+.09);
    spec+=e*specular(n,v,l,f0,pr)*.72;
    if(m==5)spec+=e*10.7*pow(sat(dot(l,r)),724.);
   }
 }
 if(attr.y==1.||m==11||m==16){
   vec3 delta=cursor-wp;
   hot+=vec3(.011,.41,.94)*13.7/(1.8+dot(delta,delta));
 }
 if(guide.w>.001){
    vec3 d=guide.xyz-wp;
    float d2=dot(d,d);
    vec3 l=normalize(d);
    vec3 power=vec3(1.,.38,.073)*guide.w*15./(d2+6.);
    hot+=power*(sat(dot(n,l))+.04);
    spec+=power*specular(n,v,l,f0,.28+rough*.54);
    if(m==5)spec+=power*(.13+7.1*pow(sat(dot(l,r)),110.));
 }
 if(frame>=2161.&&frame<=2607.){
    for(int j=0;j<10;j++){
        vec3 d=motes[j].xyz-wp;
        hot+=vec3(1.,.354,.058)*motes[j].w*14.*sat(dot(n,normalize(d)))/(14.+dot(d,d));
    }
 }
 if(attr.y>.5){
    float edge=pow(1.-nv,2.);
    float k=sat(dot(n,vec3(.87,.46,.25)));
    spec+=vec3(1.,.341,.105)*edge*k*(m==5?.33:.97);
    if(m==5){
        float sw=exp(-abs(r.x-.54*r.z+.78)*14.)*.044;
        env+=vec3(.54,.89,1.)*sw;
        env+=vec3(.012,.041,.083)*smoothstep(-.03,.31,r.z);
    }
 }
 if(m==1){env*=.21;spec*=.43;lit*=vec3(.8,.72,.62);}
 if(m==28||m==14||m==15){spec*=.53;env*=.45;}
 if(m==11||m==13)lit*=.85;
 if(m==5){
    // The screen is black glass. Retain the blue sky, the lamp and small specular points.
    float strip=exp(-abs(r.x-.47*r.z+.67)*14.);
    float slide=smoothstep(.13,.25,r.z-.28*r.x);
    vec2 u=p.xz/vec2(12.2,8.2);
    env*=frame>=2330.?.47:.67;
    env+=vec3(.008,.016,.034)*slide+vec3(.048,.077,.155)*strip*slide;
    env+=vec3(.024,.065,.122)*pow(sat(dot(r,normalize(vec3(.45,-.84,.31)))),36.);
    env+=vec3(.022,.051,.096)*exp(-abs(u.y+.95)*6.);
    float stray=pow(sat(dot(r,normalize(vec3(-.67,-.66,.346)))),37.);
    env+=vec3(.063,.089,.184)*stray;
    spec*=.68;
 }
 if(m==12)spec*=.63;
 if(m==2||m==3)lit*=.91;
 if(m==26)lit*=.69;
 if(attr.z>.5&&wp.z<14.3){lit*=.77;env*=.46;spec*=.72;}
 float darkness=mix(1.,.51,night);
 if(attr.y>.5)darkness=mix(1.,.76,night);
 if(m==1)darkness*=.85-.55*smoothstep(2230.,2450.,frame);
 vec3 result=c*(lit*darkness+hot)*(1.-metal)+spec*mix(1.,.61,night)+env*darkness;
 if(frame>=815.&&frame<1720.){
   vec4 voices[3]=vec4[3](voice0,voice1,voice2);
   for(int i=0;i<3;i++){
      vec4 vox=voices[i];float dt=vox.z;if(dt<0.)continue;
      vec3 power=vox.w>=73.?vec3(.077,.72,1.7):vec3(1.63,.61,.098);
      float a=(.07+.93*smoothstep(0.,3.,dt))*(1.-smoothstep(9.,54.,dt));
      vec3 delta=wp-vec3(vox.xy+vec2(0.,-5.2),14.0);
      float r=length(delta.xy);
      if(attr.y>.5){
         float w=max(0.,dot(n,-normalize(delta)));
         result+=a*power*(.13+.88*w)*(.02+97./(155.+dot(delta,delta)));
      }else if(attr.z>.5||m==15||m==1){
         float onKey=(1.-smoothstep(6.9,9.7,max(abs(delta.x),abs(delta.y-5.2))));
         float wave=exp(-abs(r-.97*dt)*.242);
         float force=a*(.59*onKey+.22*wave+.17*exp(-r*.06));
         result+=power*force*(.44+.56*sat(.55+.62*n.z));
      }
   }
 }
 if(m==1||attr.z>.5||m==15||m==14||m==11){
   float contact=0.;
   for(int k=0;k<2;k++){
     vec3 p0=k==0?feetA:feetB;
     float z0=p0.z-wp.z;
     vec2 d=(wp.xy-p0.xy)/vec2(4.34,5.);
     if(z0>-.2)contact+=exp(-dot(d,d)*.84-max(0.,z0-3.8)*.25);
   }
   result*=1.-.64*sat(contact);
   if(m==1){
     result*=.38+.62*smoothstep(22.,31.,length(wp.xy-vec2(130.,-23.)));
     result*=.52+.48*smoothstep(-1.,6.,max(abs(wp.x)-98.,abs(wp.y+19.)-30.));
   }
 }
 if(attr.y>.5&&(m==2||m==3||m==4)){
    result=fabric(p,wp,n,v,lit*darkness,hot,m,int(attr.w));
 }
 if(m==22)result=vec3(.036,.245,.43)+studio(r,.02)*(.34+fres*.43)+spec;
 if(m==17)result+=vec3(1.3,.58,.22)*(.92+micro*.136);
 if(m==24)result+=vec3(.63,.25,.045)*exp(-length(wp.xy-vec2(85.5,0))*.44);
 if(m==25)result+=vec3(.75,.54,.42)*sat(dot(n,L)*.5+.5);
 if(glow>0.)result+=c*glow;
 if(m==41)result*=vec3(.99,.9,.78);

 if(m==12)result+=vec3(.18,.004,.001)*pow(1.-nv,1.8);
 if(m==42){
    result=studio(r,.17)*vec3(.69,.76,.86)+spec*.54;
    result+=vec3(.31,.158,.052)*smoothstep(.61,.89,abs(local.x));
 }
 if(stage>=0.&&wp.z<14.2){
    float fog=smoothstep(4.,17.,length(wp-eye));
    result=mix(result,stage==4.||stage==6.?vec3(.41,.162,.093):vec3(.033,.143,.205),fog*.25);
    if(stage==1.||stage==4.||stage==6.||stage==7.){
       float haze=smoothstep(9.,21.,length(wp-eye));
       result=mix(result,stage==4.||stage==6.?vec3(.65,.212,.089):vec3(.023,.117,.247),.66*haze);
    }
    if(stage==9.){
        float wake=smoothstep(1981.,2080.,frame);
        result*=1.-wake*.6;
        if(glow>1.)result+=c*glow*.89*wake;
    }
 }
 if(attr.y>.5&&frame<641.){
    float u=smoothstep(22.55,24.92,wp.y);
    result+=vec3(.117,.741,1.32)*pow(u,6.);
 }
 if(m==1){
    float radial=length(wp.xy-vec2(130.,-23.));
    float band=.5+.5*sin(wp.y*.51+2.*noise3(vec3(.03*wp.x,.22*wp.y,.44)));
    vec2 xy=wp.xy;
    float lamps=exp(-abs(xy.y-23.)*.054)*(.61+.39*cos(.43*xy.x));
    result+=vec3(.17,.059,.011)*lamps*(.63+.37*band);
    result+=vec3(.015,.038,.052)*smoothstep(13.,83.,xy.y)*(.4+.6*pow(.5+.5*cos((.32*xy.y+xy.x)*.083),3.));
    float ringLight=exp(-abs(radial-27.)*.098)*smoothstep(2330.,2640.,frame)*(1.-smoothstep(3430.,3511.,frame));
    result+=vec3(.25,.074,.019)*ringLight*(.65+.35*band);
    result*=.76+.24*smoothstep(21.,25.,radial);
 }
 if(stage<0.&&attr.y<.5&&m!=41){
    float scatter=smoothstep(89.,335.,length(wp-eye));
    result=mix(result,vec3(.046,.085,.155),.12*scatter);
 }
 pixel=vec4(max(result,vec3(0)),alpha);
}
