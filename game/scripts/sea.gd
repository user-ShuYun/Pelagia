extends Node3D
## Coordinates lighting, waves, post-processing, and the diver's equipment.
var clock = 0.0
var day = 1.0
var dusk = 0.0
var kelp = 0.0
var sun_dir = Vector3(.42,.77,-.61).normalized()
var sun: DirectionalLight3D
var lamp: SpotLight3D
var shell: MeshInstance3D
var mirror_view:SubViewport
var mirror_camera:Camera3D
var mirror_light:Environment
var mirror_enabled=true
var mirror_frame=0
var sea_env: Environment
var camera: Camera3D
var water: ShaderMaterial
var wave: Texture2DArray
var noise: Texture2D
var water_level = 0
var quality = 1
var lamp_mode = 0
var fade_lamp = 0.
var view_exposure=1.0
var solar_tints = [Color(1,.965,.84),Color(1,.71,.44),Color(.38,.665,1.),Color(1,.84,.6)]
var lighting = ["日照","斜阳","月夜","晨曦"]
var active_light=0
var exposure_bias = 1.0
var pulse_start=-60.
var sonar_origin=Vector3.ZERO
var graphics= {}

func material(file:String) -> ShaderMaterial:
	if graphics.has(file):return graphics[file]
	var m=ShaderMaterial.new()
	m.shader=load("res://gfx/"+file+".gdshader")
	m.set_shader_parameter("wavefield",wave)
	m.set_shader_parameter("ocean_noise",noise)
	graphics[file]=m
	return m

func configure(cam:Camera3D):
	camera=cam
	wave=load("res://assets/ocean/breakers.res")
	noise=load("res://assets/ocean/fractal.res")
	var world=WorldEnvironment.new()
	sea_env=Environment.new()
	var env=sea_env
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color(.006,.08,.15)
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_sky_contribution=0.
	env.ambient_light_color=Color(.47,.78,.92)
	env.ambient_light_energy=.48
	env.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode=Environment.TONE_MAPPER_ACES
	env.tonemap_white=4.
	env.tonemap_exposure=1.02
	env.glow_enabled=true
	env.glow_intensity=.40
	env.glow_strength=1.
	env.glow_bloom=.045
	env.glow_hdr_threshold=.91
	env.glow_hdr_scale=1.12
	env.glow_blend_mode=Environment.GLOW_BLEND_MODE_ADDITIVE
	env.ssao_enabled=true
	env.ssao_radius=1.5
	env.ssao_intensity=3.6
	env.ssao_power=1.55
	env.ssao_detail=.76
	env.ssao_horizon=.06
	env.ssao_sharpness=.96
	env.ssao_ao_channel_affect=.18
	env.ssao_light_affect=.26
	world.environment=env
	add_child(world)
	sun=DirectionalLight3D.new()
	sun.name="Sun"
	sun.light_color=solar_tints[0]
	sun.light_energy=2.9
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=61.
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	sun.directional_shadow_blend_splits=true
	sun.directional_shadow_split_1=.10
	sun.directional_shadow_split_2=.25
	sun.directional_shadow_split_3=.53
	sun.shadow_bias=.025
	sun.shadow_normal_bias=1.08
	sun.shadow_blur=1.0
	add_child(sun)
	sun.look_at(-sun_dir,Vector3.UP)
	lamp=SpotLight3D.new()
	lamp.spot_angle=49.
	lamp.spot_angle_attenuation=1.44
	lamp.spot_range=33.
	lamp.spot_attenuation=.53
	lamp.light_color=Color("eaf9ff")
	lamp.light_energy=0
	lamp.position=Vector3(.19,-.12,.14)
	lamp.rotation_degrees=Vector3(.3,1.4,0.)
	lamp.shadow_enabled=true
	lamp.shadow_bias=.036
	camera.add_child(lamp)
	shell=MeshInstance3D.new()
	shell.name="Air-water interface"
	var grid=PlaneMesh.new()
	grid.size=Vector2(304,304)
	grid.subdivide_width=184
	grid.subdivide_depth=184
	shell.mesh=grid
	shell.layers=2
	shell.material_override=material("surface")
	shell.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shell.extra_cull_margin=2.
	add_child(shell)
	var quad=MeshInstance3D.new()
	var screen=QuadMesh.new()
	screen.size=Vector2(2.,2.)
	quad.mesh=screen
	quad.layers=2
	quad.extra_cull_margin=2048.
	quad.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	quad.name="Water volume"
	water=material("water")
	water.render_priority=30
	quad.material_override=water
	camera.add_child(quad)
	setup_reflection()
	tune(quality)
	get_viewport().size_changed.connect(scale_render)
	update_ocean(0.,true)

# The auxiliary camera shares geometry with the player but cannot see either
# of the two water passes. Render a wider frustum for waved reflection rays.
func setup_reflection():
	mirror_view=SubViewport.new()
	mirror_view.name="Reflection"
	mirror_view.render_target_update_mode=SubViewport.UPDATE_DISABLED
	mirror_view.size=Vector2i(832,468)
	mirror_view.mesh_lod_threshold=5.1
	mirror_view.positional_shadow_atlas_size=0
	mirror_view.use_hdr_2d=true
	mirror_view.gui_disable_input=true
	add_child(mirror_view)
	mirror_camera=Camera3D.new()
	mirror_camera.name="Reflected eye"
	mirror_camera.cull_mask=5
	camera.cull_mask=camera.cull_mask & ~4
	mirror_camera.near=.10
	mirror_camera.far=35.
	mirror_light=Environment.new()
	mirror_light.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	mirror_light.ambient_light_sky_contribution=0.
	mirror_light.reflected_light_source=Environment.REFLECTION_SOURCE_DISABLED
	mirror_light.background_mode=Environment.BG_COLOR
	mirror_light.tonemap_mode=Environment.TONE_MAPPER_LINEAR
	mirror_light.fog_enabled=false
	mirror_camera.environment=mirror_light
	mirror_view.add_child(mirror_camera)
	mirror_camera.current=true
	var pass_mesh=MeshInstance3D.new()
	pass_mesh.layers=4
	pass_mesh.name="Water return path"
	pass_mesh.mesh=QuadMesh.new()
	pass_mesh.mesh.size=Vector2(2.,2.)
	pass_mesh.extra_cull_margin=2048.
	pass_mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var pass_material=ShaderMaterial.new()
	pass_material.shader=preload("res://gfx/return_path.gdshader")
	pass_material.render_priority=30
	pass_mesh.material_override=pass_material
	mirror_camera.add_child(pass_mesh)
	shell.material_override.set_shader_parameter("reflected_world",mirror_view.get_texture())

func update_reflection(depth:float):
	var alpha=0.
	if mirror_enabled and quality>0:
		var tilt=-camera.global_basis.z.y
		var depth_limit=9.65 if quality>1 else 5.36
		alpha=(1.-smoothstep(.53*depth_limit,depth_limit,depth))*smoothstep(-.39,.014,tilt)
	shell.material_override.set_shader_parameter("mirror_weight",alpha)
	if alpha<=.001:
		mirror_view.render_target_update_mode=SubViewport.UPDATE_DISABLED
		return
	var reflect_y=Vector3(1.,-1.,1.)
	var b=camera.global_basis
	var orientation=Basis(b.x*reflect_y,-b.y*reflect_y,b.z*reflect_y)
	var mirrored_eye=camera.global_position*reflect_y
	mirror_camera.global_transform=Transform3D(orientation,mirrored_eye)
	# Preserve coverage on ultrawide and portrait windows and during zoom.
	var size=Vector2(get_window().size)
	var tan_half=tan(deg_to_rad(camera.fov*.5))
	var padding=maxf(.14,tan_half*.36)
	var coverage=(tan_half+padding)*maxf(1.,(size.x/maxf(1.,size.y))*9./16.)
	coverage=clampf(coverage,.211,3.1)
	mirror_camera.fov=rad_to_deg(2.*atan(coverage))
	mirror_light.ambient_light_color=sea_env.ambient_light_color
	mirror_light.ambient_light_energy=sea_env.ambient_light_energy
	mirror_light.background_color=Color(.016,.088,.201)
	mirror_light.background_energy_multiplier=day
	var scale=Vector2(.5625,1.)/coverage
	shell.material_override.set_shader_parameter("mirror_projection",scale)
	mirror_view.render_target_update_mode=SubViewport.UPDATE_ONCE
	mirror_frame+=1

func scale_render():
	var vp=get_viewport()
	var target=[1216.,2016.,2784.][quality]
	var window_pixels=Vector2(get_window().size)
	var span=sqrt(maxf(1.,window_pixels.x*window_pixels.y*1.77778))
	var ratio=clampf(target/span,[.62,.85,1.][quality],[.89,1.28,1.63][quality])
	vp.scaling_3d_scale=1. if absf(ratio-1.)<.048 else ratio

func tune(idx):
	quality=int(idx)
	mirror_view.size=Vector2i(896,504) if quality>1 else Vector2i(544,306)
	var vp=get_viewport()
	vp.use_taa=false
	vp.msaa_3d=Viewport.MSAA_DISABLED
	vp.screen_space_aa=Viewport.SCREEN_SPACE_AA_FXAA if quality==0 else Viewport.SCREEN_SPACE_AA_SMAA
	scale_render()
	vp.mesh_lod_threshold=[2.4,1.35,.92][quality]
	sea_env.ssao_enabled=quality>0
	sea_env.ssil_enabled=quality==2
	sea_env.ssil_radius=2.4
	sea_env.ssil_intensity=1.05
	sun.directional_shadow_max_distance=[38.,58.,75.][quality]
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS if quality==0 else DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
	lamp.shadow_enabled=quality>0
	RenderingServer.global_shader_parameter_set("sea_quality",float(quality))

func change_sun(index:int):
	water_level=index%4

func ping():
	pulse_start=clock
	sonar_origin=camera.global_position
	water.set_shader_parameter("sonar_center",sonar_origin)

func update_ocean(dt,immediate=false):
	clock+=dt
	var eye=camera.global_position
	var h=maxf(0.,-eye.y)
	var a=1.0 if immediate else 1.-exp(-dt*1.56)
	var d=water_level
	var aim=[Vector3(.42,.77,-.61), Vector3(.70,.688,-.30),Vector3(-.32,.76,-.55),Vector3(-.46,.7,-.56)][d]
	sun_dir=sun_dir.lerp(aim.normalized(),a).normalized()
	var forest=smoothstep(72.,124.,-eye.x)*(1.-smoothstep(178.,268.,absf(eye.x)))*(1.-smoothstep(85.,158.,absf(eye.z-35.)))
	kelp=lerpf(kelp,forest,a)
	day=lerpf(day,[1.,.66,.078,.81][d],a)
	dusk=lerpf(dusk,[0.,1.,0.,.52][d],a)
	sun.light_color=sun.light_color.lerp(solar_tints[d],a)
	sun.light_energy=2.22*day
	sun.look_at(-sun_dir,Vector3.UP)
	sun.visible=h<96.
	shell.position=Vector3(round(eye.x/20.)*20,0.,round(eye.z/20.)*20)
	shell.visible=h<102.
	var natural_light=day*exp(-max(0.,h-7.)*.062)
	sea_env.ambient_light_energy=.014+natural_light*.55
	sea_env.ambient_light_color=Color(.48,.765,.92).lerp(Color(.14,.48,.84),smoothstep(4.,50.,h)).lerp(Color(.53,.82,.75),kelp*.72)
	update_reflection(h)
	var auto=smoothstep(19.,47.,h)
	var beam=[maxf(auto,.57*(1.-smoothstep(.08,.25,day))),1.,0.][lamp_mode]
	fade_lamp=lerpf(fade_lamp,beam,1. if immediate else 1.-exp(-dt*6.))
	lamp.visible=fade_lamp>.005
	lamp.light_energy=fade_lamp*3.2
	var life=maxf(1.-smoothstep(.02,.34,day),smoothstep(25.,80.,h))
	RenderingServer.global_shader_parameter_set("tidal_time",clock)
	RenderingServer.global_shader_parameter_set("sea_sun",sun_dir)
	RenderingServer.global_shader_parameter_set("sea_day",day)
	RenderingServer.global_shader_parameter_set("sea_dusk",dusk)
	RenderingServer.global_shader_parameter_set("sea_kelp",kelp)
	RenderingServer.global_shader_parameter_set("sea_lamp",fade_lamp)
	RenderingServer.global_shader_parameter_set("sea_bloomlife",life)
	RenderingServer.global_shader_parameter_set("sea_spectrum",Vector3(sun.light_color.r,sun.light_color.g,sun.light_color.b))
	var pelagic=smoothstep(241.,372.,-eye.z)*(1.-smoothstep(33.,71.,h))
	var clearwater=maxf(pelagic,1.-smoothstep(39.,95.,Vector2(eye.x+18.,eye.z+116.).length()))
	water.set_shader_parameter("clarity",1.-.408*clearwater)
	water.set_shader_parameter("shaft_amount",1.-.175*clearwater)
	water.set_shader_parameter("exposure",view_exposure*exposure_bias)
	water.set_shader_parameter("pulse_radius",(clock-pulse_start)*12. if clock-pulse_start<4. else -1.)

