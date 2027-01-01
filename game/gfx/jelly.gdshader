shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,blend_mix,fog_disabled,shadows_disabled;
#include "ocean.gdshaderinc"
uniform vec4 motion;
uniform int skin=40;
uniform float model_length=1.;
uniform bool showcase=false;
varying vec3 wp;
varying vec3 local;
varying float part;
varying float phase;
varying float individual;
void vertex(){
	vec3 p=VERTEX;
	local=p;
	float kind=floor(COLOR.r*16.+.41);
	float clock=showcase?TIME:tidal_time;
	individual=showcase?.4:INSTANCE_CUSTOM.x;
	float t=clock*TAU*motion.x*(.83+.34*individual)+individual*TAU;
	phase=t;
	part=kind;
	float flex=pow(.5+.5*sin(t),1.7);
	float r=length(p.xz);
	float contraction=1.-.20*flex*smoothstep(.11,.41,r);
	if(kind<=2. || kind==5.){
		p.xz*=contraction;
		p.y*=1.+.18*flex;
		p.y-=.053*flex;
	}
	float y=max(.0,-p.y-.031);
	if(kind==4. || kind==5. || kind==7.){
		float q=atan(p.z,p.x);
		float wave=sin(t*.57-y*3.4+q*.24);
		float curl=cos(t*.43-y*3.+q*.33);
		float width=.083*(1.-exp(-4.*y));
		p.x+=width*wave+(.067+.06*cos(t*.4))*y;
		p.z+=width*curl+.066*sin(y*1.9+t*.32)*y;
		p.y+=.036*wave*y;
	}
	p.y+=.055*sin(t-.74);
	wp=(MODEL_MATRIX*vec4(p,1.)).xyz;
	VERTEX=p;
}
void fragment(){
	vec3 n=FRONT_FACING?NORMAL:-NORMAL;
	float fr=pow(1.-max(dot(n,VIEW),.0),1.78);
	// Exponential transmission matches the ocean pass without treating the
	// transparent bell as an opaque object in the depth buffer.
	float distance0=distance(wp,CAMERA_POSITION_WORLD);
	float ratio=showcase?1.:max(.035,exp(-.065*distance0));
	float d=showcase?0.:-wp.y;
	float beam=sea_lamp*smoothstep(.68,1.,-normalize(VERTEX).z);
	float ambient=showcase?.74:sea_day*exp(-max(0.,d-4.)*.077);
	vec3 c=vec3(.175,.68,1.);
	vec3 edge=vec3(.64,.96,1.3);
	float strength=.67;
	float opacity=1.;
	if(skin==40){c=mix(vec3(.26,.68,.94),vec3(.58,.46,.86),individual);strength=.74;}
	if(skin==41){c=vec3(1.,.302,.063);edge=vec3(1.184,.653,.269);opacity=1.4;}
	if(skin==42){c=vec3(.097,.71,.693);edge=vec3(.224,1.58,.866);strength=.96;}
	if(skin==43){c=vec3(.739,.813,.726);edge=vec3(.88,.95,.83);}
	if(skin==44){c=vec3(.374,.024,.043);edge=vec3(.568,.118,.074);opacity=1.48;}
	if(skin==45){c=vec3(.063,.012,.031);edge=vec3(.253,.036,.071);opacity=1.91;}
	if(skin==46){c=vec3(.225,.014,.007);edge=vec3(.491,.067,.031);opacity=2.71;}
	vec4 noise0=texture(ocean_noise,local.xz*3.7+local.y*vec2(.73,.98));
	float band=sin(phase*.82-UV.y*6.+individual*16.)*.5+.5;
	float veins=pow(max(.0,cos(UV.x*TAU*(skin==42?64.:32.)+.47*noise0.b)),18.);
	float sectors=pow(max(.0,cos(UV.x*TAU*(skin==44?20.:16.))),3.1);
	float pearly=pow(max(.0,noise0.a),4.);
	float alpha=.61;
	vec3 body=c;
	float glow=.093;
	if(part==0. || part==1.){
		float hem=smoothstep(.78,.99,UV.y);
		alpha=.135+.36*fr+.24*hem+veins*.28+sectors*.081+pearly*.136;
		if(part==1.)alpha*=.44;
		body=mix(c,edge,clamp(.46*fr+.29*hem+.24*veins+.41*pearly,.0,1.));
		if(skin==41)body*=.71+.33*sectors+.13*band;
		glow=.2*hem+.42*fr+.36*veins+.14*sectors;
		if(skin==42)glow+=1.84*hem*(.52+.48*band);
	}else if(part==2.){
		alpha=.68;body=edge;glow=1.18;
	}else if(part==3.){
		alpha=.63;
		if(skin==43){body=vec3(1.,.427,.009);alpha=.96;}
		glow=.29+.13*band;
	}else if(part==4.){
		float stripe=pow(abs(2.*UV.x-1.),2.);
		alpha=.37+.27*stripe+.19*noise0.a;
		body=mix(c,edge,.27+.56*stripe);
		glow=.09+.28*stripe;
	}else if(part==6.){
		alpha=.865;body=vec3(.704,.452,.971);glow=1.16;
	}else{
		alpha=.55*clamp(1.19+local.y*.37,.2,1.);
		body=mix(c,edge,.58);
		glow=.63;
	}
	body*=.76+.38*noise0.g+.24*noise0.b;
	float fill=(.29+.61*ambient+.32*beam+glow*strength*(.73+.56*band));
	float balance=showcase?.91:.68;
	float reflection=clamp(dot(n,normalize(vec3(-.42,.78,.37))),0.,1.);
	float key=.41+.86*reflection+.16*fr;
	if(skin>=44)key*=.34+.42*beam+.14*ambient;
	if(showcase && skin>=44)key=1.;
	ALBEDO=body*fill*(.38+ratio*.53)*balance*key;
	ALPHA=clamp(alpha*opacity*ratio*(showcase?1.:.81),.0,.98);
}

