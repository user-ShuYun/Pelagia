shader_type spatial;
render_mode cull_disabled, fog_disabled;
#include "ocean.gdshaderinc"
uniform vec3 root_tint : source_color=vec3(.39,.132,.10);
uniform vec3 arm_tint : source_color=vec3(.94,.284,.102);
uniform vec3 tip_tint : source_color=vec3(1.,.852,.494);
uniform float phase_shift=0.;
uniform vec4 guests[5];
uniform int visitors=0;
varying vec3 wp;
varying vec3 incident;
varying vec3 local;
varying float touch;
void vertex(){
	vec3 p=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	local=VERTEX;
	touch=.0;
	if(COLOR.a>.44){
		float t=tidal_time;
		float rise=COLOR.r;
		float scale=rise*rise;
		float radial=COLOR.g;
		float size=COLOR.a;
		float q=phase_shift+COLOR.b*TAU;
		// Low frequency swell carries the entire colony. Travelling waves
		// make the ends lag behind each flexible stem.
		float wave=t*1.56+dot(p.xz,vec2(4.77,3.17))-rise*1.34;
		float curl=.017*sin(wave)+.009*sin(wave*1.71+q);
		vec3 offset=vec3(.016*sin(t*.83+phase_shift)+curl,.0,.018*sin(t*1.16+q*.21+p.x*4.)+.006*sin(wave*2.61+q));
		float fold=.004*cos(t*.94+q+radial*3.);
		for (int i=0;i<5;i++){
			if(i>=visitors) break;
			vec3 gap=p-guests[i].xyz;
			float reach=max(.001,guests[i].w);
			float n=length(gap);
			float near=1.-smoothstep(.018,reach,n);
			offset+=gap*(near*.038/max(.012,n));
			touch=max(touch,near);
		}
		vec3 deflect=offset*scale*(.64+.48*size);
		deflect.y+=scale*(fold-length(deflect.xz)*.24-.022*touch);
		p+=deflect;
		// Tilt the normal by the gradient of tip displacement.
		vec3 local_shift=transpose(mat3(MODEL_MATRIX))*deflect;
		vec3 n=NORMAL;
		n.y-=dot(n,local_shift)*9.8;
		NORMAL=normalize(n);
	}
	wp=p;
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(p,1.);
}
void fragment(){
	float h=COLOR.r;
	float s=COLOR.b;
	float radial=COLOR.g;
	float thickness=COLOR.a;
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 side=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	float d=length(VERTEX);
	float glancing=pow(1.-max(dot(n,VIEW),.0),2.7);
	vec3 speck=texture(ocean_noise,local.xz*6.5+local.y*vec2(2.7,4.51)).rgb;
	vec3 albedo=root_tint;
	float thin=.0;
	float ao=.62;
	if(thickness>.44){
		float ridge=smoothstep(.64,.87,h);
		float bulb=smoothstep(.70,.90,h+(.7-s)*.13+.067*speck.b);
		float hot_end=smoothstep(.92,.997,h);
		float vein=.04*cos(TAU*(UV.x*6.+h*.74));
		float dim=.76+.35*s+.112*cos(UV.x*TAU+5.*h+phase_shift);
		albedo=mix(root_tint,arm_tint,smoothstep(.05,.83,h));
		albedo=mix(albedo,tip_tint,bulb*(.31+.49*s));
		float lace=exp(-abs(h-.839-.022*sin(UV.x*TAU*3.))*38.);
		albedo=mix(albedo,vec3(1.,.793,.779),.20*hot_end+.093*lace);
		albedo=mix(albedo,arm_tint,hot_end*(.167+.154*(1.-s)));
		albedo*=dim*(.9+.15*speck.g+vein);
		float pepper=smoothstep(.678,.815,speck.r);
		albedo+=vec3(.097,.112,.103)*pepper*(.27+.73*ridge);
		albedo*=1.-.084*smoothstep(.698,.87,speck.g);
		ao=mix(.19,.96,smoothstep(.0,.94,h))*(.82+.18*radial);
		thin=(.49+.46*ridge)*(.34+.66*h)*(.97+.17*touch);
		ROUGHNESS=mix(.68,.34,ridge);
	} else {
		albedo*=.63+.61*h+.41*speck.b;
		albedo*=.72+.31*s;
		ao=.32;
		ROUGHNESS=.78;
	}
	float energy=sea_day*exp(.041*wp.y);
	float scatter=pow(max(0.,-dot(side,sea_sun)),1.39);
	NORMAL=n;
	ALBEDO=albedo*(.51+.54*ao);
	AO=ao;
	EMISSION=albedo*(.05+.44*scatter+.17*glancing)*thin*energy;
	EMISSION+=tip_tint*thin*glancing*(.107*energy+.18*sea_bloomlife);
	EMISSION+=sqrt(arm_tint)*thin*(.049+.051*glancing)*energy;
	incident=spectral_filter(-wp.y)*focus_light(wp,d);
}
#include "lighting.gdshaderinc"
