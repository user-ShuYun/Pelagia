shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform int skin=60;
uniform bool showcase=false;
uniform float model_length=1.;
varying vec3 wp;
varying vec3 organic;
varying vec3 incident;
varying vec3 label;
varying float seed;
varying float time0;
vec2 octhash(vec2 p){
	vec3 m=fract(p.xyx*vec3(.1533,.1633,.0973));
	m+=dot(m,m.zxy+33.33);
	return fract((m.zy+m.xz)*m.yx);
}
float circles(vec2 st,float cell,float r0,float dr){
	vec2 x=st*cell;
	vec2 s=octhash(floor(x))-.5;
	float d=length(fract(x)-.5+.35*s)-r0;
	float aa=min(.15,.33*length(fwidth(x)));
	return 1.-smoothstep(dr-aa,dr+aa+.016,abs(d));
}
void vertex(){
	int k=skin-60;
	vec3 p=VERTEX;
	vec3 n=NORMAL;
	organic=VERTEX;
	seed=INSTANCE_CUSTOM.x;
	float t=showcase?TIME:tidal_time;
	time0=t+seed*16.;
	float g=floor(COLOR.r*16.+.5);
	float u=COLOR.g;
	float j=COLOR.b*12.;
	float clock0=t*(1.17+seed*.32)+seed*19.;
	label=vec3(g,u,j);
	if(g==1.||g==2.||g==8.){
		// Common arc coordinate for the arm, adjoining web and suckers.
		float f=clock0*1.64+u*5.63+TAU*j/8.;
		float a=sin(f);
		float b=sin(2.32*clock0+u*8.49+TAU*j/8.);
		if(k<8||k==15){
			float angle=j*TAU/8.+.21;
			float wave=(.111*a+.053*b)*u*u;
			p.xz+=vec2(cos(angle),sin(angle))*wave;
			p.y+=.078*sin(f+.72)*u*u+.019*b*u;
		}else if(k==14){
			p.x+=u*u*.036*sin(f*.72);
			p.z+=u*u*.028*cos(f*.84);
		}else{
			float scale=k>=16?.026:(k==8?.044:.021);
			p.y+=scale*(a+.47*b)*u;
			p.z+=scale*(cos(f+.97)+.37*b)*u;
			if(k==8){
				p.z+=.086*smoothstep(.19,.74,-organic.x)*sin(clock0-organic.x*7.17);
				p.y+=.073*smoothstep(.19,.74,-organic.x)*cos(.74*clock0+organic.x*4.);
			}
		}
	}else if(g==3.){
		float phase=clock0*3.6+COLOR.a*(k>=16?17.:8.);
		float wiggle=sin(phase)*u*u;
		if(k==14)p.x+=.042*wiggle;
		else if(k==7||k==15)p.y+=.098*sin(clock0*3.6)*u;
		else p.y+=.023*wiggle;
		n.z+=sign(p.z)*.26*sin(phase)*u;
	}
	float pulse=.032*sin(1.84*clock0+organic.x*4.);
	if(k<8||k==15){
		p.xz*=1.+pulse*smoothstep(.103,.21,p.y);
	}else{
		float axis=k>=16?-p.x:p.x;
		p.yz*=1.+pulse*smoothstep(.12,.27,axis);
	}
	VERTEX=p;
	NORMAL=normalize(n);
	wp=(MODEL_MATRIX*vec4(p,1.)).xyz;
}
void fragment(){
	vec3 p=organic;
	int k=skin-60;
	float id=label.x;
	float arm=label.y;
	float t=time0;
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 localn=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	vec2 st=p.xz+vec2(-.417,.79)*p.y;
	vec4 clouds=texture(ocean_noise,st*3.06);
	vec4 stripes=texture(ocean_noise,st*11.234+vec2(.15,.77));
	vec4 grain=texture(ocean_noise,st*27.24+vec2(.29,.08));
	float smoothSkin=.56*clouds.g+.26*stripes.b+.18*grain.g;
	float field=smoothSkin+.069*sin(t*1.58+p.x*24.);
	float detail=.63+.26*grain.b+.36*stripes.g;
	float line=sin((arm*8.+label.z*.2)*TAU);
	float back=smoothstep(-.079,.103,p.y);
	vec3 col=vec3(.61,.096,.038);
	vec3 radiance=vec3(.0);
	float spec=.477;
	if(k<8||k==15){
		vec3 main_color=vec3(.519,.115,.047);
		vec3 pale=vec3(.863,.511,.273);
		if(k==1){main_color=vec3(.142,.109,.079);pale=vec3(.73,.432,.246);}
		if(k==2){main_color=vec3(.164,.071,.038);pale=vec3(.673,.469,.302);}
		if(k==3){main_color=vec3(.486,.248,.066);pale=vec3(.911,.571,.193);}
		if(k==4){main_color=vec3(.052,.036,.016);pale=vec3(.357,.188,.089);}
		float pattern=smoothstep(.38,.72,field);
		col=mix(main_color,pale,pattern);
		col*=.54+.57*clouds.r+.79*stripes.r;
		col=mix(col,vec3(.92,.81,.61),smoothstep(.58,.733,grain.r*.46+stripes.b*.54)*.73);
		if(k==3){
			float mask=circles(st+stripes.rg*.004,19.,.227,.111);
			float band=circles(st+stripes.rg*.004,19.,.216,.056);
			col=mix(col,vec3(.012,.019,.043),mask);
			col=mix(col,vec3(.036,.212,.992),band);
			radiance=vec3(.026,.192,.822)*band*(.42+.23*sin(t*2.));
		}
		if(k==4)col+=vec3(.09,.069,.053)*circles(st+clouds.rg*.026,38.,.39,.053);
		if(k==5||k==6){
			float stripe=id==1.?smoothstep(.14,.43,line+.28*(clouds.g-.5)):smoothstep(.493,.583,smoothSkin);
			col=mix(k==5?vec3(.553,.127,.032):vec3(.043,.026,.031),vec3(.88,.777,.612),stripe);
		}
		if(k==7){
			col=vec3(.591,.237,.192)*(.69+.47*clouds.r);
			radiance=vec3(.058,.022,.016);
		}
		if(k==15){
			col=vec3(.238,.011,.019)*(.609+.74*clouds.r);
			radiance+=vec3(.066,.008,.005);
			if(id==1.)radiance+=vec3(.03,.31,.57)*smoothstep(.86,.994,arm);
		}
	}else if(k<16){
		vec3 base=vec3(.762,.543,.39);
		vec3 pigment=vec3(.627,.13,.082);
		if(k==8){base=vec3(.682,.401,.272);pigment=vec3(.336,.042,.016);}
		if(k==9){base=vec3(.837,.582,.467);pigment=vec3(.625,.066,.027);field+=.18*sin(5.413*t);}
		if(k==10){base=vec3(.797,.668,.449);pigment=vec3(.254,.191,.075);}
		if(k==11){base=vec3(.128,.126,.206);pigment=vec3(.03,.066,.103);}
		if(k==12){base=vec3(.813,.721,.627);pigment=vec3(.533,.178,.162);}
		if(k==13){base=vec3(.672,.694,.635);pigment=vec3(.118,.397,.364);}
		if(k==14){base=vec3(.781,.722,.691);pigment=vec3(.53,.45,.43);}
		col=mix(base,pigment,smoothstep(.217,.749,field)*(.59+.55*back));
		col*=.82+.32*grain.r;
		if(k==10||k==13)col+=vec3(.39,.46,.58)*circles(st,34.,.13,.139);
		if(k==11){
			float glint=id==1.?smoothstep(.79,.993,arm):circles(st,19.,.073,.083);
			radiance+=vec3(.032,.64,1.36)*(.093+glint*2.81);
		}
		if(k==14)radiance=vec3(.051,.106,.16)*(id==1.?.76:.481);
		if(k==8)radiance=col*vec3(.107,.146,.148);
		if(k==10||k==13)radiance+=vec3(.039,.141,.174)*smoothstep(.497,.797,clouds.b);
		spec=.36;
	}else{
		float stripe=.5+.5*sin(p.x*92.+2.4*sin(p.z*27.)+stripes.g*3.1+t*.83);
		float zebra=smoothstep(.36,.53,stripe*.386+field*.614);
		vec3 dark=vec3(.141,.083,.066);
		vec3 pattern=vec3(.656,.491,.312);
		if(k==17){dark=vec3(.32,.082,.039);pattern=vec3(.856,.591,.367);}
		if(k==18){dark=vec3(.09,.035,.037);pattern=vec3(.954,.854,.556);}
		if(k==19){dark=vec3(.13,.09,.047);pattern=vec3(.759,.668,.43);}
		col=mix(dark,pattern,zebra);
		if(k==18){
			if(id==1.||id==2.)col=mix(col,vec3(1.,.036,.146),smoothstep(.32,.82,arm));
			else col=mix(col,vec3(1.,.671,.013),circles(st,11.,.24,.118));
		}
		if(k==17)col+=vec3(.061,.261,.338)*circles(st+clouds.rg*.014,25.,.266,.071);
	}
	if(id==3.){col=mix(col,vec3(.316,.471,.423),.27);col*=1.-.36*arm;spec=.38;}
	if(id==8.)col*=.64+.49*abs(COLOR.a-.5);
	if(id==2.){col=vec3(.834,.61,.46)*(.19+.818*COLOR.a);spec=.58;radiance*=.14;}
	if(id==5.){col=vec3(.694,.479,.188)*(.351+stripes.g)+vec3(.01,.133,.15);spec=.221;}
	if(id==6.){col=vec3(.003,.006,.01);spec=.136;}
	if(id==7.){col=vec3(.726,.936,.973);radiance+=vec3(.61,.78,.832);spec=.133;}
	float d=length(VERTEX);
	if(id<=1.&&d<4.6)n=bump(n,VERTEX,st*28.,(grain.rg-.5)*.35*(1.-smoothstep(1.49,4.6,d)));
	float fres=pow(1.-max(.0,dot(n,VIEW)),3.4);
	float glint=pow(max(0.,dot(reflect(-VIEW,n),normalize(vec3(-.22,.66,.71)))),34.);
	if(id==6.||id==5.)radiance+=vec3(.87,1.,1.)*glint;
	vec3 fill=vec3(.035,.123,.141)*fres;
	ALBEDO=col*detail;
	EMISSION=showcase?radiance*.62+ALBEDO*.118+fill*.86:radiance+(fill+ALBEDO*.171)*sea_day*exp(.048*wp.y);
	ROUGHNESS=spec;
	NORMAL=n;
	incident=showcase?vec3(1.):sqrt(spectral_filter(-wp.y))*(.22+.87*focus_light(wp,d));
}
#include "lighting.gdshaderinc"
