shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,cull_disabled,shadows_disabled,fog_disabled;
#include "ocean.gdshaderinc"

// Brief flashes in water disturbed by tails and flippers. Instanced in world
// space with an individual decay, so no sprite is attached to a swimming body.
varying vec4 intensity;
void vertex(){
	vec4 q=INSTANCE_CUSTOM;
	float age=tidal_time-q.x;
	float phase=age/q.y;
	float seed=q.w;
	float spread=1.-exp(-age*3.2);
	vec3 wp=MODEL_MATRIX[3].xyz;
	float period=seed*TAU*11.;
	vec3 vortex=vec3(cos(period)*.61,sin(period*.92),cos(period*.77));
	wp+=vortex*spread*(.031+.088*seed)+vec3(.057,.014,-.026)*age;
	vec3 v=(VIEW_MATRIX*vec4(wp,1.)).xyz;
	float d=length(v);
	float pix=2.*d/(PROJECTION_MATRIX[1][1]*VIEWPORT_SIZE.y);
	float radius=.0046+q.z*.0073+.009*seed*seed;
	float size=max(3.2*pix,radius*1.57+.013*spread);
	float strength=(.67+.34*seed)*min(1.,1.69*radius/size);
	float envelope=smoothstep(.0,.065,phase)*(1.-smoothstep(.12,1.,phase));
	float flash=(.76+.24*cos(phase*17.+period*2.))*envelope;
	float factor=smoothstep(.23,1.5,d)*(1.-smoothstep(8.,25.,d));
	float night=(1.-smoothstep(.023,.28,sea_day))*(1.-smoothstep(24.,62.,-wp.y));
	float depth=smoothstep(46.,110.,-wp.y);
	factor*=max(night,depth*.34)*smoothstep(.081,.47,-wp.y);
	vec3 teal=mix(vec3(.008,.48,1.67),vec3(.043,1.41,1.33),seed);
	intensity=vec4(teal,flash*factor*strength*(1.-sea_lamp*.57));
	if(phase<0. || phase>=1. || intensity.a<.001) POSITION=vec4(-3.,-3.,0.,1.);
	else POSITION=PROJECTION_MATRIX*vec4(v+vec3(VERTEX.xy*size,0.),1.);
}
void fragment(){
	vec2 q=UV*2.-1.;
	float r=dot(q,q);
	if(r>1.)discard;
	float core=exp(-r*19.);
	float halo=.183*exp(-r*3.84);
	ALBEDO=intensity.rgb*(.84+.57*core);
	ALPHA=clamp(intensity.a*(core+halo),0.,1.);
}
