extends Node3D
const WIDTH=1537
const RADIUS=256.
const CELL=32.
var open_sea:PackedFloat32Array
var outer_limit:PackedFloat32Array
var bathy: PackedFloat32Array
var surface:PackedFloat32Array
var sea
var stations
var thermal
var wreck
var ground: ShaderMaterial
var stone: ShaderMaterial
var cells={}
var last_cell=Vector2i(-90,90)
var mesh_cache={}
var regions=[]
var near_rocks=[]
var far_rocks=[]
var coral:ShaderMaterial
var planted={}
var zones={}
var visible_cells={}
var waiting=[]
var quality=-1
var last_view=Vector3.ZERO
var ranges=[18.,30.,49.,86.]
var species={}
var levels={}
var batches={}
var lod_cursor=0
var lod_keys=[]
var lod_eye=Vector3(0,500,0)

func offshore(x:float,z:float,clearance=false) -> float:
	var a=clampf(x+832.,0.,1663.999)
	var b=clampf(z+832.,0.,1663.999)
	var p=int(a)+int(b)*1665
	var layer=outer_limit if clearance and not outer_limit.is_empty() else open_sea
	return lerpf(lerpf(layer[p],layer[p+1],a-int(a)),lerpf(layer[p+1665],layer[p+1666],a-int(a)),b-int(b))
func floor_at(x:float,z:float) -> float:
	if absf(x)>256. or absf(z)>256.:return offshore(x,z)
	var a=clampf((x+RADIUS)*3.,0.,1535.9999)
	var b=clampf((z+RADIUS)*3.,0.,1535.9999)
	var p=int(a)+int(b)*WIDTH
	return lerpf(lerpf(bathy[p],bathy[p+1],a-int(a)),lerpf(bathy[p+WIDTH],bathy[p+WIDTH+1],a-int(a)),b-int(b))

func shelter(x:float,z:float) -> float:
	if absf(x)>256. or absf(z)>256.:return offshore(x,z,true)
	var a=clampf((x+RADIUS)*3.,0.,1535.9999)
	var b=clampf((z+RADIUS)*3.,0.,1535.9999)
	var p=int(a)+int(b)*WIDTH
	return lerpf(lerpf(surface[p],surface[p+1],a-int(a)),lerpf(surface[p+WIDTH],surface[p+WIDTH+1],a-int(a)),b-int(b))

func geo(k:String) -> Mesh:
	if not mesh_cache.has(k):
		mesh_cache[k]=load("res://assets/meshes/"+k+".res")
	return mesh_cache[k]

func build(s):
	sea=s
	open_sea=FileAccess.get_file_as_bytes("res://assets/ocean/offshore.pdat").to_float32_array()
	if FileAccess.file_exists("res://assets/ocean/clearance.pdat"):outer_limit=FileAccess.get_file_as_bytes("res://assets/ocean/clearance.pdat").to_float32_array()
	bathy=FileAccess.get_file_as_bytes("res://assets/ocean/bathymetry.pdat").to_float32_array()
	surface=FileAccess.get_file_as_bytes("res://assets/ocean/swim.pdat").to_float32_array()
	ground=sea.material("terrain")
	for base in ["sand","grit","reef","rock"]:
		for typ in ["color","normal"]:
			var k=base+"_"+typ
			ground.set_shader_parameter(k, load("res://assets/terrain/"+k+".jpg"))
	stone=ground.duplicate()
	stone.set_shader_parameter("stone",true)
	for i in range(16):
		for j in range(16):
			var node=MeshInstance3D.new()
			node.mesh=geo("tile_%02d_%02d"%[i,j])
			node.material_override=ground
			node.visibility_range_end=141.
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_ON
			add_child(node)
	for z in 26:
		for x in 26:
			if x>=9 and x<17 and z>=9 and z<17:continue
			var bank=MeshInstance3D.new()
			bank.mesh=geo("off_%02d_%02d"%[x,z])
			bank.material_override=ground
			bank.visibility_range_end=173.
			add_child(bank)
	coral=sea.material("coral")
	coral.set_shader_parameter("biology",load("res://assets/ocean/micro.res"))
	read_plants("colonies")
	read_plants("kelp")
	if FileAccess.file_exists("res://assets/ocean/banks.pdat"):read_plants("banks")
	wreck=preload("res://scripts/wreck.gd").new()
	add_child(wreck)
	wreck.build(self)
	thermal=preload("res://scripts/thermal.gd").new()
	add_child(thermal)
	thermal.build(self)
	stations=preload("res://scripts/stations.gd").new()
	add_child(stations)
	stations.build(self)
	refresh(sea.camera.global_position,true)

func read_plants(name):
	var f=FileAccess.open("res://assets/ocean/"+name+".pdat",FileAccess.READ)
	var keys=[]
	for i in f.get_32():
		var k=f.get_buffer(f.get_32()).get_string_from_utf8()
		keys.append(k)
		if levels.has(k):continue
		var chain=[geo(k)]
		for j in range(1,4):
			var simple="lod%d_"%j+k
			if ResourceLoader.exists("res://assets/meshes/"+simple+".res"):chain.append(geo(simple))
			else:chain.append(chain[-1])
		levels[k]=chain
		species[k]=[]
		batches[k]=[null,null,null,null]
	for i in f.get_32():
		var cell=Vector2i(f.get_32(),f.get_32())
		var model=keys[f.get_32()]
		var tier=f.get_32()
		var count=f.get_32()
		var values=f.get_buffer(count*64).to_float32_array()
		var locs=PackedVector3Array()
		var size=PackedFloat32Array()
		var factor=1.
		if model.begins_with("c_kelp"):factor=2.64
		elif model.begins_with("c_fan"):factor=1.14
		elif model.begins_with("c_grass") or model.begins_with("c_anem"):factor=.62
		elif model.begins_with("c_"):factor=.9
		for j in range(0,count*16,16):
			locs.append(Vector3(values[j+3],values[j+7],values[j+11]))
			var axis=Vector3(values[j],values[j+4],values[j+8])
			size.append(1./maxf(.03,axis.length_squared()*factor*factor))
		var cell_center=Vector2(cell.x*14.+7.,cell.y*14.+7.)
		species[model].append([cell_center,tier,values,locs,size])
	for i in f.get_32():
		var c=f.get_buffer(28).to_float32_array()
		var key=Vector2i(floor(c[0]/12.),floor(c[2]/12.))
		if not cells.has(key):cells[key]=[]
		cells[key].append([Vector3(c[0],c[1],c[2]),Vector3(c[3],c[4],c[5]),c[6]])
	f.close()

func recull(key:String, eye:Vector3):
	# Build four instance streams for a species. Updates are staggered as
	# the player moves. Looking around never requires rebuilding a batch.
	var buffers:Array[PackedFloat32Array]=[PackedFloat32Array(),PackedFloat32Array(),PackedFloat32Array(),PackedFloat32Array()]
	var origin=Vector2(eye.x,eye.z)
	var factor:float=[1.72,1.,.52][quality]
	var is_rock=key.begins_with("r_")
	var is_grass=key.begins_with("c_grass")
	var is_kelp=key.begins_with("c_kelp")
	var maxd2=[0.,0.,0.,0.]
	var range2=[0.,0.,0.,0.]
	for tier in range(4):
		var d:float=ranges[tier]
		if is_grass:d*=.79
		if is_kelp:d*=.72
		maxd2[tier]=(d+10.0)*(d+10.0)
		range2[tier]=d*d
	for group in species[key]:
		var tier:int=group[1]
		if origin.distance_squared_to(group[0])>maxd2[tier]:continue
		var positions:PackedVector3Array=group[3]
		var sizes:PackedFloat32Array=group[4]
		var values:PackedFloat32Array=group[2]
		var d2:float=range2[tier]
		for i in positions.size():
			var dist:float=eye.distance_squared_to(positions[i])
			if dist>d2:continue
			var ratio:float=dist*sizes[i]*factor*(1.13 if is_rock else .52)
			var level=0 if ratio<6.25 else (1 if ratio<36.0 else (2 if ratio<159. else 3))
			buffers[level].append_array(values.slice(i*16,i*16+16))
	for level in range(4):
		var stream:PackedFloat32Array=buffers[level]
		var inst:MultiMeshInstance3D=batches[key][level]
		if not stream:
			if inst:inst.visible=false
			continue
		var multi:MultiMesh
		if inst==null:
			inst=MultiMeshInstance3D.new()
			multi=MultiMesh.new()
			multi.transform_format=MultiMesh.TRANSFORM_3D
			multi.use_custom_data=true
			multi.mesh=levels[key][level]
			inst.multimesh=multi
			inst.material_override=stone if is_rock else coral
			inst.lod_bias=.60
			add_child(inst)
			batches[key][level]=inst
		else:multi=inst.multimesh
		inst.cast_shadow=1 if (level<2 or ((is_kelp or is_rock) and level==2)) and not is_grass else 0
		inst.visible=true
		var count=stream.size()/16
		if multi.instance_count!=count:multi.instance_count=count
		multi.buffer=stream

func refresh(p:Vector3,immediate=false):
	if quality!=sea.quality:
		quality=sea.quality
		ranges=[[12.,20.,32.,61.],[16.,26.,42.,76.],[19.,33.,51.,92.]][quality]
		immediate=true
	if immediate or last_view.distance_squared_to(p)>12.:
		last_view=p
		var cell=Vector2i(floor(p.x/12.),floor(p.z/12.))
		near_rocks.clear()
		far_rocks.clear()
		for xx in range(cell.x-3,cell.x+4):
			for zz in range(cell.y-3,cell.y+4):
				var key=Vector2i(xx,zz)
				if not cells.has(key):continue
				for rock in cells[key]:
					if rock[0].distance_squared_to(p)<169.:near_rocks.append(rock)
					far_rocks.append(rock)
	if immediate or (lod_cursor>=lod_keys.size() and lod_eye.distance_squared_to(p)>.49):
		lod_keys=species.keys()
		lod_cursor=0
		lod_eye=p
	var budget=Time.get_ticks_usec()+1000
	while lod_cursor<lod_keys.size():
		recull(lod_keys[lod_cursor],p)
		lod_cursor+=1
		if not immediate and Time.get_ticks_usec()>budget:break

func breakdown(q):
	var cost={}
	for key in batches:
		for i in 4:
			var node=batches[key][i]
			if not node:continue
			var multi=node.multimesh
			if not node.visible:continue
			var cat="rock" if key.begins_with("r_") else ("fan" if "fan" in key else ("grass" if "grass" in key else "reef"))
			node.visible=(q=="all" or q==cat or q=="noshadow")
			if q=="noshadow":node.cast_shadow=0
			if not node.visible:continue
			var k=cat+"_%d"%i
			cost[k]=cost.get(k,0)+multi.instance_count*multi.mesh.surface_get_array_index_len(0)/3
	print("COST ",q," ",cost)


func safe_position(p:Vector3,r=.31) -> Vector3:
	p.x=clampf(p.x,-718.,718.)
	p.z=clampf(p.z,-718.,718.)
	p.y=clampf(p.y,floor_at(p.x,p.z)+r+.07,-.43)
	for rock in near_rocks:
		var delta=p-rock[0]
		if delta.length_squared()>64.:continue
		var axis=rock[1]+Vector3.ONE*r
		var v=delta.rotated(Vector3.UP,-rock[2])/axis
		if v.length_squared()<1.0:
			if v.length_squared()<.0001:v=Vector3.UP
			p=rock[0]+(v.normalized()*axis).rotated(Vector3.UP,rock[2])
	if wreck and p.distance_squared_to(wreck.position)<420.:p=wreck.push(p,r)
	if thermal and p.y<-104.:p=thermal.push(p,r)
	if stations and p.z>448.:p=stations.push(p,r)
	p.y=clampf(p.y,floor_at(p.x,p.z)+r+.07,-.43)
	return p


