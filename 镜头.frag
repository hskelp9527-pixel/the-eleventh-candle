in vec2 uv;
out vec4 color;
uniform sampler2D src,depth,motion;
uniform vec2 size;
uniform float focus,lens,sharp;
uniform float frame,nearZ;
float zval(vec2 p){return nearZ/(1.-textureLod(depth,p,0.).r*(1.-nearZ/1200.));}
float rnd(vec2 st){vec3 p=fract(vec3(st.xyx)*.1031);p+=dot(p,p.yzx+33.33);return fract((p.x+p.y)*p.z);}
float circle(float z){
 float coc=abs(1.-focus/z);
 return smoothstep(.021,.44,coc)*min(1.,coc*1.51)*size.x*.0056*sharp;
}
void main(){
  vec2 px=1./size;float z=zval(uv);
  float b=circle(z);
  vec3 base=textureLod(src,uv,0.).rgb;
  // Contact obscurance. Reject unrelated silhouettes across a deep discontinuity.
  float ao=0.;vec2 dir=vec2(.938,.347);
  float range=clamp(size.x*.009,4.,30.);
  for(int j=0;j<9;j++){
    vec2 d=px*dir*(1.4+range*float(j+1)/9.);
    float q=zval(uv+d),p=zval(uv-d);
    float rad=max(.015,length(d)*z*36./lens);
    vec2 del=(vec2(z)-vec2(p,q))/rad;
    vec2 vis=del*inversesqrt(1.+del*del);
    float v=max(0.,vis.x+vis.y-.08);
    ao+=v*(1.-smoothstep(1.7,5.,max(abs(del.x),abs(del.y))));
    dir=mat2(-.737,.676,-.676,-.737)*dir;
  }
  vec3 col=base;float sum=1.;
  if(b>.32){
    float a=6.283*rnd(gl_FragCoord.xy);
    vec2 turn=vec2(cos(a),sin(a));
    for(int i=0;i<28;i++){
      float k=sqrt((float(i)+.5)/28.);
      vec2 q=uv+(px*b*k)*turn*vec2(.957,1.13);
      float z2=zval(q);
      vec3 samp=textureLod(src,q,max(0.,log2(b*.26))).rgb;
      float w=1.-.88*smoothstep(.07,.36,1.-z2/z)*(1.-smoothstep(.2,.85,circle(z2)/b));
      w*=1.+min(1.65,.33*max(samp.r,max(samp.g,samp.b)));
      col+=samp*w;sum+=w;turn=mat2(-.7374,.6755,-.6755,-.7374)*turn;
    }
    col/=sum;
  }
  vec2 flow=textureLod(motion,uv,0.).xy;
  float speed=length(size*flow);
  if(speed>1.8&&b<9.){
    vec2 axis=flow*min(.44,32./speed);
    vec3 streak=base;float wsum=1.;
    for(int i=0;i<10;i++){
      vec2 sampleAt=uv+axis*((float(i)+.5)*.1-.5);
      float dz=abs(z-zval(sampleAt))/z;
      float weight=(1.-smoothstep(.028,.09,dz));
      vec2 delta=textureLod(motion,sampleAt,0.).xy-flow;
      weight*=1.-smoothstep(2.5,5.2+speed*.36,length(size*delta));
      streak+=textureLod(src,sampleAt,0.).rgb*weight;wsum+=weight;
    }
    col=mix(col,streak/wsum,smoothstep(1.8,5.3,speed)*(1.-smoothstep(1.8,9.,b))*.92);
  }
  col*=max(.46,1.-ao*.116);
  if(frame<641.){
    // IDs live in the half-float coverage channel only on the glass.
    float id=textureLod(src,uv,0.).a;
    if(id>1.6&&id<6.35){
      float edge=0.;vec2 pen=vec2(1.,.0);
      float r=clamp(lens*size.x*.013/z,1.0,size.x*.00375);
      for(int i=0;i<12;i++){
          float test=textureLod(src,uv+pen*px*r,0.).a;
          if(test<6.5)edge=max(edge,abs(test-id));
          pen=mat2(.8660254,.5,-.5,.8660254)*pen;
      }
      col=mix(col,vec3(.003,.007,.035),.965*smoothstep(.32,.84,edge));
    }
  }
  color=vec4(col,1.);
}
