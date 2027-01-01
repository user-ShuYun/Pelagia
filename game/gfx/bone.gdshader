shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D reef:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D pores:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 wp;
varying vec3 incident;
void vertex(){
	vec3 p=VERTEX;
	float k=floor(COLOR.r*32.+.5);
	if(k==3.){
		p.x+=.011*UV.y*sin(tidal_time*2.24+p.z*8.);
		p.z+=.027*UV.y*cos(tidal_time*1.92+p.x*6.);
	}
	wp=(MODEL_MATRIX*vec4(p,1.)).xyz;
	VERTEX=p;
}
void fragment(){
	float kind=floor(COLOR.r*32.+.5);
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 wn=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	vec3 weights=abs(wn);
	vec2 q=(weights.y>max(weights.x,weights.z)?wp.xz:((weights.z>weights.x?wp.xy:wp.zy)))*1.67;
	vec3 grit=texture(reef,q*.67).rgb;
	vec2 dent=texture(pores,q*1.77).rg*2.-1.;
	vec4 tarnish=texture(ocean_noise,q*.43);
	float stained=smoothstep(.48,.78,tarnish.r*.55+tarnish.g*.29+COLOR.b*.23);
	float shade=(.75+wn.y*.16+.33*tarnish.b)*mix(.66,1.,smoothstep(-189.,-188.5,wp.y));
	vec3 albedo=mix(vec3(.66,.54,.36),vec3(.128,.11,.054),stained)*(.69+grit*1.76);
	vec3 emission=vec3(.007,.019,.034)*shade;
	float shine=.81;
	if(kind==0.){
		n=bump(n,VERTEX,q*1.77,dent*.71);
	}else if(kind==1.){
		albedo=vec3(.008,.012,.009);
		emission*=.043;
		shine=.28;
	}else if(kind==2.){
		albedo=vec3(.74,.55,.38);
	}else if(kind==3.){
		albedo=vec3(.779,.027,.028);
		emission=vec3(.146,.008,.013)*(.64+.45*COLOR.a);
	}else{
		albedo=vec3(.87,.75,.55);
		emission+=vec3(.046,.027,.015)*shade;
		shine=.45;
	}
	ALBEDO=albedo*COLOR.g*shade;
	NORMAL=n;
	ROUGHNESS=shine;
	EMISSION=emission;
	incident=vec3(.0);
}
#include "lighting.gdshaderinc"
