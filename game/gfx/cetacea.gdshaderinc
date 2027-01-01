vec3 cetacean_pattern(int id,float group,vec3 p,vec2 uv,float height,vec4 grain,float individual){
	float u=.5-p.x;
	float h=height;
	vec3 back=vec3(.047,.079,.106);
	vec3 stomach=vec3(.671,.741,.743);
	float line=.25,blur=.21;
	if(id==20||id==25){
		float patch=grain.a*.12+grain.r*.27+grain.g*.16;
		if(id==20){
			back=vec3(.025,.043,.052)*(.62+patch*1.66);
			line+=.14*max(.0,sin(p.x*21.+1.61))+.14*patch;
		}else{
			back=vec3(.082,.156,.193)*(.41+patch*2.41);
			stomach=vec3(.348,.479,.454);
			line=.366;
		}
		float s=sin(34.*u+grain.b*8.)*.037+sin(93.*u)*.015;
		vec3 base=mix(stomach,back,smoothstep(line-blur,line+blur,h+s));
		if(group==4. || group==2.){
			base=mix(stomach,back,smoothstep(.22,.56,height+.26*grain.b));
			if(id==20 && group==4.)base=mix(base,vec3(.87,.873,.795),smoothstep(.0,.32,uv.y+patch-.26));
			if(id==20 && group==2.)base=mix(base,stomach,.9*(1.-smoothstep(.28,.49,height))*smoothstep(.03,.22,grain.r));
		}
		if(group==1.)base=back;
		float mottles=flecks(vec2(p.x,(p.y+p.z)*1.06)*float(id==25?86:149),.56,.161,.01);
		return base*(.86+.37*grain.a+(.54-.46*h)*mottles);
	}
	if(id==21){
		vec3 midnight=vec3(.006,.009,.012);
		if(group==2.)return mix(stomach,midnight,smoothstep(.11,.34,height));
		if(group==4. || group==1.)return midnight;
		float up=clamp(.32+sin(18.*u)*.046-.26*smoothstep(.28,.43,u),.076,.48);
		float fork=1.-smoothstep(.013,.02,abs(p.y+.036-.41*(.571-u))) ;
		fork*=smoothstep(.43,.51,u)*(1.-smoothstep(.58,.67,u));
		float white=1.-smoothstep(up-.022,up+.011,height);
		white=max(white,fork);
		float patch=length(vec2((u-.207)/.066,(p.y-.028-(u-.21)*.158)/.019));
		white=max(white,1.-smoothstep(.91,1.04,patch));
		float saddle=1.-smoothstep(.89,1.08,length(vec2((u-.57)/.08,(h-.901)/.16)));
		saddle*=smoothstep(.505,.581,u-grain.r*.016);
		return mix(mix(midnight,vec3(.189,.248,.27),saddle),vec3(.899,.903,.868),white);
	}
	vec3 base=mix(vec3(.561,.627,.651),back,smoothstep(.2,.79,height));
	if(id==23){
		float flanks=height+.79*(.36-u);
		float waist=smoothstep(.37,.61,flanks)*smoothstep(.004,.16,u);
		base=mix(base,vec3(.46,.293,.095),waist*.84);
		base=mix(base,vec3(.024,.039,.061),smoothstep(.46,.56,height+min(.06,abs(.42-u))*.86+.32*exp(-pow((u-.436)*12.,2.))));
	}
	if(id==26){
		float band=1.-smoothstep(.017,.102,abs(height-.58-.143*sin(u*12.)));
		base=mix(base,vec3(.741,.764,.762),band*smoothstep(.15,.44,u));
	}
	base=mix(stomach,base,smoothstep(.14,.32,height));
	if(id==24){
		float spot=flecks(vec2(u*76.,uv.y*28.),.66,.147,individual*.11);
		base=mix(base,height<.43?vec3(.074,.107,.121):vec3(.693,.762,.772),spot*.89);
	}
	float tear=abs(p.y+.163*(u-.154)-.016);
	base=mix(base,vec3(.014,.028,.041),.84*(1.-smoothstep(.002,.009,tear))*(1.-smoothstep(.151,.288,u)));
	if(group==1. || group==4.)base=mix(back,vec3(.136,.197,.212),height);
	if(group==2.)base=mix(stomach*.62,back,smoothstep(.23,.34,height));
	return base*(.91+.17*grain.a);
}
