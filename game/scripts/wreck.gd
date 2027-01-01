extends Node3D
## In the Far Star's coordinates the deck lies at y=0 and the bow faces +Z.
var inverse:Transform3D
var shells:Array[AABB]=[]
var centres=PackedVector3Array()
var extents=PackedVector3Array()
var frame_hull:MeshInstance3D
var bound=AABB()
var ship_centre=Vector3(-47.,-18.81,65.)
func build(ground):
	var d=JSON.parse_string(FileAccess.get_file_as_string("res://assets/ocean/farstar.json"))
	rotation=Vector3(d.heel[0],d.heel[1],d.heel[2])
	position=Vector3(d.origin[0],d.origin[1],d.origin[2])
	inverse=global_transform.affine_inverse()
	bound=global_transform*AABB(Vector3(-5.1,-6.,-16.),Vector3(10.2,19.,32.))
	frame_hull=MeshInstance3D.new()
	frame_hull.mesh=ground.geo("farstar")
	frame_hull.lod_bias=1.55
	frame_hull.visibility_range_end=86.
	frame_hull.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	add_child(frame_hull)
	var mat=ground.sea.material("wreck")
	for name0 in ["iron_normal","iron_color","teak_color","teak_normal","reef_color"]:
		mat.set_shader_parameter(name0,load("res://assets/terrain/"+name0+".jpg"))
	frame_hull.material_override=mat
	for row in d.boxes:
		var c=Vector3(row[0],row[1],row[2])
		var size0=Vector3(row[3],row[4],row[5])
		centres.append(c)
		extents.append(size0)
		shells.append(AABB(c-size0,size0*2))
	seed_reef(d.reefs,ground)
func seed_reef(rows,ground):
	var rng=RandomNumberGenerator.new()
	rng.seed=7881
	var colors=["d87234","c43825","ac561e","a68e47","c59e64","ae5c79","a7a447","c67a76","ac6a1f","51777b"]
	var names=["c_061","c_fan0","c_plate2","c_sponge2","c_brain0","c_anem1"]
	var groups={}
	for r in rows:
		var i=int(r[7])
		var p=Vector3(r[0],r[1],r[2])
		var up=Vector3(r[3],r[4],r[5]).normalized()
		var b=Basis(Quaternion(Vector3.UP,up))*Basis(Vector3.UP,r[8])
		var pose=Transform3D(b*r[6],p-up*r[6]*.086)
		var pigment=Color(colors[rng.randi_range(0,colors.size()-1)]).srgb_to_linear()
		pigment.a=i+rng.randf_range(.04,.94)
		if not groups.has(i):groups[i]=[]
		groups[i].append([pose,pigment])
	for i in groups:
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_custom_data=true
		mm.mesh=ground.geo("lod1_"+names[i]) if ground.levels.has(names[i]) and ResourceLoader.exists("res://assets/meshes/lod1_"+names[i]+".res") else ground.geo(names[i])
		mm.instance_count=groups[i].size()
		for j in groups[i].size():
			mm.set_instance_transform(j,groups[i][j][0])
			mm.set_instance_custom_data(j,groups[i][j][1])
		var node=MultiMeshInstance3D.new()
		node.multimesh=mm
		node.material_override=ground.coral
		node.visibility_range_end=41.
		node.lod_bias=.57
		add_child(node)
func push(p:Vector3,r:float):
	if not bound.has_point(p):return p
	var v=inverse*p
	for k in centres.size():
		var d=v-centres[k]
		var span=extents[k]+Vector3.ONE*r-d.abs()
		if span.x<=0. or span.y<=0. or span.z<=0.:continue
		var axis=span.min_axis_index()
		v[axis]+=span[axis]*(-1. if d[axis]<0 else 1.)
	return global_transform*v
func occludes(a:Vector3,b:Vector3):
	if bound.intersects_segment(a,b)==null:return false
	var from=inverse*a
	var to=inverse*b
	for block in shells:
		if block.intersects_segment(from,to)!=null:return true
	return false

