extends Node3D
## Local collision proxies double as line-of-sight tests for the camera.
var bone_p=PackedVector3Array()
var bone_r=PackedFloat32Array()
var rooms:Array[AABB]=[]
var bounds_o=AABB(Vector3(219.,-191.,480.),Vector3(29.,9.,18.))
var bounds_r=AABB(Vector3(-265.,-25.,451.),Vector3(44.,22.,42.))
func point_light(p:Vector3,color:String,energy:float,radius:float):
	var light=OmniLight3D.new()
	light.position=p
	light.light_color=Color(color)
	light.omni_range=radius
	light.omni_attenuation=1.14
	light.light_energy=energy
	light.distance_fade_enabled=true
	light.distance_fade_begin=44.
	light.distance_fade_length=17.
	add_child(light)
	return light
func place(ground,key:String,mat:String,limit:float):
	var data=JSON.parse_string(FileAccess.get_file_as_string("res://assets/ocean/"+key+".json"))
	var pos=Vector3(data.base[0],data.base[1],data.base[2])
	var model=MeshInstance3D.new()
	model.mesh=ground.geo(key)
	model.material_override=ground.sea.material(mat)
	model.lod_bias=1.22
	model.visibility_range_end=limit
	model.position=pos
	model.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(model)
	return [data,model.material_override,pos]
func build(ground):
	var bone=place(ground,"whalefall","bone",51.)
	bone[1].set_shader_parameter("reef",load("res://assets/terrain/reef_color.jpg"))
	bone[1].set_shader_parameter("pores",load("res://assets/terrain/grit_normal.jpg"))
	for row in bone[0].spheres:
		bone_p.append(Vector3(row[0],row[1],row[2])+bone[2])
		bone_r.append(row[3])
	for v in [Vector3(-6.8,4.,1.65),Vector3(-1.5,4.1,-1.45),Vector3(3.6,2.6,2.73),Vector3(7.4,2.,-1.7)]:
		point_light(v+bone[2],"58c6df",3.23,8.15)
	if FileAccess.file_exists("res://assets/ocean/habitat.json"):
		var lab=place(ground,"habitat","habitat",89.)
		lab[1].set_shader_parameter("iron",load("res://assets/terrain/iron_color.jpg"))
		lab[1].set_shader_parameter("relief",load("res://assets/terrain/iron_normal.jpg"))
		for row in lab[0].boxes:
			var span=Vector3(row[3],row[4],row[5])
			rooms.append(AABB(lab[2]+Vector3(row[0],row[1],row[2])-span,span*2.))
		for row in lab[0].lamps:
			point_light(lab[2]+Vector3(row[0],row[1],row[2]),row[3],row[4],row[5])
	# The swim clearance field is independent of the deck. It keeps roaming
	# shoals clear while leaving the passage navigable by the diver.
	for i in bone_p.size():
		stamp(ground,bone_p[i],Vector3.ONE*bone_r[i],2.2)
	for box in rooms:
		stamp(ground,box.get_center(),box.size*.5,1.38)
func stamp(ground,c:Vector3,span:Vector3,slope:float):
	var r=3 if c.y<-100. else 8
	for z in range(floori(c.z-span.z)-r,ceili(c.z+span.z)+r+1):
		for x in range(floori(c.x-span.x)-r,ceili(c.x+span.x)+r+1):
			var d=Vector2(maxf(0.,absf(x-c.x)-span.x-.36),maxf(0.,absf(z-c.z)-span.z-.36))
			var ix=x+832+(z+832)*1665
			ground.outer_limit[ix]=maxf(ground.outer_limit[ix],c.y+span.y+.19-d.length()*slope)
func push(p:Vector3,r:float):
	if bounds_o.has_point(p):
		for i in bone_p.size():
			var q=p-bone_p[i]
			var radius=bone_r[i]+r
			if q.length_squared()<radius*radius:
				p=bone_p[i]+(q.normalized() if q.length_squared()>.000001 else Vector3.UP)*radius
	elif bounds_r.has_point(p):
		for box in rooms:
			var d=p-box.get_center()
			var span=box.size*.5+Vector3.ONE*r-d.abs()
			if span.x<=0. or span.y<=0. or span.z<=0.:continue
			var axis=span.min_axis_index()
			p[axis]+=span[axis]*(-1. if d[axis]<0. else 1.)
	return p
func occludes(a:Vector3,b:Vector3):
	if bounds_o.intersects_segment(a,b)!=null:
		var d=b-a
		for i in bone_p.size():
			var t=clampf((bone_p[i]-a).dot(d)/maxf(.00001,d.length_squared()),0.,1.)
			if (a+t*d).distance_squared_to(bone_p[i])<bone_r[i]*bone_r[i]*.81:return true
	elif bounds_r.intersects_segment(a,b)!=null:
		for box in rooms:
			if box.intersects_segment(a,b)!=null:return true
	return false
