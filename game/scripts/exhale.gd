extends MultiMeshInstance3D
## Tiny air pockets leave each side of the regulator. Place them in world
## space once, so a turn or a fast swim leaves the bubbles behind the diver.
const MAXIMUM=104
var water
var camera
var random=RandomNumberGenerator.new()
var launched=-50.
var next_air=0.
var cursor=0
var side=1.
var active=false
func setup(ocean):
	water=ocean
	camera=ocean.camera
	random.seed=8678131
	var plane=QuadMesh.new()
	plane.size=Vector2(2.,2.)
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.mesh=plane
	mm.instance_count=MAXIMUM
	for i in MAXIMUM:
		mm.set_instance_transform(i,Transform3D.IDENTITY)
		mm.set_instance_custom_data(i,Color(-50.,0.,0.,0.))
	multimesh=mm
	extra_cull_margin=9.
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override=water.material("air")
	material_override.render_priority=47
	visible=false
func begin():
	launched=water.clock
	next_air=launched
	side=-1. if random.randf()<.5 else 1.
	active=true
func reset_air():
	launched=-50.
	active=false
	visible=false
	for i in MAXIMUM:multimesh.set_instance_custom_data(i,Color(-50.,0.,0.,0.))
func advance(allow:bool):
	var t=water.clock
	if not active:return
	if t-launched>6.3 or t<launched:
		reset_air()
		return
	visible=allow
	if t-launched>1.81:return
	while next_air<=t:
		next_air+=random.randf_range(.028,.078)
		var dir=side if random.randf()<.75 else -side
		var scale=random.randf()
		var w=random.randf()
		var local=Vector3(dir*(.185+w*.141),-.286+.037*w,-.266-.104*random.randf())
		var p=camera.global_transform*local
		var radius=.0023+pow(scale,2.71)*.0093
		multimesh.set_instance_transform(cursor,Transform3D(Basis(),p))
		multimesh.set_instance_custom_data(cursor,Color(t,radius,random.randf(),random.randf()))
		cursor=(cursor+1)%MAXIMUM
