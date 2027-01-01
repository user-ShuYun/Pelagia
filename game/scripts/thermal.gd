extends Node3D
var cones:MeshInstance3D
var vents=PackedVector3Array()
var dimensions=PackedVector2Array()
var bounds=AABB(Vector3(91.,-149.,89.),Vector3(43.,22.,35.))
var waterline
var springs=[]
var centres=PackedVector3Array()
var rng=RandomNumberGenerator.new()
func sprites(mat,count,priority=35):
	var mm=MultiMesh.new()
	mm.transform_format=MultiMesh.TRANSFORM_3D
	mm.use_custom_data=true
	var face=QuadMesh.new()
	face.size=Vector2.ONE*2.
	mm.mesh=face
	mm.instance_count=count
	var cloud=MultiMeshInstance3D.new()
	cloud.multimesh=mm
	mat.render_priority=priority
	cloud.material_override=mat
	cloud.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return cloud
func build(ground):
	waterline=ground.sea
	rng.seed=624157
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://assets/ocean/vents.json"))
	position=Vector3(data.base[0],data.base[1],data.base[2])
	var mat=ground.sea.material("vents")
	mat.set_shader_parameter("rock",load("res://assets/terrain/rock_color.jpg"))
	mat.set_shader_parameter("relief",load("res://assets/terrain/rock_normal.jpg"))
	cones=MeshInstance3D.new()
	cones.mesh=ground.geo("smokers")
	cones.material_override=mat
	cones.lod_bias=1.03
	cones.visibility_range_end=59.
	cones.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(cones)
	for row in data.shells:
		vents.append(Vector3(row[0],row[1],row[2])+position)
		dimensions.append(Vector2(row[3],row[4]))
	var smoke=sprites(waterline.material("plume"),data.plumes.size()*21,35)
	var counter=0
	for q in data.plumes:
		var origin=Transform3D(Basis(),Vector3(q[0],q[1],q[2]))
		for i in 21:
			smoke.multimesh.set_instance_transform(counter,origin)
			smoke.multimesh.set_instance_custom_data(counter,Color(q[3],i/21.+q[6],q[5],rng.randf()))
			counter+=1
	smoke.extra_cull_margin=14.
	smoke.visibility_range_end=51.
	add_child(smoke)
	for row in data.light:
		var light=OmniLight3D.new()
		light.position=Vector3(row[0],row[1]+.28,row[2])
		light.light_color=Color("ff9c53")
		light.omni_range=4.2*row[3]+1.1
		light.omni_attenuation=1.02
		light.light_energy=2.23
		light.distance_fade_enabled=true
		light.distance_fade_begin=24.
		light.distance_fade_length=12.
		add_child(light)
		springs.append(light)
	for centre in [Vector3(-5.,4.,3.),Vector3(5.81,4.,.7),Vector3(.3,8.,-5.2)]:
		var pale=OmniLight3D.new()
		pale.position=centre
		pale.light_color=Color("4bd2e6")
		pale.omni_range=11.
		pale.omni_attenuation=1.17
		pale.light_energy=3.2
		add_child(pale)
	var marine_snow=sprites(waterline.material("motes"),4791,45)
	var mm=marine_snow.multimesh
	for j in mm.instance_count:
		mm.set_instance_transform(j,Transform3D.IDENTITY)
		mm.set_instance_custom_data(j,Color(rng.randf(),rng.randf(),rng.randf(),rng.randf()))
	marine_snow.custom_aabb=AABB(Vector3(-15.,-15.,-15.),Vector3(30.,30.,30.))
	waterline.camera.add_child(marine_snow)
func push(p:Vector3,r:float):
	if not bounds.has_point(p):return p
	for i in vents.size():
		var d=p-vents[i]
		if d.length_squared()>6.25:continue
		var span=dimensions[i]+Vector2.ONE*r
		var offset=Vector3(d.x/span.x,d.y/span.y,d.z/span.x)
		if offset.length_squared()<1.:
			p=vents[i]+offset.normalized()*Vector3(span.x,span.y,span.x)
	return p
func occludes(a:Vector3,b:Vector3):
	if bounds.intersects_segment(a,b)==null:return false
	var d=b-a
	for i in vents.size():
		var t=clampf((vents[i]-a).dot(d)/maxf(.00001,d.length_squared()),.0,1.)
		var delta=a+d*t-vents[i]
		var span=dimensions[i]
		if delta.length_squared()>4.:continue
		if (delta/Vector3(span.x,span.y,span.x)).length_squared()<.84:return true
	return false

