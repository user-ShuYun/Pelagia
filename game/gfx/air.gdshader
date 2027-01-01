shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,depth_draw_never,fog_disabled,shadows_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D background : hint_screen_texture,repeat_disable,filter_linear;
varying vec4 bubble;
varying float wobble;
varying vec2 sunlight;
void vertex(){
	vec4 state=INSTANCE_CUSTOM;
	float age=max(0.,tidal_time-state.x);
	float radius=state.y;
	float seed=state.z;
	float tag=state.w;
	float phase=age*(6.4+5.3*seed)+seed*81.;
	float velocity=.29+radius*6.2+.16*seed;
	vec3 p=MODEL_MATRIX[3].xyz;
	p.y+=velocity*age+.126*(1.-exp(-age*4.1));
	p.x+=.024*sin(phase)+age*(.107*tag-.051);
	p.z+=.026*cos(phase*.724)+age*.045*(seed-.59);
	vec3 v=(VIEW_MATRIX*vec4(p,1.)).xyz;
	float d=length(v);
	float stretch=1.+.057*sin(2.*phase)+radius*5.;
	wobble=phase;
	float alive=smoothstep(.0,.096,age)*(1.-smoothstep(3.42,4.37,age));
	alive*=smoothstep(.11,.29,d)*(1.-smoothstep(2.3,4.2,d))*smoothstep(.0,.15,-p.y);
	float depth=exp(p.y*.053);
	bubble=vec4(alive,sea_day*depth+.61*sea_lamp,.47*PROJECTION_MATRIX[1][1]*radius/max(d,.1),seed);
	vec2 rim=(VIEW_MATRIX*vec4(sea_sun,0.)).xy;
	sunlight=normalize(rim+vec2(.0001));
	vec2 bill=VERTEX.xy*radius*vec2(stretch,1./stretch);
	POSITION=PROJECTION_MATRIX*vec4(v+vec3(bill,0.),1.);
	if(alive<.0001)POSITION=vec4(2.,2.,2.,1.);
}
void fragment(){
	vec2 a=(UV-.5)*vec2(2.,-2.);
	a.y+=.077*cos(wobble*1.27+a.x*3.16)*a.x*a.x;
	float r2=dot(a,a);
	if(r2>=1.)discard;
	float z=sqrt(1.-r2);
	float fres=pow(1.-z,2.);
	float inside=smoothstep(.27,.61,r2)*(1.-smoothstep(.75,.962,r2));
	float rim=smoothstep(.44,.954,r2);
	float glint=exp(-89.*dot(a-.63*sunlight,a-.63*sunlight));
	float back=exp(-21.*dot(a+.65*sunlight,a+.65*sunlight));
	vec2 offset=a*vec2(-.563,1.)*bubble.z*(.74+1.48*z);
	vec3 scene=textureLod(background,SCREEN_UV+offset,0.).rgb;
	vec3 col=mix(vec3(.0,.056,.093),min(scene,vec3(.83)),.38);
	col*=1.-.81*inside;
	col+=vec3(.36,.79,1.)*(.62*rim+.86*fres+.48*back+.179*inside*max(.0,dot(a,sunlight)));
	col+=vec3(3.9,4.,4.)*glint;
	ALBEDO=col*(.034+1.39*bubble.y);
	ALPHA=bubble.x*(.089+.388*max(inside,rim)+.517*glint+.24*back)*(1.-smoothstep(.94,1.,r2));
}
