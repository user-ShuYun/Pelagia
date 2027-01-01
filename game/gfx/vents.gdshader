shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D rock:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D relief:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 wp;
varying vec3 incident;
void vertex(){
	vec3 p=VERTEX;
	float k=floor(COLOR.r*32.+.5);
	if(k==2.){
		p.x+=.013*sin(tidal_time*1.6+p.z*7.+8.*COLOR.b);
		p.z+=.011*cos(tidal_time*1.92+p.x*3.);
	}
	wp=(MODEL_MATRIX*vec4(p,1.)).xyz;
	VERTEX=p;
}
void fragment(){
	float kind=floor(COLOR.r*32.+.5);
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 wn=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	vec3 weights0=abs(wn);
	vec2 q=weights0.y>max(weights0.x,weights0.z)?wp.xz:((weights0.z>weights0.x?wp.xy:wp.zy));
	vec3 detail=texture(rock,q*.93).rgb;
	vec2 dent=texture(relief,q*.93).rg*2.-1.;
	vec4 patches=texture(ocean_noise,q*.51);
	float oxides=smoothstep(.53,.77,patches.r*.43+patches.g*.35+COLOR.b*.32);
	float end=COLOR.a;
	float pulse=.89+.1*sin(tidal_time*1.3+wp.y*5.+patches.r*2.);
	vec3 albedo=vec3(.07,.077,.082);
	vec3 emission=vec3(0.);
	float shine=.77;
	if(kind==0.){
		albedo=mix(albedo,vec3(.464,.225,.038),oxides);
		albedo*=.49+detail*2.56;
		albedo+=vec3(.14,.20,.16)*smoothstep(.57,.76,patches.b)*COLOR.b;
		emission+=vec3(1.,.26,.048)*end*end*pulse*4.6;
		emission+=vec3(.01,.031,.039)*patches.a*patches.g*COLOR.g;
		n=bump(n,VERTEX,q*.93,dent*1.3);
	}else if(kind==1.){
		albedo=vec3(.83,.77,.66)*COLOR.g;
		emission=vec3(.034,.041,.045)*COLOR.g;
	}else if(kind==2.){
		albedo=vec3(.891,.127,.054);
		emission=vec3(.43,.031,.012)*end*.64;
		shine=.54;
	}else{
		albedo=vec3(.085,.107,.127);
		float fres=pow(max(0.,1.-dot(n,VIEW)),3.);
		emission=vec3(.066,.138,.172)*fres;
		shine=.27;
	}
	ALBEDO=albedo*COLOR.g;
	NORMAL=n;
	ROUGHNESS=shine;
	EMISSION=emission;
	incident=vec3(.0);
}
#include "lighting.gdshaderinc"

