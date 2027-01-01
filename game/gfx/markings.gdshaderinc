// Pigment is evaluated in the undeformed animal coordinates. The pattern
// remains attached to the skin as the body flexes. Units = total body length.
vec2 reefhash(vec2 q) {
	vec3 p=fract(q.xyx*vec3(.1031,.1030,.0973));
	p+=dot(p,p.yzx+33.33);
	return fract((p.xx+p.yz)*p.zy);
}
float flecks(vec2 grid,float chance,float radius,float offset){
	vec2 cell=floor(grid);
	vec2 f=fract(grid)-.5;
	vec2 h=reefhash(cell+offset);
	vec2 c=(h-.5)*.48;
	float r=length(f-c);
	float blur=clamp(length(fwidth(grid))*.51,.012,.193);
	float point=1.-smoothstep(radius-blur,radius+blur,r);
	return point*step(1.-chance,h.x);
}
vec3 shark_pattern(int id,float group,vec3 p,vec2 uv,float height,vec4 random_detail,float individuality){
	float u=.5-p.x;
	float y=p.y;
	float z=abs(p.z);
	float s=random_detail.g;
	float sand=random_detail.a;
	float back=smoothstep(.18,.64,height);
	float side=1.-smoothstep(.28,.85,abs(height-.49)*2.);
	vec3 top=vec3(.097,.141,.15);
	vec3 flanks=vec3(.363,.389,.369);
	vec3 bottom=vec3(.829,.839,.77);
	float waviness=.019*sin(113.*p.x)+.052*(s-.5)+.083*sin(21.*p.x);
	float line=.336+waviness*.4;
	float softness=.17;
	float middle=.52+.21*height;
	if(id==1){
		top=vec3(.024,.075,.105);
		flanks=vec3(.067,.123,.147);
		line=.215+waviness*.33;
		softness=.065;
	}
	if(id==2){
		top=vec3(.128,.156,.161);
		flanks=vec3(.318,.345,.35);
		if(u<.113)height=clamp(.5+(p.y-.01)*31.,0.,1.);
	}
	if(id==3){
		top=vec3(.073,.108,.149);
		flanks=vec3(.249,.301,.318);
		line=.415+waviness*.76+.042*(sand-.5);
		softness=.026;
	}
	if(id==4){
		top=vec3(.13,.164,.159);
		flanks=vec3(.41,.427,.39);
	}
	if(id==5){
		top=vec3(.011,.061,.143);
		flanks=vec3(.097,.237,.377);
		bottom=vec3(.715,.821,.849);
		line=.42+waviness*.35;
		softness=.071;
	}
	if(id==6){top=vec3(.138,.146,.126);flanks=vec3(.324,.384,.362);}
	if(id==7){top=vec3(.144,.144,.103);flanks=vec3(.369,.35,.241);}
	if(id==8){top=vec3(.145,.134,.083);flanks=vec3(.367,.342,.189);}
	if(id==9){top=vec3(.096,.124,.14);flanks=vec3(.286,.31,.319);}
	if(id==10){top=vec3(.011,.046,.078);flanks=vec3(.061,.141,.243);softness=.059;line=.42;}
	if(id==11){top=vec3(.149,.175,.17);flanks=vec3(.288,.317,.312);}
	if(id==12){top=vec3(.55,.383,.166);flanks=vec3(.678,.581,.348);line=.213;}
	if(id==13){top=vec3(.251,.164,.084);flanks=vec3(.409,.329,.193);line=.25;}
	float dorsal=smoothstep(.38,.96,height);
	vec3 pigment=mix(flanks,top,dorsal);
	if(group>0.){
		pigment=mix(flanks,top,.51+.37*uv.y);
		if(group==4. || group==3.)height=.43;
		if(group==2.)height=.8;
	}
	if(id==1){
		// Interrupted pale cross bars and white spot constellations
		float strips=u*17.2+.073*sin(u*49.)+sand*.18+height*.04;
		float ridge=abs(fract(strips)-.5);
		float v=uv.y*39.;
		if(group>0.)v=(y+z*.77)*51.1+4.2;
		vec2 cell=vec2(u*49.6,v)+vec2(.28*sin(v*.51)+individuality,.184*sin(u*29.+individuality*6.));
		float spots=flecks(cell,.83,.18,2.);
		spots+=.54*flecks(cell*1.51+.277,.43,.128,4.);
		float lines=(1.-smoothstep(.021,.087,ridge))*(.33+.76*random_detail.b);
		float spine=1.-smoothstep(.011,.078,abs(fract(v*.251)-.5));
		pigment=mix(pigment,vec3(.651,.743,.69),clamp(.69*spots+.171*lines+.073*spine,0.,.93));
	}
	if(id==4){
		float coord=u*19.+sin(12.*y+u*16.)*.235+random_detail.b*.191;
		float v=abs(fract(coord)-.5);
		float a=smoothstep(.25,.84,height+.26*sin(61.*u)+s*.18);
		float bars=(1.-smoothstep(.052,.27,v))*a;
		float dots=flecks(vec2(u*37.,uv.y*19.),.46,.17,.37);
		pigment*=1.-(.56*bars+.26*dots)*smoothstep(.08,.23,u);
	}
	if(id==12){
		vec2 patch=vec2(u*27.,uv.y*14.);
		if(group>.1)patch.y=(z+y)*26.;
		float mac=flecks(patch,.69,.147,.5)+.7*flecks(patch*1.22+.5,.56,.11,1.);
		pigment=mix(pigment,vec3(.012,.009,.007),min(1.,mac));
	}
	if(id==13)pigment*=1.-.29*flecks(vec2(u*66.,uv.y*41.),.49,.117,.33);
	vec3 col=mix(bottom,pigment,smoothstep(line-softness,line+softness,height));
	if(group==2. || group==1. || group==4.){
		float tip=smoothstep(.774,.911,uv.y+s*.128);
		if(group==2.)tip+=1.-smoothstep(.12,.32,uv.y);
		if(id==6 || id==11)col=mix(col,vec3(.79,.83,.785),min(tip,1.));
		if(id==7){
			col=mix(col,vec3(.71,.65,.54),smoothstep(.65,.739,uv.y));
			col=mix(col,vec3(.009,.01,.014),min(tip,1.));
		}
		if(id==9 || id==3 || id==5)col*=1.-.34*min(1.,tip);
		if(id==9 && group==2.)col*=1.-.71*smoothstep(.71,.95,uv.x);
	}
	return col*(.84+.25*s+.13*random_detail.a);
}
vec3 ray_pattern(int id,float group,vec3 p,vec2 uv,float height,vec4 f,float variation){
	float z=abs(p.z);
	vec2 grid=vec2(p.x,z)*28.;
	float dark_spots=flecks(grid,.286,.191,variation);
	vec3 top=vec3(.009,.015,.024);
	vec3 bottom=vec3(.811,.861,.781);
	if(id==16 || id==19){
		float wing=.4-smoothstep(.18,.73,z)*.373-z*.086;
		float shore=smoothstep(wing-.141,wing-.011,p.x+(f.r-.5)*.06);
		float inner=1.-smoothstep(.241,.388,z+(f.b-.49)*.055);
		float gap=smoothstep(.009,.074,z-.4*(.34-p.x)+(f.r-.5)*.06);
		if(id==19)gap=smoothstep(.013,.046,z-.129*max(.0,sin(p.x*10.)));
		float triangles=inner*gap*shore;
		top=mix(top,vec3(.588,.616,.522),triangles*.97);
		top+=vec3(.067,.075,.081)*smoothstep(.2,.82,z)*(.24+.6*f.b);
		float bands=smoothstep(.5,.674,z+.22*(.25-p.x)+.097*f.g);
		bands+=1.-smoothstep(.007,.091,p.x+.032+.02*f.r);
		bands+=smoothstep(.316,.36,p.x)*smoothstep(.04,.14,z);
		vec2 spots=vec2(p.x*28.,p.z*24.);
		bottom=mix(bottom,vec3(.013,.033,.046),min(1.,bands+dark_spots*(1.-smoothstep(.155,.245,p.x))+.84*flecks(spots,.12,.14,variation+.5)));
	}else if(id==17){
		float spots=flecks(grid*1.29,.91,.162,.14)+.39*flecks(grid*1.87,.35,.102,0.);
		top=mix(vec3(.035,.057,.075),vec3(.783,.789,.754),min(spots,1.));
	}else if(id==18){
		float spots=flecks(grid,.54,.244,.31);
		top=mix(vec3(.504,.353,.121)*(.82+.36*f.r),vec3(.037,.397,1.),spots);
	}
	if(group==1. || group==3.)return mix(top,bottom,.17);
	return mix(bottom,top,smoothstep(.38,.56,height));
}
#include "cetacea.gdshaderinc"
#include "tortoiseshell.gdshaderinc"
vec3 anatomy_color(int id,float group,vec3 p,vec2 uv,float h,float individuality){
	vec2 projection=p.xy+p.z*vec2(.67,1.14);
	vec4 noise0=texture(ocean_noise,projection*7.3+individuality*.23);
	if(group==5.)return vec3(.039,.024,.021);
	if(group==6.)return vec3(.0019,.0031,.0048);
	if(group==8.)return mix(vec3(.074,.091,.096),vec3(.532,.523,.424),h);
	if(group==9.)return vec3(.018,.003,.004);
	if(group==10.)return mix(vec3(.026,.024,.017),vec3(.46,.276,.082),h);
	if(group==11.)return vec3(.894,.888,.739);
	if(group==12.)return mix(vec3(.069,.096,.115),vec3(.304,.333,.287),h);
	if(id>=30 && id<40)return turtle_armor(id,group,p,uv,h,noise0,individuality);
	if(id>=20 && id<30)return cetacean_pattern(id,group,p,uv,h,noise0,individuality);
	if(id>=16 && id<20)return ray_pattern(id,group,p,uv,h,noise0,individuality);
	return shark_pattern(id,group,p,uv,h,noise0,individuality);
}

