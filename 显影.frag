in vec2 uv;out vec4 pixel;
uniform sampler2D rgba;
uniform vec2 size;uniform float frame,exposure;
float noise(vec2 q){
 vec3 p=fract(vec3(q.xyx)*vec3(.1031,.103,.0973));p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);
}
vec3 shoulder(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
float lum(vec3 c){return dot(c,vec3(.27,.64,.09));}
void main(){
 vec2 xy=uv*2.-1.;
 vec3 hdr=textureLod(rgba,uv,0.).rgb;
 vec2 e=1./size;
 vec3 n=textureLod(rgba,uv+vec2(0,e.y),0.).rgb;
 vec3 s=textureLod(rgba,uv-vec2(0,e.y),0.).rgb;
 vec3 w=textureLod(rgba,uv-vec2(e.x,0),0.).rgb;
 vec3 r=textureLod(rgba,uv+vec2(e.x,0),0.).rgb;
 vec2 g=vec2(lum(r-w),lum(n-s));
 if(length(g)>.021){
   vec2 d=normalize(vec2(-g.y,g.x))*e*.59;
   hdr=mix(hdr,.5*(textureLod(rgba,uv+d,0.).rgb+textureLod(rgba,uv-d,0.).rgb),.64);
 }
 vec3 bloom=vec3(0.);
 float radius=log2(size.x/2560.);
 for(int i=0;i<6;i++){
  float l=float(i)+2.+radius;
  vec3 sampleC=textureLod(rgba,uv,l).rgb;
  bloom+=max(sampleC-.37,vec3(0.))*(.082-.006*float(i));
 }
 vec3 red=textureLod(rgba,uv,5.+radius).rgb;
 vec3 broad=textureLod(rgba,uv,7.12+radius).rgb;
 vec3 col=hdr+bloom*vec3(1.05,.91,.89)+broad*.044;
 col+=vec3(.092,.018,.005)*max(0.,red.r-red.b-.26);
 col+=vec3(.003,.032,.065)*max(0.,broad.b-broad.r-.19);
 float vig=1.-.228*dot(xy,xy);
 col*=vig*exposure;
 float lum0=lum(col);
 col*=mix(vec3(.87,1.028,1.057),vec3(1.083,.991,.934),smoothstep(.073,.55,lum0));
 col=shoulder(col*vec3(1.014,1.,.997));
 col=mix(col,vec3(lum(col)),.124);
 col+=vec3(-.009,.004,.009)*exp(-lum(col)*5.);
 col=mix(vec3(lum(col)),col,1.037);
 col=pow(max(col,vec3(0.)),vec3(.454545));
 col+=vec3(.021,.013,.017)*exp(-4.2*lum(col));
 col+=(noise(gl_FragCoord.xy+mod(frame,37.))-.5)*.013;
 pixel=vec4(col,1.);
}
