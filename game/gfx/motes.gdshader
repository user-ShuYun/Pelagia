shader_type spatial;
render_mode unshaded,blend_add,depth_draw_never,cull_disabled,shadows_disabled,fog_disabled;
#include "ocean.gdshaderinc"
varying vec4 tint;
varying float speck;
void vertex(){
	vec4 rnd=INSTANCE_CUSTOM;
	float seed=rnd.w;
	float t=tidal_time;
	vec3 eye=CAMERA_POSITION_WORLD;
	float sway=sin(t*.19+seed*20.);
	vec3 drift=vec3(.061,-.047+.041*seed,-.023)*t+vec3(.25*sway,.14*cos(t*.42+rnd.x*8.),.12*sin(t*.51+seed*167.));
	vec3 p=mod((rnd.xyz-.5)*21.+drift-eye+10.5,21.)-10.5;
	vec3 wp=p+eye;
	float d=length(p);
	float depth=max(.0,-wp.y);
	vec3 a=(VIEW_MATRIX*vec4(wp,1.)).xyz;
	float scale=PROJECTION_MATRIX[1][1];
	float tiny=seed*seed;
	float pix=max(d/(scale*VIEWPORT_SIZE.y),.00002);
	float width=.002+.009*tiny+.031*(1.-smoothstep(.1,.87,d));
	width=max(width,1.9*pix);
	float glint=pow(.5+.5*cos(t*1.31+seed*221.),3.);
	float light=sea_day*exp(-depth*.072)*(.43+glint*1.7);
	float beam=sea_lamp*smoothstep(.71,.986,-normalize(a).z);
	float glittering=step(.952,seed)*sea_bloomlife*.83;
	float fade=smoothstep(.25,1.12,d)*(1.-smoothstep(5.6,10.4,d))*smoothstep(.015,.44,depth);
	float opacity=fade*(.23+tiny*.73)*(.028+.18*light+.15*beam+.96*glittering*glint);
	tint=vec4(mix(vec3(.65,.844,.95),vec3(.084,.795,1.32),glittering),opacity);
	speck=seed;
	POSITION=PROJECTION_MATRIX*vec4(a+vec3(VERTEX.xy*width,0.),1.);
}
void fragment(){
	vec2 q=UV*2.-1.;
	float r=dot(q,q);
	if(r>1.)discard;
	ALBEDO=tint.rgb;
	ALPHA=tint.a*exp(-r*3.87);
}

