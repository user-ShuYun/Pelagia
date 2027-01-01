shader_type spatial;
render_mode cull_disabled, fog_disabled;

#include "ocean.gdshaderinc"
uniform sampler2D biology : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec3 incident;
varying vec3 wp;

varying vec3 pigment;
varying float strain;

void vertex(){
	float k=floor(INSTANCE_CUSTOM.w+.001);
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;

	strain=INSTANCE_CUSTOM.w;
	pigment=INSTANCE_CUSTOM.rgb;
	float t=tidal_time*.82;
	float height=COLOR.b;
	float individual=fract(strain)*6.28;
	float phase=dot(p.xz,vec2(1.12,.34))+t*.86+individual;
	float current=.57*sin(phase)+.32*sin(p.x*1.7-p.z*.23+t*1.47)+.16*sin(t*2.61+p.z*3.);
	float bend=0.;
	if(k==1.){
		bend=(.028*current+.005*sin(p.x*7.+t*3.))*pow(height,1.42);
	} else if(k==5.) {
		bend=(.038*current+.009*sin(t*2.7+COLOR.a*8.))*height*height;
	} else if(k==6.) {
		bend=(.112*current+.037*sin(t*1.34+COLOR.a*6.))*height*height;
	} else if(k==9.) {
		float flow0=sin(p.y*.58+t*.73+individual)+.31*cos(p.y*1.22+t*1.09+individual*2.);
		float ripple=sin(p.y*2.1+t*1.34+COLOR.a*6.3+UV.y*3.);
		bend=(.58*flow0+.115*current+.051*ripple*(1.-COLOR.g))*height;
		p.z+=.36*cos(individual+p.y*.54+t*.91)*height;
		p.y+=.051*ripple*(1.-COLOR.g)*UV.y;
	}
	p+=vec3(.87,-bend*.61,.49)*bend;
	wp=p;
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(p,1.);
}
void fragment(){
	float k=floor(strain+.001);
	float seed=fract(strain);
	float ao=COLOR.r;
	float rise=COLOR.b;
	float variation=COLOR.g;
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 wn=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	vec2 plane=wp.xz+wp.y*vec2(.36,.66);
	vec4 spots=texture(ocean_noise,plane*.78+.03*wp.y);
	vec3 local=pigment;
	float tip=smoothstep(.62,1.,rise+.19*(variation-.5)+.14*(spots.g-.5));
	vec3 tip_color=vec3(1.0,.89,.69);
	float emit=.0;
	float texture_value=1.;
	NORMAL=n;
	ROUGHNESS=.78;
	if(k==6. || k==9.){
		float edge=abs(UV.x-.5)*2.;
		float vein=exp(-edge*edge*38.)+.25*sin(UV.x*54.);
		vec3 blade=mix(vec3(.27,.36,.16),vec3(1.20,1.14,.68),rise);
		local*=blade*(.92+.42*vein+.21*spots.b);
		local*=mix(.79,1.23,COLOR.a);
		local+=vec3(.10,.15,.025)*rise*.45;
		if(k==9.) {
			float stipe=smoothstep(.45,.84,COLOR.g);
			float threads=.89+.092*sin(UV.x*44.+spots.g*3.)+.071*sin(UV.x*136.+spots.g*3.);
			float midrib=1.+.41*exp(-edge*edge*146.);
			float rib=mix(threads*midrib,1.05,stipe);
			local=pigment*vec3(1.21,1.21,.9)*(.47+.79*rise)*(.57+.59*COLOR.a)*rib;
			local*=.61+.72*spots.g+.35*spots.a;
			local=mix(local,vec3(.125,.103,.027),stipe*.83);
			ROUGHNESS=.48;
			emit=.22+.85*rise*(1.-stipe);
		} else emit=.046;
	} else {
		vec3 ori=pow(abs(wn),vec3(3.));
		ori/=max(.001,dot(ori,vec3(1.)));
		vec3 u=wp*(k==4.?1.27:3.34);
		u+=vec3(.04,.02,.01)*spots.g;
		vec4 hmap=texture(biology,u.xy)*ori.z+texture(biology,u.xz)*ori.y+texture(biology,u.zy)*ori.x;
		float relief=hmap.r;
		float detail=.013;
		if(k==0. || k==10.){
			vec3 top=mix(tip_color,vec3(.65,.89,1.),smoothstep(.62,.85,seed));
			local=mix(local*(.51+.66*rise),top,tip*(.23+.52*seed));
			local*=.69+.58*variation;
			emit=.017+tip*.014;
		} else if(k==1.){
			local*=.60+.71*rise+.26*spots.a;
			local=mix(local,vec3(1.,.61,.31),tip*.36);
			// Pale feeding polyps across the living branches of the fan.
			float granules=texture(biology,(wp.xy+.36*wp.z)*3.).r;
			float head=smoothstep(.52,.77,granules);
			float detail_fade=1.-smoothstep(1.1,5.8,length(VERTEX));
			float cluster=smoothstep(.22,.68,variation)*detail_fade;
			local*=.82+.26*spots.a;
			local=mix(local,local*1.34+vec3(.318,.176,.094),cluster*head);
			local+=vec3(.031,.008,.002)*rise*variation;
			relief=hmap.a*.36+granules*.64; emit=.064; detail=.0067;
		} else if(k==2.){
			local*=.71+.55*spots.r;
			local=mix(local,tip_color,smoothstep(.88,1.,UV.y)*.6);
			emit=.029;
		} else if(k==3.){
			relief=hmap.a;
			local=mix(local,vec3(1.,.73,.374),tip*.32);
			local*=.86+.33*sin(UV.x*72.+UV.y*4.)+.27*spots.r;
			ao*=.3+.7*ao;
		} else if(k==4.){
			relief=hmap.g;detail=.018;
			local=mix(local*.44,local*1.6+vec3(.07,.11,.035),relief);
		} else if(k==5.){
			local=mix(local*(.43+.75*rise),mix(vec3(.95,.69,.88),vec3(.65,1.,.66),seed),tip*.84);
			emit=.078;
		} else if(k==7.) {
			relief=hmap.a;local*=.42+rise*.82;
		} else if(k==8.) {
			local*=.78+.37*spots.a;
		}
		float fade=1.-smoothstep(1.8,11.,length(VERTEX));
		float micro_h=relief+.12*spots.a;
		vec3 dvdx=dFdx(VERTEX); vec3 dvdy=dFdy(VERTEX);
		vec3 cx=cross(dvdy,n); vec3 cy=cross(n,dvdx);
		float area=dot(dvdx,cx);
		vec3 slope=(cx*dFdx(micro_h)+cy*dFdy(micro_h))*sign(area)/max(.000001,abs(area));
		NORMAL=normalize(n-detail*fade*slope);
		texture_value=.92+(relief-.37)*.78+spots.a*.095;
	}
	float shade=clamp(.24+.86*ao,.09,1.)*(.82+.26*spots.r+.13*spots.b);
	ALBEDO=max(local*shade*texture_value,vec3(.001));
	AO=clamp(.22+.95*ao,0.,1.);
	float bio=(k==0. || k==4. || k==5. || k==1.) ? smoothstep(.55,.98,seed)*(.16+.84*tip):0.;
	EMISSION=ALBEDO*(emit*sea_day*exp(.052*wp.y)+bio*.69*sea_bloomlife);
	incident=spectral_filter(-wp.y)*focus_light(wp,length(VERTEX));
	if(k==1. || k==5.){
		float scatter=pow(max(.0,dot(-wn,sea_sun)),1.24);
		float sunlit=sea_day*exp(.069*wp.y);
		EMISSION+=ALBEDO*vec3(1.39,.71,.32)*sunlit*(.063+.43*scatter)*rise;
	}
	if(k==9.){
		float through=max(0.,dot(-wn,sea_sun));
		float sunlit=sea_day*exp(.065*wp.y);
		EMISSION+=ALBEDO*through*vec3(1.8,1.4,.6)*sunlit*1.16;
	}
}
#include "lighting.gdshaderinc"
