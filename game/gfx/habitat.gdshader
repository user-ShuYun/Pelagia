shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D iron:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D relief:filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 wp;
varying vec3 lp;
varying vec3 object_n;
varying vec3 incident;
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	lp=VERTEX;
	object_n=NORMAL;
}
float line(float x,float w){return 1.-smoothstep(w,w+max(.0001,fwidth(x)),abs(x));}
void fragment(){
	float k=floor(COLOR.r*32.+.5);
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 axis=abs(normalize(object_n));
	vec2 q=axis.x>max(axis.y,axis.z)?lp.zy:(axis.y>axis.z?lp.xz:lp.xy);
	vec2 st=q*.497;
	vec3 scratches=texture(iron,st).rgb;
	vec2 d=texture(relief,st).rg*2.-1.;
	vec4 rust=texture(ocean_noise,lp.xz*.083+lp.y*vec2(.041,.124));
	vec4 grain=texture(ocean_noise,q*vec2(1.714,.31));
	vec3 a=vec3(.86,.818,.705);
	vec3 emission=vec3(.0);
	float gloss=.424;
	float wear=.12;
	float facing=max(dot(n,VIEW),0.);
	if(k==1.){a=vec3(.015,.04,.063);gloss=.32;wear=.161;}
	if(k==2.){a=vec3(.974,.168,.021);gloss=.29;}
	if(k==3.){a=vec3(.155,.173,.181);gloss=.43;wear=.23;}
	if(k==4.){a=vec3(.439,.532,.553);gloss=.236;wear=.145;}
	if(k==5.){
		// A double shell of acrylic, frames and striped blinds visible behind.
		vec3 v=normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);
		vec3 ray=reflect(-v,normalize(object_n));
		vec2 interior=(lp.xz*vec2(.89,.79)+lp.y*vec2(.13,-.01))-ray.xz*.39;
		float edge=pow(1.-min(facing,1.),3.);
		float strips=texture(ocean_noise,interior*.72).g;
		float blinds=smoothstep(.40,.59,fract(lp.y*6.19-v.y*.41));
		float panel=smoothstep(.11,.17,fract((interior.x+interior.y)*.627+.31));
		float from_roof=smoothstep(.0,.63,ray.y);
		float shine=pow(max(.0,dot(ray,sea_sun)),61.)*.46;
		a=vec3(.006,.044,.061);
		// Dome on the sub is dark and cool, station windows are warmly lit.
		float sub=step(2.11,lp.z)*step(4.51,lp.x);
		vec3 tint=mix(vec3(1.,.472,.139),vec3(.169,.543,.813),smoothstep(.12,.64,cos(lp.x*.86+lp.z*1.6)+.39));
		emission=tint*(.079+.967*pow(strips,2.14))*(.61+.39*panel)*(.81+.19*blinds)*(1.-sub*.93);
		emission+=vec3(.026,.254,.374)*(from_roof*(.82+.43*sub)+edge)*(.38+.62*sea_day)+shine*sea_day;
		gloss=.104;wear=0.;
	}
	if(k==6.||k==7.){
		emission=k==6.?vec3(2.42,1.506,.681):vec3(.149,1.227,1.948);
		gloss=.16;wear=.0;
	}
	if(k==8.){
		a=mix(vec3(.012),vec3(1.,.511,.06),step(.5,fract((lp.x+lp.y)*2.4)));
	}
	if(k==9.){
		vec2 screen=vec2(UV.x/.755,UV.y/1.03);
		vec2 p=screen.yx;
		float r=length(p);
		float angle=atan(p.y,p.x);
		float sweep=fract(tidal_time*.21-angle*.159155+COLOR.b);
		float grid=line(abs(fract(p.x*10.)-.5)-.5,.006)+line(abs(fract(p.y*10.)-.5)-.5,.006);
		float rings=line(fract(r*9.+.5)-.5,.014);
		float sonar=(exp(-5.*sweep)*.35+.45*rings+line(p.x,.001)+line(p.y,.001))*(1.-smoothstep(.34,.368,r));
		float side=step(.37,abs(p.x))*step(.124,fract(p.y*22.+.031))*step(fract(p.y*22.+.031),.39);
		a=vec3(.004,.018,.023);
		emission=vec3(.051,.581,.778)*(.12+.141*grid+sonar+side*(.09+grain.g));
		emission+=vec3(.437,1.,.68)*smoothstep(.68,.81,texture(ocean_noise,p*1.91).b)*exp(-6.*sweep);
		gloss=.133;wear=.0;
	}
	if(k==10.){emission=vec3(3.12,.082,.017)*(.42+1.81*pow(.5+.5*sin(tidal_time*2.7+COLOR.b),11.));a=vec3(.7,.03,.01);wear=.0;}
	if(k==11.){a=vec3(.005,.01,.012);gloss=.48;}
	if(k==13.){a=vec3(.998,.566,.019);gloss=.3;wear=.075;}
	float flecks=smoothstep(.673,.787,grain.r*.31+rust.g*.41+rust.r*.21+scratches.r*.296+wear*.405);
	float salt=clamp(wear*grain.b*1.6,0.,.45);
	a*=mix(vec3(1.),.694+scratches*1.243,salt*2.79);
	a=mix(a,scratches*vec3(1.13,.69,.353),flecks*min(1.,wear*8.8));
	a*=.9+COLOR.g*.118;
	float range=length(VERTEX);
	NORMAL=bump(n,VERTEX,st,d*wear*.87);
	ALBEDO=a;
	ROUGHNESS=gloss;
	EMISSION=emission+a*(.18+.22*max(.0,object_n.y))*sea_day*exp(.053*wp.y);
	incident=spectral_filter(-wp.y)*focus_light(wp,range);
}
#include "lighting.gdshaderinc"
