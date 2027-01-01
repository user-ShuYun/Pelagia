// Seam and growth rings are attached to individual scutes.
vec2 plates(vec2 p){
	vec2 k=floor(p);
	vec2 v=fract(p);
	float a=3.,b=3.,tag=.5;
	for(int i=-1;i<=1;i++){
		for(int j=-1;j<=1;j++){
			vec2 cell=vec2(float(i),float(j));
			vec2 rand=reefhash(k+cell);
			vec2 centre=cell+.5+(rand-.5)*.61;
			float d=length(v-centre);
			if(d<a){b=a;a=d;tag=rand.x;}
			else if(d<b){b=d;}
		}
	}
	return vec2(b-a,tag);
}
vec3 turtle_armor(int id,float group,vec3 p,vec2 st,float h,vec4 noise0,float variation) {
	vec3 bone=vec3(.823,.685,.43);
	vec3 amber=vec3(.467,.255,.067);
	vec3 umber=vec3(.066,.037,.011);
	if(id==30){amber=vec3(.328,.292,.079);umber=vec3(.053,.052,.014);}
	if(id==31)amber=vec3(.644,.294,.036);
	if(id==32){amber=vec3(.492,.164,.046);umber=vec3(.107,.027,.009);}
	if(id==33){
		float leather_spots=flecks(vec2(p.x+p.y*.56,p.z)*91.,.46,.108,variation);
		vec3 col=mix(vec3(.014,.026,.033),vec3(.281,.336,.327),leather_spots*.77+.087*noise0.r);
		if(group==14.)col+=.041;
		if(group==13.){
			float rib=3.56*st.y/sqrt(max(.004,1.-st.x*st.x));
			col+=vec3(.106,.136,.138)*pow(max(.0,cos(TAU*rib)),4.);
		}
		return col;
	}
	if(group==13.){
		float u=st.x;
		float v=st.y;
		float r=length(st);
		float a=atan(v,u);
		float spine=(u+.862)/.349;
		float wide=.251+.078*cos(spine*TAU)*smoothstep(.12,.65,abs(v)+.24);
		float mid=1.-smoothstep(wide-.018,wide+.011,abs(v));
		float slope=spine+.18*cos(v*PI/.54);
		float central=abs(fract(slope)-.5);
		float sides=abs(fract((u+.97+abs(v)*.36)*2.26)-.5);
		float ix=mix(sides,central,mid);
		float edge=1.-smoothstep(.469,.49,ix);
		edge*=smoothstep(.0,.019,abs(abs(v)-wide));
		float inner=1.-smoothstep(.854,.88,r);
		float border=1.-smoothstep(.77,.923,abs(cos(13.*a)));
		edge=mix(border,edge,inner);
		edge*=smoothstep(.004,.027,abs(r-.866));
		vec2 sector=vec2(fract(slope)-.5,v)*mid+(1.-mid)*vec2(fract((u+.97+abs(v)*.36)*2.26)-.5,abs(v)-.49);
		float sunburst=atan(sector.y,sector.x)+variation;
		float fibres=.14*sin(61.*sunburst+noise0.b*4.)+.181*sin(29.*sunburst+.9*noise0.r);
		float bands=sin(length(sector)*58.+noise0.b*2.)*.08;
		float wear=.229*noise0.r+.43*noise0.b+.3*noise0.a;
		vec3 pigment=mix(umber,amber,clamp(wear+fibres+bands,.0,1.));
		pigment*=.79+.34*edge;
		pigment=mix(pigment,bone,.4*smoothstep(.96,1.,r));
		return mix(umber*.54,pigment,.19+.81*edge);
	}
	if(group==15.)return mix(umber*.54,amber,h);
	if(group==14.){
		float cuts=abs(fract((p.x+1.)*9.+p.z*p.z*1.72)-.5);
		return bone*(.83+.155*noise0.g)*(.774+.211*(1.-smoothstep(.462,.499,cuts)))*(.79+.21*smoothstep(.0,.005,abs(p.z)));
	}
	vec2 pattern=group==4. || group==3.?vec2(p.x,p.z+p.y*.42)*34.:vec2(p.x*39.,p.y*42.+abs(p.z)*19.);
	vec2 cell=plates(pattern+vec2(.16,.16)*noise0.rb);
	vec3 scale=mix(umber,amber,.41*cell.y+.19*noise0.g);
	float boundary=1.-smoothstep(.054,.147,cell.x);
	vec3 col=mix(scale,bone*.79,boundary);
	if(group==0.)col=mix(bone*.83,col,smoothstep(.15,.374,h));
	return col;
}
