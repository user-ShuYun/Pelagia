shader_type spatial;
render_mode unshaded,blend_mix,depth_draw_never,fog_disabled,cull_disabled,shadows_disabled;
#include "ocean.gdshaderinc"
varying vec4 mass;
varying vec2 phase;
varying float brightness;
varying float spin;
void vertex(){
	vec4 info=INSTANCE_CUSTOM;
	vec3 outlet=MODEL_MATRIX[3].xyz;
	float seed=info.w;
	float life=fract(tidal_time*(.176+.039*seed)+info.y);
	float h=life*mix(4.6,11.,smoothstep(.11,.82,info.x));
	float plume_width=(.16+info.x*.71+h*.122+h*h*.008)*(.78+seed*.6);
	float q=tidal_time*.76+outlet.x*.41-outlet.z*.78-h*1.15;
	vec2 swerve=vec2(sin(q),cos(q*1.43))*.23*plume_width+vec2(.064,-.008)*h;
	float wob=seed*126.+life*3.6;
	swerve+=plume_width*.26*vec2(sin(wob),cos(wob));
	vec3 p=outlet+vec3(swerve.x,h-.061,swerve.y);
	vec3 viewpos=(VIEW_MATRIX*vec4(p,1.)).xyz;
	float dist=length(viewpos);
	float opacity=smoothstep(0.,.063,life)*(1.-smoothstep(.28,.99,life));
	opacity*=smoothstep(.16,.57,dist)*(1.-smoothstep(16.,42.,dist));
	vec2 size=vec2(1.,1.18)*plume_width;
	POSITION=PROJECTION_MATRIX*vec4(viewpos+vec3(VERTEX.xy*size,0.),1.);
	float glow=sea_lamp*smoothstep(.62,.998,-normalize(viewpos).z);
	brightness=(.33+.65*glow)*exp(-dist*.047);
	mass=vec4(life,opacity,info.z,seed);
	phase=vec2(seed*2.28,info.z+life*.249);
	spin=seed*TAU+life*(2.54+info.z*2.);
}
void fragment(){
	vec2 p=UV*2.-1.;
	float r=dot(p,p);
	if(r>.99 || mass.y<.001)discard;
	float c=cos(spin),s=sin(spin);
	vec2 q=mat2(vec2(c,s),vec2(-s,c))*p;
	vec4 cloud=texture(ocean_noise,q*.42+phase);
	float shape=cloud.r*.58+cloud.g*.31+cloud.a*.16;
	float edge=smoothstep(.01,.82,1.-r);
	float alpha=mass.y*edge*smoothstep(.27,.64,shape)*.29;
	vec3 ash=mix(vec3(.023,.041,.045),vec3(.27,.34,.31),smoothstep(.28,.88,mass.z));
	ash*=.36+shape*.97;
	vec3 near=vec3(.33,.083,.012)*exp(-mass.x*12.);
	ALBEDO=ash*brightness+near;
	ALPHA=alpha;
}

