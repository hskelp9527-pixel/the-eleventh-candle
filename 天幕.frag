in vec2 uv;
out vec4 pixel;
uniform float stage, frame;
uniform mat4 inverseView;
float h(vec2 q){vec3 a=fract(vec3(q.xyy)*vec3(.1031,.103,.0973));a+=dot(a,a.zyx+33.33);return fract((a.x+a.y)*a.z);}
float st(vec2 s){
    vec2 p=floor(s),v=fract(s)-.5;
    float u=h(p);v+=vec2(u-.5,h(p+vec2(16,77))-.5)*.52;
    return smoothstep(.62,.99,u)*exp(-length(v)*(35.-u*13.))*(.64+.28*sin(frame*.06+u*686.));
}
void main(){
    vec4 a=inverseView*vec4(uv*2.-1.,.1,1.), b=inverseView*vec4(uv*2.-1.,.96,1.);
    vec3 r=normalize(b.xyz/b.w-a.xyz/a.w);
    vec2 q=vec2(atan(r.x,r.y),asin(clamp(r.z,-1.,1.)));
    if(stage<-.5){
        vec3 w=a.xyz/a.w;vec2 z=(w+r*((34.-w.y)/r.y)).xz;
        float f=frame-815.;
        vec3 base=mix(vec3(.003,.012,.028),vec3(.033,.059,.146),smoothstep(4.,64.,z.y));
        float q=z.x+.087*f;float mid=31.+5.8*sin(q*.041)+2.2*cos(q*.074);
        float line=0.;
        for(int i=0;i<5;i++){
           float dist=abs(z.y-mid-(float(i)-2.)*(1.89+.57*sin(.044*q)));
           line+=.087*exp(-dist*.71)+.237*exp(-dist*8.7);
        }
        float reveal=smoothstep(-.1,36.,f)*(1.-smoothstep(1631.,1720.,frame));
        float note=smoothstep(-24.,15.,f*1.7-abs(z.x+66.5));
        float rate=sin(z.x*.089+f*.042);
        vec3 hue=mix(vec3(.081,.49,.89),vec3(.96,.336,.058),smoothstep(-.78,.84,rate));
        vec3 light=hue*line*(.3+.51*pow(abs(rate),3.));
        light+=vec3(.4,.68,.92)*st(z*.226)*.33;
        pixel=vec4(base+light*reveal*note,1.);return;
    }
    int world=int(stage+.5);
    vec3 tint[10]=vec3[10](vec3(.045,.19,.20),vec3(.018,.14,.33),vec3(.17,.036,.12),vec3(.185,.29,.43),vec3(.79,.23,.104),vec3(.011,.31,.43),vec3(.46,.13,.088),vec3(.06,.11,.29),vec3(.076,.03,.14),vec3(.065,.18,.32));
    vec3 col=mix(tint[world],vec3(.003,.006,.031),smoothstep(-.22,.68,q.y));
    col+=vec3(.29,.6,.96)*(st(q*32.)+.58*st(q*71.+.4));
    if(world==7||world==8){
        float curl=sin(q.x*7.+frame*.025)*.15+sin(q.x*17.+frame*.015)*.05;
        vec3 band=mix(vec3(.004,.42,.25),vec3(.29,.055,.61),.5+.5*cos(q.x*4.75+.32));
        col+=band*exp(-5.3*abs(q.y-.33+curl))*(.64+.36*cos(q.x*109.+frame*.044));
    }
    pixel=vec4(col,1.);
}
