shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled;
#include "ocean.gdshaderinc"
varying vec3 wp;
uniform sampler2D reflected_world : repeat_disable, filter_linear;
uniform float mirror_weight=0.;
uniform vec2 mirror_projection=vec2(1.);

float swell(vec2 xz,float t) {
	return .11*sin(dot(xz,vec2(.70,.13))+t*1.55)+.064*sin(dot(xz,vec2(-.42,1.1))+t*1.83)+.043*sin(dot(xz,vec2(1.35,.83))-t*2.05);
}
void vertex() {
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	VERTEX.y+=swell(wp.xz,tidal_time);
	wp.y+=swell(wp.xz,tidal_time);
}
void fragment() {
	vec3 viewdir=normalize(wp-CAMERA_POSITION_WORLD);
	vec2 p=wp.xz;
	float d=length(VERTEX);
	float t=tidal_time;
	float f=clamp(log2(max(1.,d*.08)),0.,4.);
	vec2 drift=vec2(.013,-.008)*t;
	vec2 waveUV=p/8.+drift;
	vec3 a=waves(waveUV,t*.88,f);
	vec2 b=waves(mat2(vec2(2.84,1.81),vec2(-1.81,2.84))*waveUV-drift*4.,t*.64,f+1.4).gb;
	vec2 gradient=(a.gb-.5)*.76+(b-.5)*.35;
	gradient+=vec2(.070,.013)*cos(dot(p,vec2(.7,.13))+t*1.55)+vec2(-.027,.07)*cos(dot(p,vec2(-.42,1.1))+t*1.83);
	vec3 n=normalize(vec3(-gradient.x,1.,-gradient.y));
	float c=max(dot(n,viewdir),0.);
	float k=1.-1.333*1.333*(1.-c*c);
	float trans=smoothstep(-.04,.035,k);
	vec3 sky_ray=refract(viewdir,-n,1.333);
	vec3 sun_ray=refract(sea_sun,vec3(0,-1,0),1.333);
	vec3 refl=reflect(viewdir,n);
	float facing=clamp(dot(viewdir,sea_sun),0.,1.);
	float glow=pow(facing,15.);
	float sun=max(dot(sky_ray,sun_ray),0.);
	float glitter=pow(sun,1800.)*8.+pow(sun,112.)*.9;
	vec3 cloud=texture(ocean_noise,sky_ray.xz*.2+vec2(.2,.5)+.001*t).rgb;
	float cover=smoothstep(.44,.83,cloud.r*.76+cloud.g*.24);
	vec3 sky=mix(vec3(.12,.67,1.13),vec3(.31,.72,1.42),clamp(sky_ray.y,0.,1.));
	sky=mix(sky,vec3(1.08,1.32,1.63),cover*.72);
	vec3 s=sea_spectrum*sea_day;
	sky*=s;
	sky+=vec3(.008,.035,.074)*(1.-sea_day);
	sky+=glitter*(s+vec3(.12,.17,.22));
	float reflectionShift=texture(ocean_noise,refl.xz*.35+vec2(.52,.2)+wp.xz*.014).r;
	vec3 reflection=mix(vec3(.007,.083,.197),vec3(.035,.33,.53),smoothstep(-.52,.2,refl.y));
	reflection*=mix(.28,1.05,reflectionShift);
	reflection+=sea_spectrum*(.07+.43*glow)*a.r*max(0.,.7+refl.y);
	reflection*=vec3(.72,.94,1.)*(.021+sea_day);
	// Internal reflections below the critical angle expose the actual
	// moving reef. Use an estimated path to reproject the wave perturbation
	// into the wider mirrored frustum and fade at its border.
	if(mirror_weight>.001 && trans<.999){
		float length_to_bottom=clamp(4.7/max(.17,-refl.y),3.,14.);
		vec3 R=normalize(mix(reflect(viewdir,vec3(.0,1.,.0)),refl,.58));
		vec3 point=wp+R*length_to_bottom;
		vec3 mv=(VIEW_MATRIX*vec4(point*vec3(1.,-1.,1.),1.)).xyz;
		vec2 uv=.5+.5*mv.xy*mirror_projection/max(.001,-mv.z);
		vec2 inside=min(uv,1.-uv);
		float weight=mirror_weight*smoothstep(.012,.123,min(inside.x,inside.y));
		weight*=smoothstep(.025,.27,-R.y)*(1.-smoothstep(12.,26.,d));
		vec2 step_uv=.86/vec2(textureSize(reflected_world,0));
		vec2 dx=vec2(step_uv.x,.0);
		vec2 dy=vec2(.0,step_uv.y);
		vec3 bounce=textureLod(reflected_world,uv,0.).rgb*.4;
		bounce+=textureLod(reflected_world,uv-dx,0.).rgb*.15;
		bounce+=textureLod(reflected_world,uv+dx,0.).rgb*.15;
		bounce+=textureLod(reflected_world,uv-dy,0.).rgb*.15;
		bounce+=textureLod(reflected_world,uv+dy,0.).rgb*.15;
		vec3 blue=reflection*(.26+.12*glow);
		reflection=mix(reflection,blue+bounce*.78,weight);
	}
	float fresnel=.024+.84*pow(1.-c,4.);
	vec3 light=mix(reflection,sky,(1.-fresnel)*trans);
	light+=pow(facing,68.)*s*.35;
	light=mix(light,vec3(.001,.11,.205)*(.045+sea_day),smoothstep(35.,95.,d));
	ALBEDO=light;
}
