shader_type spatial;
render_mode cull_disabled,fog_disabled;
#include "ocean.gdshaderinc"
uniform sampler2D biology : repeat_enable,filter_linear_mipmap_anisotropic;
uniform sampler2D fish_tex : source_color,repeat_disable,filter_linear_mipmap_anisotropic;
uniform vec4 motion=vec4(1.6,.7,.95,0.);
uniform float photophores=0.;
uniform float model_length=1.;
uniform int skin=0;
uniform bool showcase=false;
uniform bool bait=false;
uniform bool ember_edge=false;
uniform int shoal_kind=0;
uniform vec3 grade=vec3(1.);
uniform float rim_boost=1.;
varying vec3 wp;
varying vec3 incident;
varying vec3 local;
varying float group_id;
varying float hue;
varying float freckle;

#include "markings.gdshaderinc"
vec2 rotate(vec2 v,float a){
	float c=cos(a),s=sin(a);
	return vec2(c*v.x-s*v.y,s*v.x+c*v.y);
}
void vertex(){
	vec3 p=VERTEX;
	vec3 n=NORMAL;
	local=p;
	float u=clamp(.5-p.x,0.,1.);
	float seed=INSTANCE_CUSTOM.x;
	float beat=INSTANCE_CUSTOM.y;
	float flex=INSTANCE_CUSTOM.z;
	hue=INSTANCE_CUSTOM.w;
	float id=floor(COLOR.r*16.+.47);
	group_id=id;
	freckle=COLOR.a;
	float speed=motion.x;
	float t=showcase?TIME:tidal_time;
	float phase=t*speed*TAU*(.91+.18*seed)+TAU*seed;
	float amp=motion.y*(showcase?.74:beat);
	float style=motion.w;
	vec3 pivot=vec3(UV2.x,COLOR.b-.5,UV2.y);
	if(id==4. && style!=6. && style!=8. && style!=2. && style!=7.){
		float zsign=sign(p.z);
		float a=sin(phase*1.43+COLOR.g*.71);
		float prop=COLOR.g;
		vec3 fin=p-pivot;
		float twist=zsign*(.22+a*.19)*prop;
		fin.xz=rotate(fin.xz,-twist);
		fin.yz=rotate(fin.yz,.26*zsign*a*prop);
		p=pivot+fin;
		n.xz=rotate(n.xz,-twist);
		n.yz=rotate(n.yz,.26*zsign*a*prop);
	} else if(id==1. && style<4.){
		p.z+=sin(phase*1.75-u*13.)*.085*abs(p.y)*amp;
	}
	if(style==3.) {
		// Rays drive their tips in a travelling wave, with the shoulders leading.
		float wing=abs(p.z);
		float delay=wing*2.42-u*2.46;
		float span=skin==17?.404:(skin==18?.237:.76);
		float theta=sin(phase-delay)*.62*smoothstep(.041,span,wing);
		p.yz=rotate(p.yz,theta*sign(p.z));
		n.yz=rotate(n.yz,theta*sign(p.z)*1.54);
		p.y+=sin(phase-u*3.)*.019;
		p.z+=sin(phase-u*4.)*.048*u*u;
	} else if(style==4.) {
		// Flatfish and rays keep their pigmented surface facing upward.
		p.y+=sin(phase-u*6.8)*(.008+.033*abs(p.z)+.044*pow(u,4.));
	} else if(style==5.) {
		p.x+=sin(phase+p.y*4.)*p.y*.086;
		p.z+=.023*sin(phase*1.56-p.y*8.);
	} else if(style==6.) {
		float h=1.-u;
		p.z+=.11*sin(phase*.36+h*2.)*h*h;
		p.y+=max(0.,.10*sin(phase*.35))*h*h*h;
	} else if(style==7.) {
		float a=.013+.224*u*u*u;
		float f=phase-u*5.4;
		p.y+=a*sin(f)*amp;
		n.xy=rotate(n.xy,(a*cos(f)*5.4-.64*u*u*sin(f))*amp);
		p.z+=flex*u*u*.11;
		if(id==4.)p.y+=.048*sin(phase*.63)*COLOR.g;
	} else if(style==8.) {
		if(id==4.){
			vec3 flipper=p-pivot;
			float wing=sign(p.z);
			float theta=wing*(.16+.77*sin(phase-u*.9));
			flipper.yz=rotate(flipper.yz,theta);
			flipper.xz=rotate(flipper.xz,wing*.58*cos(phase));
			p=pivot+flipper;
			n.yz=rotate(n.yz,theta);
			n.xz=rotate(n.xz,wing*.58*cos(phase));
		}
		p.y+=.014*sin(phase-.4);
	} else {
		// Centreline wave with a local tangent correction to skin normals.
		float f=phase-u*TAU/motion.z;
		float a=(.012-.050*u+.17*u*u)*amp;
		float da=(-.05+.34*u)*amp;
		if(style==1.){a=(.051+.036*u)*amp;da=.036*amp;}
		if(style==2.){
			a=(.008-.036*u+.171*u*u)*amp;
			da=(-.036+.342*u)*amp;
			if(id==4.){
				float roll=sign(p.z)*(.12*sin(phase-u*2.));
				p.yz=pivot.yz+rotate(p.yz-pivot.yz,roll);
				n.yz=rotate(n.yz,roll);
			}
		}
		if(style==9.){a=(.009+.024*u*u)*amp;da=.048*u*amp;}
		float z=a*sin(f)+flex*.22*(u*u-.1);
		float slope=a*cos(f)*TAU/motion.z-da*sin(f)-flex*.44*u;
		vec2 side=rotate(vec2(0.,p.z),atan(slope));
		p.z=z+side.y;
		p.x+=side.x+min(a*.32,.054)*sin(f)*sin(f)*u;
		n.xz=rotate(n.xz,atan(slope));
		float gill=exp(-pow(abs(u-.245)*25.,2.))*sin(phase*.81)*.0022;
		p.z+=gill*sign(p.z);
	}
	VERTEX=p;
	NORMAL=normalize(n);
	wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}
void fragment(){
	vec4 tex=vec4(1.);
	if(bait){
		float top=smoothstep(-.004,.039,local.y);
		float pupil=length(local.xy-vec2(.389,.014))*(shoal_kind==2?36.:49.);
		vec3 silver=mix(vec3(.779,.893,.963),vec3(.021,.097,.136),top);
		if(shoal_kind==1)silver=mix(silver,vec3(.483,.521,.465),top*.31);
		if(shoal_kind==0){
			float spot=length(vec2(fract(local.x*15.)-.5,(local.y-.014)*15.));
			if(local.x>-.281&&local.x<.262)silver*=.31+.69*smoothstep(.086,.139,spot);
		}
		silver+=vec3(.386,.449,.531)*exp(-abs(local.y+.002)*312.);
		silver=mix(vec3(.008,.018,.031),silver,smoothstep(.61,.72,pupil));
		silver+=vec3(.69,.582,.287)*exp(-abs(pupil-.83)*11.);
		if(group_id>.5)silver=vec3(.297,.401,.448);
		tex=vec4(silver,1.);
	}else if(skin==50) {
		vec3 pigment=texture(fish_tex,UV).rgb;
		float g=group_id;
		if(g==5.)pigment*=.22;
		if(g==6.)pigment=vec3(.004,.006,.011);
		if(g==7.)pigment=mix(pigment,vec3(.84,.81,.54),.49);
		if(g==8.)pigment=pigment*.912+vec3(.031,.011,.006);
		if(g==9.)pigment=vec3(.028,.011,.009);
		if(g==10.)pigment=mix(pigment,freckle<.4?vec3(.66,.024,.008):vec3(.73,.499,.134),.52);
		if(g==11.)pigment=vec3(.91,.99,1.);
		if(g==13.)pigment=pigment*.87+vec3(.021,.027,.032);
		if(g>=1.&&g<=4.){
			float count=g==1.?31.:(g==2.?23.:14.);
			float phase=freckle*count;
			float screen=1.-smoothstep(.19,.81,fwidth(phase));
			float rays=.77+.39*pow(.5+.5*cos(phase*TAU),2.);
			float edge=smoothstep(.91,.984,COLOR.g);
			pigment*=mix(1.,rays,screen*(.51+.49*COLOR.g));
			pigment+=vec3(.035,.054,.056)*(1.-edge)*COLOR.g;
			if(g==4.)pigment=mix(pigment,pigment*vec3(.709,.741,.774)+vec3(.034,.044,.061),COLOR.g);
			pigment*=1.-edge*.23;
		}
		float grade_height=clamp(.79-.43*max(local.y,.0)-.11*max(-local.y,.0),.46,.82);
		float silver=exp(-abs(local.y-.032+.063*local.x)*54.);
		if(g<.5){
			pigment*=grade_height;
			pigment+=vec3(.015,.031,.039)*silver;
		}
		if(g==1.||g==2.||g==13.)pigment*=.784;
		if(ember_edge && (g==1. || g==2. || g==3.)){
			float edge_dist=smoothstep(.858,.918,COLOR.g);
			edge_dist=max(edge_dist,smoothstep(.896,.987,abs(freckle-.5)*2.));
			pigment=mix(pigment,vec3(1.,.143,.013),edge_dist);
		}
		tex=vec4(pigment,1.);
	}else if(skin==0) {
		tex=texture(fish_tex,UV);
		if(tex.a<.235)discard;
	}else{
		tex=vec4(anatomy_color(skin,group_id,local,UV,freckle,hue),1.);
	}
	vec3 n=normalize(NORMAL);
	if (dot(n,VIEW)<0.) n=-n;
	float d=length(VERTEX);
	bool eye=(group_id>5.5 && group_id<6.5);
	// Resolve fine features at their projected scale. A distant, telephoto
	// subject still has a large on-screen footprint.
	float pixels=VIEWPORT_SIZE.y*abs(PROJECTION_MATRIX[1][1])*model_length/max(.025,2.*d);
	float near_fade=smoothstep(52.,258.,pixels);
	if(showcase)near_fade=1.;
	vec3 col=tex.rgb*grade;
	vec2 profile=vec2(local.x*1.26,local.y*1.87-.23*local.x*local.x)+.5;
	profile+=vec2(hue*1.24,.18*hue);
	float bright=texture(biology,profile).b;
	vec3 mottling=texture(ocean_noise,profile*2.).rgb;
	float micro=(skin==0 || skin==50)?bright+.19*mottling.g:.036*bright+.048*mottling.g;
	if(!eye && group_id<.5 && (motion.w<2.1 || motion.w==7.) && near_fade>.03){
		vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);
		vec3 a=cross(dy,n),b=cross(n,dx);
		float mag=dot(a,dx);
		vec3 grad=(a*dFdx(micro)+b*dFdy(micro))*sign(mag)/max(.00000005,abs(mag));
		n=normalize(n-grad*(model_length*.00156)*near_fade);
		col*=.97+near_fade*(bright-.34)*(skin==0?.25:.094);
	}
	float fres=pow(1.-max(dot(n,VIEW),.0),3.25);
	vec3 worldn=normalize((INV_VIEW_MATRIX*vec4(n,0.)).xyz);
	float facing=clamp(dot(worldn,sea_sun),0.,1.);
	float shine=eye?.16:((skin==0 || skin==50)?.44:.56);
	if(group_id>.5 && !eye)shine=.52;
	if(bait)shine=.238;
	vec3 tint=mix(vec3(1.01,.963,.944),vec3(.91,.99,1.096),hue);
	vec3 body=col*tint;
	bool scale_fish=(skin==0 || skin==50) && !bait;
	bool fin=(group_id>.5 && group_id<4.5);
	vec3 nacre=vec3(0.);
	vec3 finlight=vec3(0.);
	if(scale_fish) {
		// Pigment sits under a clear surface. Cool reflection on the shoulder,
		// warm sand bounce below, and low-contrast lateral scales near the lens.
		vec3 worldview=normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz);
		vec3 reflected=reflect(-worldview,worldn);
		float sky=smoothstep(-.35,.91,reflected.y);
		float r=clamp(dot(n,VIEW),.0,1.);
		float lum=dot(body,vec3(.24,.69,.07));
		float cool=.5+.5*sin(5.6*worldn.y+8.4*local.y+1.7*hue-.57*local.x);
		float salt=mix(.94,1.13,mottling.g);
		float side=smoothstep(-.58,.66,worldn.y);
		float scales=mix(1.,.51+bright*1.37,near_fade);
		float shoulder=exp(-abs(worldn.y-.29)*4.5)*(.63+.51*cool);
		float jaw=(1.-smoothstep(-.85,-.41,worldn.y));
		float pigment=clamp(1.-.13*lum,.74,1.);
		if(!eye) {
			body=mix(body,vec3(lum)*vec3(.81,.898,.962),.055)*pigment;
			body*=salt*mix(.59,1.22,side);
			body*=mix(.92,1.03,hue);
			body+=vec3(.014,.025,.032)*jaw*sqrt(lum+.035);
			float lens=pow(1.-r,2.);
			vec3 reflectance=mix(vec3(.56,.72,.59),vec3(.39,.82,1.),cool);
			float varnish=sky*(.54+.71*shoulder)*(.041+.46*lens);
			nacre=reflectance*(varnish+.017*shoulder+.012*jaw)*scales;
			if(group_id<.5){
				float lateral=local.y-(.018+.097*(.18-local.x)*(.18+local.x));
				float band=exp(-abs(lateral)*184.)*smoothstep(-.33,-.04,local.x)*(1.-smoothstep(.22,.29,local.x));
				nacre+=reflectance*(.026*band+.012*shoulder)*scales;
				body*=.96+.054*scales;
			}
			if(fin){
				// The thin fin web passes light even when the body faces away.
				float far_side=max(0.,-dot(worldn,sea_sun));
				float membrane=clamp(.33+.69*COLOR.g,0.,1.);
				float thru=pow(max(0.,dot(-worldview,sea_sun)),2.);
				vec3 sunlit=mix(vec3(.062,.102,.123),sqrt(max(body,vec3(.0))),.58);
				finlight=sunlit*(.067+.172*far_side+.24*thru)*membrane;
				nacre*=.52;
				body*=.875+(.069+bright*.118)*membrane;
			}
		}
	}
	if(skin==50 && group_id==13.){
		n=normalize(n+normalize((VIEW_MATRIX*MODEL_MATRIX*vec4(0.,0.,sign(local.z+.00002),0.)).xyz)*.47);
		body+=vec3(.035,.046,.051);
	}
	float backlight=smoothstep(-.62,.42,worldn.y);
	float sheen=pow(max(0.,dot(reflect(-VIEW,n),normalize((VIEW_MATRIX*vec4(sea_sun,0.)).xyz))),24.);
	vec3 rim=vec3(.079,.25,.31)*fres*(.35+.86*backlight)*rim_boost;
	vec3 sheen_col=vec3(.09,.17,.185)*sheen*(.6+bright);
	if(bait){
		vec3 side=normalize((MODEL_MATRIX*vec4(0.,0.,1.,0.)).xyz);
		vec3 reflected=reflect(-normalize((INV_VIEW_MATRIX*vec4(VIEW,0.)).xyz),side);
		float glint=pow(max(.0,dot(reflected,normalize(sea_sun*vec3(1.,.45,1.)))),8.);
		sheen_col+=vec3(.469,.861,1.03)*(.085+glint*2.51+sheen*1.31);
		body*=.461+.58*pow(1.-abs(dot(side,sea_sun)),3.)+hue*.331;
	}
	if(eye){
		rim*=.25;
		vec2 catchlight=n.xy-vec2(-.32,.38);
		sheen_col+=vec3(1.6,1.78,1.87)*exp(-dot(catchlight,catchlight)*94.);
	}
	if(showcase) {
		ALBEDO=body*(skin==50?.937:1.12);
		EMISSION=body*.062+rim*.36+sheen_col*.32+nacre*.54+finlight*.34;
		if(skin==50 && group_id==13.)EMISSION+=body*.23;
		incident=vec3(1.);
	} else {
		float sun=sea_day*exp(-.050*max(0.,-wp.y-6.));
		float caustic=focus_light(wp,d);
		vec3 spect=spectral_filter(-wp.y);
		float fill=(.111+.095*backlight)*sun;
		ALBEDO=body*(scale_fish?1.037:1.19);
		EMISSION=(rim+sheen_col)*sun+body*(fill*vec3(1.19,1.,.96)+vec3(.005,.007,.011));
		if(scale_fish){
			vec3 diffuse=body*vec3(.94,.96,.98)*fill*(.28+.63*backlight);
			float glint_mask=1.-smoothstep(4.,37.,-wp.y);
			vec3 coat=(nacre+finlight)*(.54+.48*caustic)*glint_mask;
			EMISSION=(coat+diffuse+rim*.61+sheen_col*.53)*sun+body*vec3(.004,.006,.009);
			EMISSION+=nacre*(sea_lamp*.084+.056);
			shine=eye?.22:(fin?.56:.47);
		}
		if(photophores>.0){
			float line=exp(-abs(local.y+.055)*72.)*pow(max(.0,cos(local.x*88.)),4.);
			float glow=photophores*(.045+line*1.4);
			EMISSION+=vec3(.19,.88,1.1)*glow*(.5+tex.b);
		}
		incident=mix(spect,sqrt(spect),.65)*(.27+.80*caustic);
	}
	NORMAL=n;
	ROUGHNESS=shine;
}
#include "lighting.gdshaderinc"
