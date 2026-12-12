// Ink and two-tone flats share the puppet's contours. A point on the glass changes
// its material when it crosses the physical display, never on a whole-frame cut.
vec3 paperNight(vec2 p){
   vec2 q=p-vec2(-76.,78.);
   vec3 cold=mix(vec3(.097,.229,.497),vec3(.009,.019,.132),smoothstep(-32.,35.,q.y));
   float lunar=length(q-vec2(-29.7,19.8));
   float shade=length(q-vec2(-28.,20.95));
   float crescent=(1.-smoothstep(4.55,4.68,lunar))*smoothstep(3.94,4.12,shade);
   cold+=vec3(.104,.056,.048)*exp(-lunar*.121);
   cold=mix(cold,vec3(1.55,1.21,.55),crescent);
   vec2 g=q/8.+vec2(.02,0.);
   vec2 h=floor(g),m=fract(g);
   float t=hash(vec3(h,17.));
   vec2 radii=abs(m-vec2(.18+.65*t,.17+.66*hash(vec3(h,41.))));
   float star=pow(radii.x,.6)+pow(radii.y,.6);
   float size=(.047+.16*t)*(.91+.21*sin(frame*.044+t*81.));
   cold+=mix(vec3(.51,.69,.98),vec3(1.,.76,.32),step(.84,t))*(1.-smoothstep(size,size+.026,star))*smoothstep(.26,.68,t);
   // Two drifting cut-paper banks frame the lower edge.
   for(int i=0;i<2;i++){
      float u=q.x+(.62+float(i))*.018*frame+float(i)*13.;
      float y=q.y+24.7+6.4*float(i);
      float bank=abs(mod(u+9.,18.)-9.);
      float hump=sqrt(max(.0,9.55*9.55-bank*bank))+.83*cos(.2*u);
      float a=smoothstep(.0,.19,hump-y);
      cold=mix(cold,i==0?vec3(.108,.265,.524):vec3(.193,.412,.76),.72*a);
   }
   float wave=0.;
   for(int i=0;i<2;i++){
      float age=frame-vec2(145.,181.)[i];
      float R=length(q+vec2(11.,10.))-.34*age;
      wave+=smoothstep(0.,9.,age)*(1.-smoothstep(17.,60.,age))*exp(-abs(R)*1.6);
   }
   float portal=smoothstep(408.,461.,frame)*(1.-smoothstep(556.,640.,frame));
   float R=length((q-vec2(.0,1.))*vec2(1.23,1.))-27.;
   cold+=vec3(.36,.67,1.)*(.61*wave+portal*(.5*exp(-abs(R)*1.44)+.15*exp(-abs(R)*.24)));
   return cold;
}
vec4 flatHero(int matID,int part,vec3 base,vec3 localP,vec3 P,vec3 H){
    float fall=0.;float group=0.;
    vec3 fill=vec3(.067,.217,.93);
    if(matID==2){
        group=5.;
        vec2 shape=H.xz*vec2(1./20.8,1./16.1);
        float high=length((shape-vec2(-.23,.49))*vec2(.88,1.));
        fall=smoothstep(.898,.91,high);
        fill=mix(vec3(.082,.214,.803),vec3(.044,.108,.614),.78*fall);
        float flash=1.-smoothstep(.943,1.0,length((shape-vec2(-.32,.846))*vec2(6.45,22.)));
        fill=mix(fill,vec3(.47,.686,1.13),flash*.76);
    }else if(matID==5){
        group=6.;fill=vec3(.013,.022,.092);
    }else if(matID==4){
        group=part==2?3.:part==3?2.:4.;
        float k=localP.z-(part==2?-2.95:-2.47)+.225*localP.x;
        fill=mix(vec3(.045,.111,.53),part==2?vec3(.043,.14,.73):vec3(.062,.168,.80),smoothstep(.0,.1,k));
    }else if(base.g>.34){
        group=7.;fill=vec3(.48,1.38,1.92);
    }else{
        group=6.;fill=vec3(.011,.017,.061);
        if(H.z<-23.){group=2.;fill=vec3(.018,.052,.23);}
    }
    fill*=.956+.044*cos(P.z*14.4);
    float edge=1.-smoothstep(.0,.057,abs(P.y-25.03));
    return vec4(fill+edge*vec3(.008,.017,.028),group);
}

