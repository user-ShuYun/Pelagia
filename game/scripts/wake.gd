extends MultiMeshInstance3D
## Position events originate at individual tails. The shader only handles
## the residual advection and the light curve after an organism is excited.
const COUNT=2580
var sea
var fauna
var cursor=0
var rng=RandomNumberGenerator.new()
var sample_time=-9.
var off_time=-9.
var next_splash=0.
var initialised=false
var sparks=0

func setup(water,creatures):
	sea=water
	fauna=creatures
	rng.seed=794543
	var face=QuadMesh.new()
	face.size=Vector2(2.,2.)
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	mm.mesh=face
	mm.instance_count=COUNT
	multimesh=mm
	cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	material_override=sea.material("bioluminescence")
	material_override.render_priority=46
	visible=false
	initialised=true
	calm()

func calm():
	if not initialised:return
	sample_time=-9.
	off_time=-9.
	cursor=0
	visible=false
	for j in COUNT:multimesh.set_instance_custom_data(j,Color(-8.,1.,0.,.1))

func flash(where:Vector3,r:float,strength:float):
	var s=Vector3(rng.randfn(),rng.randfn(),rng.randfn())*r
	multimesh.set_instance_transform(cursor,Transform3D(Basis(),where+s))
	multimesh.set_instance_custom_data(cursor,Color(sea.clock,rng.randf_range(.41,1.59),strength,rng.randf()))
	cursor=(cursor+1)%COUNT
	sparks+=1

func advance(velocity:Vector3):
	var t:float=sea.clock
	if t-sample_time<.042 and t>=sample_time:return
	sample_time=t
	var cam:Camera3D=sea.camera
	var eye=cam.global_position
	if (sea.day>.28 and eye.y> -42.) or sea.quality<1:
		visible=false
		return
	var moving=velocity.length()
	var budget=93 if sea.quality==2 else 59
	var emitted=0
	if moving>.77:
		var left=cam.global_basis.x
		var front=-cam.global_basis.z
		var speed_ratio=minf(1.,moving*.25)
		for j in int(9.*speed_ratio)+1:
			var off=rng.randf_range(-1.23,1.23)
			var turbulence=eye+front*rng.randf_range(.72,1.73)+left*off+Vector3.UP*rng.randf_range(-.81,.47)
			flash(turbulence,.054,.16)
			emitted+=1
	var groups=fauna.nearby
	for j in groups.size():
		if emitted>=budget:break
		var s=groups[(j+int(t*32.))%groups.size()]
		if s.length<.118 or s.kind in ["garden","upright","drift","octopus"]:continue
		if s.closeness>16.+s.length*.72 or s.speed<.116:continue
		var power=clampf(s.length*.63,.21,1.71)
		var loops=mini(s.count,7 if s.vortex else 4)
		for k in loops:
			if emitted>=budget:break
			if rng.randf()>minf(1.,.153+.64*power+s.speed*.266):continue
			var fish=s.group[(k+int(t*61.))%s.count]
			var tail=fish.p-fish.head*s.length*.412
			var side=fish.head.cross(Vector3.UP)
			tail+=side*(.106*s.length*sin(t*fauna.records[s.key].freq*TAU+fish.seed*TAU))
			if tail.distance_squared_to(eye)>20.*20.:continue
			var width=clampf(s.length*.067,.016,.48)
			for item in (1+rng.randi_range(0,int(5.21*power))):
				flash(tail,width,power)
				emitted+=1
	if emitted>0:off_time=t+1.81
	visible=off_time>t
