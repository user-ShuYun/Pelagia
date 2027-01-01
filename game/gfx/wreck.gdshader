shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D iron_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D iron_normal:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D teak_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D teak_normal:filter_linear_mipmap_anisotropic,repeat_enable;
uniform sampler2D reef_color:source_color,filter_linear_mipmap_anisotropic,repeat_enable;
varying vec3 incident;
varying vec3 wp;
varying vec3 lp;
varying vec3 object_n;
void vertex(){
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	lp=VERTEX;
	object_n=NORMAL;
}
void fragment(){
	float kind=floor(COLOR.r*32.+.5);
	vec3 n=normalize(NORMAL);
	if(dot(n,VIEW)<0.)n=-n;
	vec3 normal_axes=abs(normalize(object_n));
	vec2 faceting=normal_axes.x>max(normal_axes.y,normal_axes.z)?lp.zy:(normal_axes.y>normal_axes.z?lp.xz:lp.xy);
	vec2 proj=faceting*.39;
	if(kind==0.)proj=UV*.37;
	vec2 v=lp.xz*.14+lp.y*vec2(-.51,.33);
	vec4 pools=texture(ocean_noise,v*.71);
	vec4 cavities=texture(ocean_noise,faceting*.32+.11*pools.g);
	vec3 oxide=texture(iron_color,proj).rgb;
	vec3 calc=texture(reef_color,proj*.82).rgb;
	vec2 height=texture(iron_normal,proj).rg*2.-1.;
	vec3 paint=vec3(.074,.134,.18);
	float wear=.55;
	float glint=.75;
	if(kind==0.){
		paint=mix(vec3(.249,.051,.014),paint,smoothstep(-2.7,-2.62,lp.y+.04*lp.z));
		paint=mix(paint,vec3(.8,.65,.36),1.-smoothstep(.065,.080,abs(lp.y+.486-.007*lp.z)));
		wear=.69;
	}
	if(kind==1.){paint=vec3(.114,.127,.104);wear=.87;}
	if(kind==2.){paint=vec3(.66,.662,.522);wear=.47;}
	if(kind==5.){paint=vec3(.108,.19,.18);wear=.68;}
	if(kind==6.){paint=vec3(.09,.052,.033);wear=.88;}
	if(kind==7.){paint=vec3(.58,.114,.014);wear=.49;}
	if(kind==8.){paint=vec3(.09,.071,.045);wear=.29;}
	if(kind==12.){paint=vec3(.33,.223,.088);wear=.78;glint=.5;}
	float coat=cavities.r*.33+pools.g*.26+cavities.a*.15+.13*oxide.r+.13*COLOR.b+.12*texture(ocean_noise,faceting*vec2(1.83,.23)).b;
	float scrape=smoothstep(.46,.56,coat+wear*.34-.167);
	vec3 corrosion=oxide*vec3(1.75,.96,.49)+vec3(.071,.016,.006);
	corrosion=mix(corrosion,vec3(.36,.093,.011),smoothstep(.68,.85,cavities.b)*.66);
	vec3 pigment=mix(paint*(.39+oxide*2.75),corrosion,scrape);
	if(kind==3.){
		proj=faceting*.28;
		pigment=texture(teak_color,proj).rgb*vec3(.94,.83,.59);
		height=texture(teak_normal,proj).rg*2.-1.;
	}
	float up=max(.0,object_n.y);
	float carpet=smoothstep(.501,.82,cavities.g*.41+pools.r*.39+cavities.a*.15+.148*up);
	pigment=mix(pigment,vec3(.16,.17,.098)*(.26+calc*2.4),carpet);
	pigment*=.87+.22*cavities.b+.14*pools.g;
	if(kind==9.)pigment=calc*1.7+vec3(.071,.073,.03)*pools.b;
	if(kind==4.){pigment=vec3(.005,.011,.015);glint=.4;}
	if(kind==10.){pigment=vec3(.03,.074,.088);glint=.22;}
	float range=length(VERTEX);
	vec3 rough=bump(n,VERTEX,proj,height*1.34);
	NORMAL=normalize(mix(rough,n,smoothstep(7.,40.,range)*.81));
	ALBEDO=clamp(pigment,vec3(.004),vec3(1.));
	ROUGHNESS=glint;
	AO=COLOR.g;
	EMISSION=ALBEDO*(.156+.31*up)*sea_day*exp(.046*wp.y);
	incident=spectral_filter(-wp.y)*focus_light(wp,range);
}
#include "lighting.gdshaderinc"

