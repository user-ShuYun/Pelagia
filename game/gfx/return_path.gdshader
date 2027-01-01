shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,depth_test_disabled,fog_disabled,shadows_disabled;
global uniform float sea_day;
global uniform float sea_dusk;
global uniform float sea_kelp;
uniform sampler2D reflected_scene : hint_screen_texture, repeat_disable,filter_linear;
uniform sampler2D reflected_depth : hint_depth_texture, repeat_disable,filter_nearest;

void vertex(){
	POSITION=vec4(VERTEX.xy,1.,1.);
}

void fragment(){
	// Beer-Lambert extinction along the return segment. The player-to-
	// interface path is integrated separately in the primary camera.
	float depth=textureLod(reflected_depth,SCREEN_UV,0.).r;
	vec4 clip=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,depth,1.);
	vec3 ray=clip.xyz/max(.000001,clip.w);
	vec3 dir=normalize((INV_VIEW_MATRIX*vec4(ray,.0)).xyz);
	float overhead=CAMERA_POSITION_WORLD.y/max(.03,-dir.y);
	float path=clamp(length(ray)-overhead,.0,55.);
	float edge=smoothstep(22.,34.8,length(ray));
	vec3 sigma=mix(vec3(.16,.094,.078),vec3(.186,.118,.112),sea_kelp);
	vec3 atten=(1.-edge)*exp(-sigma*path);
	vec3 color=textureLod(reflected_scene,SCREEN_UV,.0).rgb;
	vec3 scatter=mix(vec3(.002,.033,.081),vec3(.008,.098,.213),smoothstep(-1.0,.08,dir.y));
	scatter=mix(scatter,scatter*vec3(1.43,1.10,.61),sea_kelp);
	scatter*=mix(vec3(1.),vec3(1.53,.83,.75),sea_dusk);
	scatter*=sea_day;
	scatter+=vec3(.0002,.0021,.006)*(1.-sea_day);
	vec3 light=color*atten+scatter*(1.-atten);
	// Very small hot caustic pixels should not strobe at high curvature.
	ALBEDO=light/(vec3(1.)+light*.22);
}
