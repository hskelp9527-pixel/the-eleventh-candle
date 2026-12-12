// The small nap catches grazing light. Each thread is anchored to the pattern piece.
uniform mat4 inHood, inJacket;
uniform vec3 handA,handB;
vec3 fabric(vec3 p,vec3 pos,vec3 norm0,vec3 viewRay,vec3 incoming,vec3 accent,int surface,int part){
    vec3 H=(inHood*vec4(pos,1.)).xyz;
    vec3 B=(inJacket*vec4(pos,1.)).xyz;
    vec3 N=norm0;
    bool cap=surface!=4;
    if(surface==3){
        // Filter the normal of each tiny blade with the normal of its support.
        vec3 axis=normalize(H*vec3(.68,1.3,1.));
        vec3 g=normalize(transpose(mat3(inHood))*axis);
        N=normalize(mix(g,N,.16));
    }
    float face=sat(dot(viewRay,N));
    float thread=noise3(p*vec3(9.,12.,5.8)+.17*noise3(4.*p));
    float yarn=noise3(p*vec3(23.,21.,13.));
    float fibers=hash(floor(p*vec3(35.,32.,20.)));
    float velvet=.75+.25*thread+.16*yarn+.14*(fibers-.5);
    float tint=clamp(.36+(.48*noise3(p*1.21)-.24)*.33+.48*(cap?smoothstep(-15.,17.,H.z):smoothstep(-5.,7.,B.z)),0.,1.);
    vec3 dye=mix(vec3(.015,.048,.425),vec3(.099,.268,.96),tint);
    if(!cap)dye*=vec3(.85,.88,.97);
    float lift=sat(dot(N,normalize(vec3(-.63,-.54,.67)))*.62+.38);
    float warm=sat(dot(N,normalize(vec3(.78,.3,.54)))*.68+.32);
    float d0=sat(dot(N,rim)*.76+.24);
    float edge=pow(1.-face,2.5);
    float occlusion=1.;float seam=0.;float along=0.;
    if(cap){
        // Shadow from the padded lip and its rolled welt.
        vec2 q=abs(H.xz-vec2(1.1,-4.32))-vec2(8.06,3.815);
        float sdf=length(max(vec2(0.),q))+min(max(q.x,q.y),0.)-5.20;
        occlusion*=1.-.54*exp(-max(0.,sdf)*1.84)*smoothstep(8.5,11.5,-H.y);
        occlusion*=.61+.39*smoothstep(4.87,10.21,length(B*vec3(.77,1.,1.)));
        seam=H.y+1.75+.044*H.z;
        along=atan(H.z,H.x)*18.;
    }else{
        // Soft contact shadows from the hood, the opposite limb and the boots.
        vec3 q=abs(H)-vec3(10.25,4.3,7.4);
        float d=length(max(q,vec3(0.)))+min(max(q.x,max(q.y,q.z)),0.)-8.7;
        occlusion*=.43+.57*smoothstep(-.69,5.8,d);
        if(part==2){
            float dist=length(B*vec3(.68,.90,1.1));
            occlusion*=.50+.50*smoothstep(5.5,9.3,dist);
            seam=p.z+1.73;along=atan(p.y,p.x)*3.18;
        }else if(part==3){
            occlusion*=1.-.47*smoothstep(.13,3.54,p.z);
            float between=min(length(pos-feetA),length(pos-feetB));
            float away=max(length(pos-feetA),length(pos-feetB));
            occlusion*=.61+.39*smoothstep(3.7,7.25,away);
            seam=p.z+2.51;along=atan(p.y,p.x)*3.73;
        }else{
            float dist=min(length(pos-handA),length(pos-handB));
            float nearBoot=min(length(pos-feetA),length(pos-feetB));
            occlusion*=.47+.53*smoothstep(2.8,6.8,dist);
            occlusion*=.73+.27*smoothstep(3.4,6.1,nearBoot);
            seam=p.y+.25;along=p.z;
        }
    }
    float fw=max(.026,fwidth(seam));
    float dline=1.-smoothstep(.01,.104+fw*.55,abs(seam));
    float seam0=1.-smoothstep(0.,.25+fw*.49,abs(seam));
    float across=.5+.5*sin(along*8.34);
    float stitch=(1.-smoothstep(.013,.096+.36*fw,abs(seam-.18)))*smoothstep(.20,.40,across);
    float tailoring=mix(1.,.32,(1.-smoothstep(.26,.90,fw)))*(part==2?.67:1.);
    float seamShade=(1.-.23*dline*tailoring-.24*seam0*tailoring+.36*stitch*tailoring);
    float fill=.77+lift*.38;
    vec3 c=dye*(.47*incoming+vec3(.33,.45,.71)*(.28+.83*lift)+vec3(.60,.24,.13)*warm*warm);
    c+=dye*accent+accent*vec3(.10,.092,.076);
    c*=occlusion*velvet*seamShade;
    float k=pow(sat(.16+.84*warm),3.);
    vec3 specRim=vec3(.59,.88,1.31)*pow(d0,2.5)*(.074+1.1*edge);
    specRim+=vec3(1.46,.673,.323)*k*(.098+.72*edge);
    specRim+=vec3(.118,.267,.89)*edge*.49;
    c+=specRim*(.86+.42*(thread-.5)+.42*(yarn-.5)+.17*(fibers-.5))*occlusion;
    // Short hairs are dark blue in shadow and pale cornflower on the light side.
    if(surface==3)c*=mix(vec3(.94,1.04,1.1),vec3(1.17,1.19,1.25),edge);
    return c;
}

