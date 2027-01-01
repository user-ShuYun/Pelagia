shader_type spatial;
render_mode cull_back, fog_disabled;

#include "ocean.gdshaderinc"
uniform sampler2D sand_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D sand_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grit_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D grit_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D reef_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D reef_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_color : source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D rock_normal : hint_normal,filter_linear_mipmap_anisotropic,repeat_enable;
uniform bool stone=false;

varying vec3 wp;
varying vec3 wn;
varying vec3 incident;
void vertex() {
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
}
void fragment() {
	float d=length(VERTEX);
	float depth=-wp.y;
	vec3 n=normalize(wn);
	vec4 mask=texture(ocean_noise,wp.xz*.07+wp.y*.016);
	vec4 fine=texture(ocean_noise,wp.xz*.425+wp.y*.114);
	float ridge=stone ? 1.0 : smoothstep(.33,.77,COLOR.r+.40*(mask.g-.5)+.27*(fine.g-.5)+.17*(mask.b-.5));
	vec3 wt=pow(abs(n),vec3(5.));
	wt/=max(dot(wt,vec3(1.)),.0001);
	vec2 u0=wp.xz*.29;
	vec2 u1=wp.zy*.38;
	vec2 u2=wp.xy*.38;
	vec3 mid=texture(reef_color,u0).rgb;
	vec3 rc=texture(rock_color,u1).rgb*wt.x+texture(rock_color,u2).rgb*wt.z+mid*wt.y;
	vec2 nr0=texture(reef_normal,u0).xy*2.-1.;
	vec2 nr1=texture(rock_normal,u1).xy*2.-1.;
	vec2 nr2=texture(rock_normal,u2).xy*2.-1.;
	vec3 nd=normalize(bump(NORMAL,VERTEX,u0,nr0*.95)*wt.y+bump(NORMAL,VERTEX,u1,nr1*1.1)*wt.x+bump(NORMAL,VERTEX,u2,nr2*1.1)*wt.z);
	float life=mask.g*.47+mask.r*.2+fine.r*.33;
	vec3 crust=mix(vec3(.29,.31,.28),vec3(.79,.75,.58),smoothstep(.24,.8,life));
	crust=mix(crust,vec3(.42,.22,.21),smoothstep(.62,.83,mask.b*.35+fine.r*.25+mask.r*.4)*.74);
	vec3 cliff=rc*crust*1.32;
	if (stone) {
		vec3 pigment=pow(COLOR.rgb,vec3(1.7));
		cliff=mix(cliff*.7,pigment*crust*(rc*3.9+.38),.7)*(.33+.84*COLOR.a);
		cliff*=.78+clamp(n.y,0.,1.)*.38;
	}
	vec3 albedo=cliff;
	vec3 norm=nd;
	if (!stone) {
		vec2 st=mat2(vec2(.87,.49),vec2(-.49,.87))*wp.xz*.324;
		vec2 st2=wp.xz*.43;
		float shingle=smoothstep(.34,.86,COLOR.b*.46+mask.r*.25+fine.g*.3+COLOR.r*.52);
		vec3 sand=mix(texture(sand_color,st).rgb*vec3(1.96,2.04,1.91),texture(grit_color,st2).rgb*1.36,shingle);
		vec2 ns=mix(texture(sand_normal,st).xy*2.-1.,texture(grit_normal,st2).xy*2.-1.,shingle);
		float sw=wp.x*8.2+sin(wp.z*1.46+wp.x*.46)*1.08+mask.r*2.1;
		float crest=cos(sw)*(.3+.7*mask.r);
		ns+=vec2(crest,.25*crest)*.15*(1.-ridge);
		sand*=.94+crest*.115+.18*mask.g;
		albedo=mix(sand,cliff,ridge)*COLOR.g;
		norm=normalize(mix(bump(NORMAL,VERTEX,st,ns*.52),nd,ridge));
	}
	NORMAL=norm;
	ALBEDO=albedo*1.24;
	ROUGHNESS=.88;
	AO=clamp(.4+mask.a*.23+max(0.,n.y)*.4,.3,1.);
	incident=spectral_filter(depth)*focus_light(wp,d);
}
#include "lighting.gdshaderinc"

