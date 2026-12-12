// A second city seen in the dark glass. All motion is in glass coordinates.
vec3 bulbs(vec2 q,float layer){
    vec2 id=floor(q); vec2 p=fract(q)-.5;
    float k=hash(vec3(id,layer)), b=hash(vec3(id+231.,layer));
    p+=vec2(k-.5,b-.5)*.47;
    float d=length(p*vec2(1.1,.96)),s=.038+.156*b;
    float disc=(1.-smoothstep(s*.63,s*1.22,d))*.48+exp(-d*d*38.)*.62;
    vec3 col=mix(vec3(.055,.46,.95),vec3(1.,.385,.088),smoothstep(.46,.56,b));
    return col*disc*smoothstep(.36,.97,k)*(.77+.23*sin(k*232.+frame*.032));
}
vec3 nightglass(vec3 refl,vec2 p){
    float late=smoothstep(2070.,2360.,frame);
    float gala=smoothstep(3061.,3158.,frame);
    vec2 sky=p+refl.xz*vec2(14.,8.);
    vec2 q=sky*vec2(.07,.095);
    float glow=exp(-abs(p.y-65.)*.045);
    vec3 c=mix(vec3(.0024,.006,.022),vec3(.015,.076,.175),glow);
    c+=vec3(.051,.009,.033)*(.45+.55*sin(sky.x*.047+sky.y*.024));
    c+=vec3(.084,.24,.39)*pow(.5+.5*cos(sky.x*.036+sky.y*.029+.3),6.)*glow*.42;
    c+=(bulbs(q,71.)*.44+bulbs(q*.43,19.)*.29+bulbs(q*1.64,1.)*.18)*(.066+.79*glow);
    // Fine vertical paths and slow droplets in the reflected window.
    vec2 pane=p*vec2(.36,.066);
    float col=hash(vec3(floor(pane.x),1.,7.));
    pane.y+=.007*frame*(.25+1.68*col)+col*184.;
    float id=hash(vec3(floor(pane),5.));
    vec2 drop=fract(pane)-vec2(.23+.54*id,.18);
    drop.x+=.024*sin(drop.y*25.+id*91.);
    float dropD=length(drop*vec2(1.,3.8));
    float shaft=(1.-smoothstep(.004,.018,abs(drop.x)))*smoothstep(0.,.09,drop.y)*(1.-smoothstep(.14,.7,drop.y));
    c+=vec3(.21,.46,.79)*smoothstep(.59,.98,id)*(.08*shaft+.15*exp(-dropD*21.))*(1.-late);
    // Rolled edge glint on the active portal.
    if(frame<690.){
        vec2 v=p-vec2(-76,76);float d=length(v*vec2(1.21,1.));
        float wave=0.;
        for(int i=0;i<3;i++){
            float a=frame-vec3(72.,145.,181.)[i];
            float r=length(p-vec2(-88,56))-.56*a;
            wave+=smoothstep(0.,7.,a)*(1.-smoothstep(20.,110.,a))*exp(-abs(r)*1.18);
        }
        float spread=smoothstep(415.,557.,frame)*(1.-smoothstep(584.,694.,frame));
        float pulse=exp(-abs(d-27.-1.6*sin(frame*.083+d*.13+v.x*.26))*.48);
        c+=vec3(.025,.45,1.)*(wave*.73+spread*(.18*pulse+.22*exp(-abs(d-27.)*.13)));
        c+=vec3(.004,.065,.19)*exp(-d*.024);
    }
    // Curved curtains of light flare across the monitor when the last flame catches.
    vec2 a=(p-vec2(110,75))/110.;
    float z=abs(a.x);
    float strand=abs(a.y+.3-.47*z-.076*sin(a.x*7.+frame*.011));
    c*=1.-.51*late;
    c+=gala*(vec3(.024,.22,.46)*exp(-6.*strand)+vec3(.05,.38,.65)*exp(-38.*strand)*(.45+.44*sin(a.x*29.+frame*.037)));
    c+=gala*vec3(.49,.19,.058)*exp(-3.48*abs(z-1.1)-6.*abs(a.y));
    float protect=1.-gala*.69*(1.-smoothstep(.56,.83,z))*(1.-smoothstep(.11,.22,abs(a.y-.1)));
    return c*protect;
}
