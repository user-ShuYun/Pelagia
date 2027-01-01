// World-space metres. Tide time runs only during exploration or idle cinematics.
global uniform float tidal_time;
global uniform vec3 sea_sun;
global uniform vec3 sea_spectrum;
global uniform float sea_day;
global uniform float sea_dusk;
global uniform float sea_kelp;
global uniform float sea_lamp;
global uniform float sea_quality;
global uniform float sea_bloomlife;

uniform sampler2DArray wavefield : repeat_enable, filter_linear_mipmap;
uniform sampler2D ocean_noise : repeat_enable, filter_linear_mipmap;

vec3 waves(vec2 coords,float t,float lod) {
	float fr = fract(t*(1.0/7.5))*120.0;
	float f0 = floor(fr);
	float f1 = mod(f0+1.0,120.0);
	return mix(textureLod(wavefield,vec3(coords,f0),lod).rgb,textureLod(wavefield,vec3(coords,f1),lod).rgb,fract(fr));
}
vec2 footprint(vec3 wp) {
	return wp.xz - wp.y*sea_sun.xz/max(sea_sun.y,.38);
}
float turbulence(vec2 p) {
	return texture(ocean_noise,p).r;
}
vec3 spectral_filter(float metres) {
	float d = max(metres,0.0);
	return exp(-d*vec3(.070,.028,.018))*mix(vec3(1.),vec3(.77,1.06,.76),sea_kelp);
}
float focus_light(vec3 wp, float dd) {
	vec2 p=footprint(wp);
	vec2 flow=textureLod(ocean_noise,p*.028+vec2(.0027,-.0021)*tidal_time,1.).rg;
	p+=(flow-.5)*.67;
	float k=waves(p*.125+tidal_time*vec2(.013,-.008),tidal_time*.88,clamp(log2(max(dd,.1)*.081),.0,3.5)).r;
	float pool=smoothstep(.22,.89,flow.r+.21*(flow.g-.5));
	return mix(1.0,(.66+k*k*2.85)*(.57+pool*.71),exp(.034*min(0.0,wp.y+4.0)));
}
// Tangent frame from screen derivatives. A fallback is used at grazing angles.
vec3 bump(vec3 surf,vec3 viewpos,vec2 uv,vec2 perturb) {
	vec3 dx=dFdx(viewpos);
	vec3 dy=dFdy(viewpos);
	vec2 du=dFdx(uv);
	vec2 dv=dFdy(uv);
	vec3 a=cross(dy,surf);
	vec3 b=cross(surf,dx);
	vec3 x=a*du.x+b*dv.x;
	vec3 y=a*du.y+b*dv.y;
	float m=inversesqrt(max(max(dot(x,x),dot(y,y)),1e-15));
	return normalize(surf+(x*perturb.x-y*perturb.y)*m);
}

