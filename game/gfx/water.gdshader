shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,depth_test_disabled,fog_disabled,shadows_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D scene_tex : hint_screen_texture,repeat_disable,filter_linear;
uniform sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform float shaft_amount=1.;
uniform int shadow_bodies=0;
uniform vec4 body_u[4];
uniform vec4 body_v[4];
uniform vec4 body_cap[4];
uniform vec4 body_alpha;
uniform float exposure=1.;
uniform float vignette=1.;
uniform float clarity=1.;
uniform float pulse_radius=-1.;
uniform float photo_focus=0.;
uniform float focal_range=4.;
uniform vec3 sonar_center=vec3(0.);
void vertex(){
	POSITION=vec4(VERTEX.xy,1.,1.);
}
float interleaved(vec2 pixel){
	return fract(52.982*fract(.06711056*pixel.x+.00583715*pixel.y));
}
vec3 volume(vec3 origin,vec3 dir,float range,float forward,float noise) {
	float ds=min(46.,range);
	float sunlit=sea_day*exp(-.037*max(-origin.y-3.,0.));
	float k=(.16+.82*forward*forward+1.8*pow(forward,16.))*sunlit;
	float density=0.;
	vec2 start=footprint(origin);
	vec2 stride=dir.xz-dir.y*sea_sun.xz/max(.38,sea_sun.y);
	vec2 drift=tidal_time*vec2(.0042,-.003);
	float count=sea_quality<.5 ? 16. : (sea_quality>1.5 ? 64. : 40.);
	float dl=ds/count;
	if(k>.006 && shaft_amount>.01){
		for(int i=0;i<64;i++){
			if(float(i)>=count) break;
			float s=(float(i)+.5+.38*(noise-.5))*dl;
			vec2 x=start+stride*s;
			vec4 field=textureLod(ocean_noise,x*.031+drift*.63,2.4);
			vec4 rip=textureLod(ocean_noise,x*.067+drift,2.75);
			float pool=field.r*.60+field.g*.17+rip.g*.18+rip.b*.05;
			float crease=field.b*.45+rip.r*.55;
			float rays=smoothstep(.469,.744,pool)*(.14+1.35*smoothstep(.22,.82,crease));
			rays+=.91*smoothstep(.63,.92,field.r*.6+rip.r*.4)*smoothstep(.45,.85,rip.b);
			density+=rays*exp(-s*(.085-dir.y*.038));
		}
	}
	return vec3(.32,.66,.94)*sea_spectrum*density*dl*k*.074*shaft_amount;
}
// Intersect the sight line with the projected body and clip the interval
// to the lee of its centre plane. Integrate extinction only in that chord.
// The edge gets softer as sunlight travels farther from the animal.
float occluded_water(vec3 dir, float depth){
	float ds=min(depth,44.);
	float k=.085-dir.y*.038;
	float result=0.;
	for(int i=0;i<4;i++){
		if (i>=shadow_bodies) break;
		vec4 u=body_u[i],v=body_v[i],cap=body_cap[i];
		vec2 o=vec2(u.w,v.w);
		vec2 delta=vec2(dot(dir,u.xyz),dot(dir,v.xyz));
		float inv=1./max(1.e-8,dot(delta,delta));
		float mid=-dot(o,delta)*inv;
		vec2 at=o+mid*delta;
		float r2=dot(at,at);
		if(r2>=1.21) continue;
		float radius=sqrt(max(.0,(1.21-r2)*inv));
		float start=max(.0,mid-radius);
		float end=min(ds,mid+radius);
		float slope=dot(dir,cap.xyz);
		float split=-cap.w/(abs(slope)<.00001 ? .00001 : slope);
		if (slope<-.00001) start=max(start,split);
		else end=min(end,split);
		if(end<=start) continue;
		float height=max(.0,-cap.w-slope*(start+end)*.5);
		float soft=smoothstep(0.,19.,height);
		float edge=1.-smoothstep(.72-soft*.42,1.21,r2);
		float chord=exp(-k*start)-exp(-k*end);
		result+=chord*body_alpha[i]*edge*exp(-.065*height);
	}
	return clamp(result/max(.05,1.-exp(-k*ds)),.0,1.);
}
void fragment() {
	vec2 uv=SCREEN_UV;
	float z=textureLod(depth_tex,uv,0.).r;
	vec4 ray=INV_PROJECTION_MATRIX*vec4(uv*2.-1.,z,1.);
	float d=min(280.,length(ray.xyz)/max(.00001,ray.w));
	vec3 dir=normalize((INV_VIEW_MATRIX*vec4(normalize(ray.xyz),0.)).xyz);
	vec3 eye=CAMERA_POSITION_WORLD;
	float camDepth=max(.0,-eye.y);
	float height=max(0.,camDepth-dir.y*min(d,25.)*.4);
	float deep=smoothstep(8.,122.,height);
	float facing=clamp(dot(dir,sea_sun),0.,1.);
	float up=smoothstep(-.80,.79,dir.y);
	float grain=interleaved(FRAGCOORD.xy);
	vec2 centered=uv-.5;
	float rad=dot(centered,centered);
	vec3 scene=textureLod(scene_tex,uv,0.).rgb;
	if (d>183.)scene=vec3(0.);
	if (photo_focus>.001) {
		float blur=smoothstep(.13,.92,abs(d-focal_range)/max(1.2,max(d,focal_range)))*photo_focus;
		if (blur>.01){
			vec3 sample_sum=scene;
			for(int i=0;i<12;i++){
				float theta=float(i)*2.399+grain*.25;
				vec2 delta=vec2(cos(theta),sin(theta))*sqrt(float(i)+1.)*blur/VIEWPORT_SIZE;
				sample_sum+=textureLod(scene_tex,uv+delta,0.).rgb;
			}
			scene=sample_sum/13.;
		}
	}
	vec3 sigma=mix(vec3(.129,.079,.070),vec3(.107,.077,.065),deep);
	sigma*=mix(vec3(1.),vec3(1.15,1.0,1.42),sea_kelp)*clarity;
	vec3 transmission=exp(-sigma*max(0.,d-.48)*mix(.72,1.24,smoothstep(2.,29.,d)));
	vec3 scatter=mix(vec3(.001,.024,.078),vec3(.012,.218,.435),up*up);
	scatter+=vec3(.005,.102,.174)*pow(facing,3.)+vec3(.063,.19,.225)*pow(facing,24.);
	scatter=mix(scatter,scatter*vec3(1.05,1.03,.57)+vec3(.019,.03,.0),sea_kelp);
	scatter*=mix(vec3(1.),vec3(1.6,.80,.71),sea_dusk);
	scatter*=sea_day*mix(vec3(1.32,1.14,1.06),vec3(1.),smoothstep(0.,9.,camDepth));
	scatter*=exp(-vec3(.083,.047,.030)*max(height-6.,0.));
	scatter+=vec3(.00058,.0037,.013)*(.44+up*.84)*(1.-sea_day);
	scatter+=vec3(.00024,.0012,.004)*deep;
	vec3 volume_light=volume(eye,dir,d,facing,grain);
	if(shadow_bodies>0 && sea_quality>.5){
		float cover=occluded_water(dir,d);
		volume_light*=1.-min(.94,cover*1.48);
		scatter*=1.-cover*(.46+.24*facing);
	}
	// In dim light the field of view adapts to the blue-green window.
	float moon=(1.-smoothstep(.082,.43,sea_day))*exp(-.069*max(0.,camDepth-11.));
	float into_light=pow(facing,7.);
	scatter+=moon*vec3(.00027,.008,.025)*(.41+.64*up+.97*into_light);
	volume_light*=1.+moon*1.47;
	scene*=mix(vec3(1.),vec3(.78,1.16,1.71),moon*(1.-sea_lamp*.91));
	vec3 color=scene*transmission+scatter*(1.-transmission)+volume_light;
	float lamp_mask=dot(dir,-INV_VIEW_MATRIX[2].xyz);
	color+=vec3(.024,.059,.084)*sea_lamp*(.13+.66*smoothstep(.64,1.,lamp_mask)+.21*smoothstep(.869,1.,lamp_mask))*(1.-exp(-min(31.,d)*.066));
	if(pulse_radius>0.){
		float diff=length(eye+dir*d-sonar_center)-pulse_radius;
		color+=vec3(.048,.45,.56)*exp(-abs(diff)*1.12)*(1.-smoothstep(18.,48.,d));
	}
	float luma=dot(color,vec3(.2126,.7152,.0722));
	color=mix(vec3(luma),color,1.065);
	float edge=1.-smoothstep(.09,.54,rad)*.34*vignette;
	color*=exposure*edge;
	color+=.0035*(grain-.5)*sqrt(max(color,vec3(.015)));
	ALBEDO=max(color,vec3(0.));
}
