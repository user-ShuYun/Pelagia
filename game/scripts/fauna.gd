extends Node3D
## A shoal follows a current. Each swimmer has its own station in the formation,
## fin cycle, yaw, terrain following and small-scale evasive movements.
const FishShader=preload("res://gfx/fish.gdshader")
const Reef=preload("res://scripts/reef.gd")
var library=[]
var records={}
var habitats={}
var nearby=[]
var colonies=[]
var shadow_candidates=[]
var shadow_count=0
var shadow_x=PackedVector4Array()
var shadow_y=PackedVector4Array()
var shadow_cap=PackedVector4Array()
var shadow_density=Vector4.ZERO
var runs=[]
var glints=[]
var meshes={}
var materials={}
var sea
var reef:Reef
var focus={}
var eye0=Vector3(0,1000,0)
var frame_number=0
var population=0
var visible_animals=0
var species_in_range=0
var school_clock=0.0
var last_school_update=-100.
var local_responses=0
var sensor_cursor=0
var budget_start=0
var following=""
var tracking={}
var awaiting=[]

class Fish:
	var p:=Vector3.ZERO
	var head:=Vector3.RIGHT
	var offset:=Vector3.ZERO
	var flex:=0.
	var escape:=0.
	var seed:=0.
	var size:=1.
	var hue:=.5
	var t:=0.
	var launch:=0.
	var drift:=Vector3.ZERO
	var steer:=Vector3.ZERO
	var haste:=0.
	var alarm:=0.

class Shoal:
	var key:String
	var zone:String
	var kind:String
	var anchor:Vector3
	var count:int
	var home_radius:float
	var rate:float
	var origin_phase:float
	var pass_offset:=0.
	var length:float
	var azimuth:float
	var ratio:float
	var tag:float
	var speed:float
	var course:Vector3
	var centre:Vector3
	var unit_x:Vector3
	var unit_z:Vector3
	var node:MultiMeshInstance3D
	var stream:=PackedFloat32Array()
	var group:Array[Fish]=[]
	var model:String
	var near_distance:=32.
	var closeness:=0.
	var low=false
	var rest=false
	var garden=false
	var vertical=false
	var teleported=true
	var active=false
	var curated=false
	var slow=false
	var advance=0.
	var last_item=0.
	var vortex=false
	var hunter=Vector3(0.,200.,0.)
	var avoidance=2.27
	var host:MeshInstance3D
	var host_p:=Vector3.ZERO
	var host_size:=1.
	var refuge:=0.
	var touches=PackedVector4Array()
	var display=false
	var source_id=0
	var responsive=false
	var patrol=false
	var extent:=.0
	var next_sense:=-100.

	func set_route(data:Dictionary,row:Dictionary,rng:RandomNumberGenerator):
		key=data.k
		zone=data.zone
		model=row.model
		kind=row.style
		curated=int(data.show)>0
		vortex=int(data.show)==2
		anchor=Vector3(data.at[0],data.at[1],data.at[2])
		origin_phase=data.angle
		azimuth=data.az
		unit_x=Vector3(cos(azimuth),0,sin(azimuth))
		unit_z=Vector3(-sin(azimuth),0,cos(azimuth))
		speed=data.v
		home_radius=data.r
		ratio=data.ratio
		rate=data.flow*data.v/maxf(.18,data.r)
		length=row.length*data.size
		tag=rng.randf()*TAU
		count=int(data.count)
		centre=anchor
		near_distance=clampf(21.+length*21.,21.,94.)+home_radius
		if kind=="shoal":near_distance=maxf(49.,near_distance)
		garden=kind=="garden"
		vertical=kind=="upright"
		low=kind in ["flat","benthic"]
		rest=kind in ["home","hover","upright","eel"]
		# Midwater hoverers at the drop-off maintain their route depth, even
		# when the seabed falls away tens of metres below their home.
		if kind=="hover" and (zone in ["L","I","H","O"] or anchor.y< -30.):rest=false
		slow=kind in ["ray","giant","ribbon","cetacean","turtle","drift","octopus"]
		var spread=sqrt(count)*length*data.spread
		if kind=="cloud":spread*=1.36
		if kind=="shoal":spread*=1.37
		if garden:spread*=.61
		for j in count:
			var a=Fish.new()
			a.size=rng.randf_range(.83,1.18) if count>1 else rng.randf_range(.96,1.04)
			a.hue=rng.randf()
			a.seed=rng.randf()
			a.t=a.seed*TAU
			if count>1:
				var rot=j*2.399963+tag
				var dist=sqrt((j+.45)/count)
				var x=cos(rot)*dist
				var z=sin(rot)*dist
				var y=rng.randf_range(-.68,.68)*(1.-.32*dist)
				a.offset=Vector3(x*1.19,y*.63,z*.72)*spread
				if garden:a.offset=Vector3(x*.86,0,z*.99)*spread
				if vortex:
					# Quasi-uniform latitudes weighted towards the middle.
					var latitude=1.87*(float(j)+.5)/count-.935
					latitude=asin(latitude)*.72
					var radial=(.23+.84*sqrt(rng.randf()))*sqrt(maxf(.0,1.-latitude*latitude))
					a.offset=Vector3(fmod(rot,TAU),latitude,radial)
					a.launch=rate*(1.20-.24*radial+.13*a.seed)
			group.append(a)
		extent=0.
		for fish:Fish in group:extent=maxf(extent,fish.offset.length())
		responsive=not vortex and count<=60 and length<1.39 and kind in ["pair","reef","cloud","solo","school","shoal","hunter","hover","surface"]
		patrol=kind in ["giant","hunter","ray","cetacean","turtle","solo"]
		stream.resize(count*16)

	func leader(at:float):
		var f=origin_phase+at*rate
		var amplitude=minf(.72,home_radius*.11)
		var deviation=sin(tag+f*2.)*.041
		var c=cos(f)
		var s=sin(f)
		centre=anchor+unit_x*(c*home_radius)+unit_z*((s+deviation)*home_radius*ratio)
		centre.y+=amplitude*sin(f*1.45+tag)
		course=((unit_x*(-s)+unit_z*((c+.082*cos(tag+f*2.))*ratio))*sign(rate)).normalized()

	func swirl(at:float,eye:Vector3):
		# Synchronized silver schools. Each swimmer retains its own lane, roll
		# and acceleration. Local disturbances are tied to actual predators.
		var flow=signf(rate)
		var tide=sin(at*.31)
		var vertical=home_radius*ratio*(.99+.087*sin(at*.39))
		var swell=home_radius*(1.+.088*cos(at*.46))
		centre=anchor+Vector3(.59*sin(.26*at),.4*cos(at*.29),.526*cos(at*.26))
		var steer=eye.distance_squared_to(centre)<46.
		var hunt=hunter.distance_squared_to(centre)<64.
		var data=stream
		var base=at*.64
		var inv=1./length
		for j in count:
			var a:Fish=group[j]
			var off:Vector3=a.offset
			var angle=off.x+at*a.launch
			var s=sin(angle)
			var c=cos(angle)
			var h=off.y
			var side=sin(base+2.*angle+h*3.2)
			var ripple=sin(angle*3.-at*.46+h*3.74)
			var radius=swell*off.z*(.947+.091*side+.061*ripple)
			var pos=centre+Vector3(radius*c+.57*h*tide+.21*side,(h+.051*ripple+.083*c*tide)*vertical,radius*s*.922+.27*side)
			var heading=Vector3(-s-.108*ripple,.121*cos(base+2.*angle+h*3.2)-.084*s*tide,.92*c+.113*side)*flow
			var bank=.171*side+.163*ripple+.095*flow
			var flee=0.
			if steer:
				var q=pos-eye
				var d2=q.length_squared()
				if d2<4.:
					var reach=sqrt(d2)
					flee=smoothstep(1.97,.24,reach)
					var away=q/maxf(.001,reach)
					pos+=away*(flee*1.07)
					heading+=away*flee*.847
					bank+=flee*away.y*.81
			if hunt:
				var q=pos-hunter
				var d2=q.length_squared()
				if d2<avoidance*avoidance:
					var reach=sqrt(d2)
					var scatter=smoothstep(avoidance,.11,reach)
					var away=q/maxf(.001,reach)
					pos+=away*(scatter*avoidance*.63)
					heading+=away*scatter*.861
					flee=maxf(flee,scatter)
					bank-=scatter*away.x*.61
			var x=heading.normalized()
			var z=x.cross(Vector3.UP).normalized()
			var y=z.cross(x)
			var sn=sin(bank)
			var cs=cos(bank)
			var t=y*cs+z*sn
			z=z*cs-y*sn
			a.p=pos
			a.head=x
			var local=(pos-anchor)*inv
			var size=a.size
			var ix=j*16
			data[ix]=x.x*size
			data[ix+1]=t.x*size
			data[ix+2]=z.x*size
			data[ix+3]=local.x
			data[ix+4]=x.y*size
			data[ix+5]=t.y*size
			data[ix+6]=z.y*size
			data[ix+7]=local.y
			data[ix+8]=x.z*size
			data[ix+9]=t.z*size
			data[ix+10]=z.z*size
			data[ix+11]=local.z
			data[ix+12]=a.seed
			data[ix+13]=.94+flee*.686
			data[ix+14]=flow*.18
			data[ix+15]=a.hue
		stream=data
		node.multimesh.buffer=data
		teleported=false
		advance=0.
	func set_host(world,rec):
		host_p=Vector3(rec.point[0],rec.point[1],rec.point[2])
		host_size=rec.size
		host=MeshInstance3D.new()
		host.name="Anemone_"+str(source_id)
		host.mesh=world.reef.geo("nursery_"+str(int(rec.shape)))
		host.position=host_p
		host.rotation.y=rec.angle
		host.scale=Vector3.ONE*host_size
		host.visibility_range_end=16.
		host.lod_bias=1.16
		host.extra_cull_margin=.145
		var colours=[["632341","f24576","f6e6ad"],["483354","a080d7","c1fead"],["2c5662","76ca9c","edc0ea"],["5c1c42","bd487f","f9c9da"],["544527","c99547","cff2a9"]][int(rec.hue)]
		var mat=ShaderMaterial.new()
		mat.shader=preload("res://gfx/anemone.gdshader")
		mat.set_shader_parameter("wavefield",world.sea.wave)
		mat.set_shader_parameter("ocean_noise",world.sea.noise)
		for i in 3:mat.set_shader_parameter(["root_tint","arm_tint","tip_tint"][i],Color(colours[i]))
		mat.set_shader_parameter("phase_shift",tag)
		touches.resize(5)
		host.material_override=mat
		world.add_child(host)

	func simulate(at:float,dt:float,eye:Vector3,ground:Reef,reset:bool):
		if vortex:
			swirl(at,eye)
			return
		leader(at)
		var scatter=Vector3(-course.z,0.,course.x)
		var damping=1.-exp(-dt*(3.9 if not slow else 1.89))
		var shove=1.-exp(-dt*4.)
		var scale_speed=1./maxf(.05,length)
		var data=stream
		var do_reset=reset or teleported
		var vary=clampf(speed*1.08,.27,1.38)
		var evade_range=clampf(1.08+length*1.65,1.1,4.2)
		var safety=clampf(.13+length*.18,.11,2.05)
		var base_drop=1.0 if not low else .12
		var mult=1. if not slow else .69
		if garden:centre=anchor
		if host:
			var distance=eye.distance_to(host_p+Vector3.UP*host_size*.19)
			var caution=maxf(smoothstep(1.71,.54,distance),.39*(1.-ground.sea.day))
			if do_reset:refuge=caution
			else:refuge=lerpf(refuge,caution,1.-exp(-dt*(5.1 if caution>refuge else 1.22)))
		var actual=Vector3.ZERO
		for j in count:
			var fish:Fish=group[j]
			if do_reset:
				fish.escape=0.
				fish.flex=0.
				fish.drift=Vector3.ZERO
				fish.steer=Vector3.ZERO
				fish.haste=0.
				fish.alarm=0.
			var t=at*(.76+fish.seed*.44)
			var w=sin(t*.83+fish.t)
			var b=sin(t*1.56-fish.t)
			var off=fish.offset
			var pos:Vector3=centre+course*off.x+scatter*off.z
			var body=length*fish.size
			var wing=clampf(length,.095,1.8)
			pos.y+=off.y+wing*(.19*w+.08*b)
			pos+=scatter*wing*(w*.33+b*.074)+course*wing*.26*sin(t*.58+fish.t)
			if key=="grimpoteuthis":
				pos.y+=.89*sin(fish.t+t*.42)+.66*off.x
				pos+=scatter*(.43*sin(fish.t))
			if kind=="drift":
				pos.y+=(fish.seed-.5)*minf(2.72,.7+float(count)*.19)
				pos.y+=.38*sin(t*.75+fish.t)+.19*sin(t*.22+tag)
			var heading:Vector3=course+scatter*((.166*cos(t*.83+fish.t)+.062*b)*mult)
			heading.y=.075*cos(t*.83+fish.t)*mult
			var swing=0.
			var velocity=.94
			if host:
				# Make short independent forays from the host. On approach they
				# dive between its arms, then venture out at different times.
				var offset_phase=TAU*j/float(count)
				var frequency=.626+.068*sin(tag)
				var ang=tag+at*frequency+offset_phase+.176*sin(t*.81+fish.t)
				var shiver=sin(t*1.78+offset_phase)
				var sortie=(.5+.5*sin(t*1.09+fish.t*1.21))
				var tuck=clampf(refuge*(.83+.21*sin(fish.t+shiver))+.15*pow(sortie,5.),.0,1.)
				var r=lerpf(.201+.064*w+.096*sortie,.12+.071*fish.seed,tuck)*host_size
				var up=lerpf(.28+.099*fish.seed+.063*shiver+.091*sortie,.162+.027*w,tuck)
				pos=host_p+Vector3(r*cos(ang),up*host_size,r*.83*sin(ang))
				heading=Vector3(-sin(ang),.15*shiver+.133*cos(t+tag),.89*cos(ang))
				if not do_reset:
					var actual_dir=(pos-fish.p)/maxf(.004,dt)
					if actual_dir.length_squared()>.001:heading=heading.lerp(actual_dir.normalized(),.641)
				velocity=.84+.26*sortie+.37*tuck
				if j<5:touches[j]=Vector4(pos.x,pos.y,pos.z,.039+body*.54)
			elif garden:
				pos=anchor+off
				var r=clampf((Vector2(eye.x,eye.z).distance_to(Vector2(pos.x,pos.z))-.60)*.82,0.,1.)
				var q=.13+.18*w
				heading=Vector3(q,.95,.16+.045*b).normalized()
				pos.y=ground.floor_at(pos.x,pos.z)+body*(r*.80-.52)
				velocity=.53
			else:
				if responsive and closeness<26.:
					# Small deviations along and across the formation. Pulses
					# are tied to each animal, not the leader's route phase.
					var short_swim=sin(t*1.131+fish.t*2.)
					var dither=sin(t*.774+tag+.36*b)
					var spread=minf(length*1.25,.51)
					var shift=1.-smoothstep(15.,26.,closeness)
					pos+=(course*(short_swim*.26)+scatter*(dither*.36)+Vector3.UP*(.153*short_swim))*spread*shift
					var response=1.-exp(-dt*(7.9 if fish.alarm>.06 else 5.4))
					var old_shift=fish.drift
					fish.drift=fish.drift.lerp(fish.steer*shift,response)
					fish.haste=lerpf(fish.haste,fish.alarm,1.-exp(-dt*(6.3 if fish.alarm>fish.haste else 2.6)))
					pos+=fish.drift
					if dt>.0001:
						var change=(fish.drift-old_shift)/dt
						heading+=change.limit_length(1.15)*.85
					heading+=scatter*.15*cos(t*.774+tag+.36*b)*shift
					velocity+=fish.haste*.68
				if not slow:
					var apart=pos-eye
					var dist2=apart.length_squared()
					if dist2<evade_range*evade_range*7.:
						var dist=sqrt(dist2)
						var evade=smoothstep(evade_range*1.78,evade_range*.34,dist)
						fish.escape=lerpf(fish.escape,evade,shove)
						apart/=maxf(.01,dist)
						pos+=apart*fish.escape*evade_range*.52
						heading+=apart*fish.escape*.86
						velocity+=fish.escape*.71
					else:fish.escape*=1.-shove
				# Sample a little ahead of the snout to round off rises in the seabed.
				var top=ground.shelter(pos.x,pos.z)
				var lead=clampf(body*.54,.14,3.75)
				var high=ground.shelter(pos.x+heading.x*lead,pos.z+heading.z*lead)
				var flank=ground.shelter(pos.x-heading.x*lead,pos.z-heading.z*lead) if body>1.1 else top
				var limit=maxf(top,maxf(high-.12,flank-.18))
				var floor_y=limit+safety
				if low:
					floor_y=limit+.046+.12*body
					pos.y=floor_y+.035*w
					heading.y=clampf((high-top)/lead,-.38,.38)
				elif rest and not curated:
					pos.y=limit+(.34+.31*wing)*base_drop+off.y*.46+w*wing*.18
					velocity=.64
				else:
					pos.y=maxf(floor_y,pos.y)
				var upper=-maxf(.47,body*.31)
				if kind=="ray":upper=-.84
				if kind=="drift":pos.y=maxf(limit+body*(4.9 if key=="stygiomedusa_gigantea" else 1.8),pos.y)
				if kind=="octopus":
					pos.y=limit+.194+body*(.204+.047*w)+.108*sin(.71*t+fish.t)
					heading.y=.052*w
				if kind=="squid":
					pos.y=maxf(pos.y,limit+body*(.594 if key=="magnapinna" else .351)+.23)
				pos.y=clampf(pos.y,-261.,upper)
				if not do_reset:
					pos.y=lerpf(fish.p.y,pos.y,1.-exp(-dt*2.36))
					pos.y=clampf(maxf(pos.y,minf(upper,top+safety*.56)),-261.,upper)
					var slope=clampf((pos.y-fish.p.y)/maxf(.007,dt*vary),-.69,.69)
					heading.y+=slope*.62
				if vertical:heading.y=.014*w
			heading=heading.normalized()
			if do_reset:
				fish.p=pos
				fish.head=heading
			else:
				var side=fish.head.cross(heading).y
				fish.flex=lerpf(fish.flex,clampf(side*1.55,-.86,.86),damping)
				fish.p=pos
				fish.head=fish.head.lerp(heading,damping).normalized()
			actual+=fish.p
			var x=fish.head
			var z=x.cross(Vector3.UP).normalized()
			var y=z.cross(x)
			var roll=fish.flex*.44+.058*w
			if kind=="drift":roll+=.29*sin(t*.67+fish.seed)
			var rotated_y=y*cos(roll)+z*sin(roll)
			z=z*cos(roll)-y*sin(roll)
			y=rotated_y
			var local=(fish.p-anchor)*scale_speed
			var sz=fish.size
			var ix=j*16
			data[ix]=x.x*sz
			data[ix+1]=y.x*sz
			data[ix+2]=z.x*sz
			data[ix+3]=local.x
			data[ix+4]=x.y*sz
			data[ix+5]=y.y*sz
			data[ix+6]=z.y*sz
			data[ix+7]=local.y
			data[ix+8]=x.z*sz
			data[ix+9]=y.z*sz
			data[ix+10]=z.z*sz
			data[ix+11]=local.z
			data[ix+12]=fish.seed
			data[ix+13]=velocity+.058*b
			data[ix+14]=fish.flex
			data[ix+15]=fish.hue
		if host:
			if eye.distance_squared_to(host_p)<52.:
				host.material_override.set_shader_parameter("guests",touches)
				host.material_override.set_shader_parameter("visitors",mini(count,5))
			else:host.material_override.set_shader_parameter("visitors",0)
		centre=actual/count
		stream=data
		node.multimesh.buffer=data
		teleported=false
		advance=0.

func setup(ambient,terrain):
	sea=ambient
	reef=terrain
	library=JSON.parse_string(FileAccess.get_file_as_string("res://assets/species.json"))
	var routes=JSON.parse_string(FileAccess.get_file_as_string("res://assets/ocean/routes.json"))
	var rng=RandomNumberGenerator.new()
	rng.seed=2197
	for i in library.size():
		library[i]["index"]=i
		records[library[i].key]=library[i]
		habitats[library[i].key]=[]
	for d in routes:
		var shoal=Shoal.new()
		shoal.set_route(d,records[d.k],rng)
		shoal.source_id=runs.size()
		runs.append(shoal)
		habitats[d.k].append(shoal)
		population+=shoal.count
	var hosts=JSON.parse_string(FileAccess.get_file_as_string("res://assets/ocean/hosts.json"))
	for rec in hosts:
		var shoal:Shoal=runs[int(rec.school)]
		if shoal.key!=rec.key:
			push_error("Host manifest does not match school "+str(rec.school))
			continue
		shoal.set_host(self,rec)
		colonies.append(shoal)
	print("Marine life ",library.size()," species / ",population," bodies / ",runs.size()," shoals")

func style_id(row:Dictionary):
	var anim=0.
	match String(row.style):
		"ribbon","eel":anim=1.
		"giant":anim=2.
		"ray":anim=3.
		"flat":anim=4.
		"upright":anim=5.
		"garden":anim=6.
		"cetacean":anim=7.
		"turtle":anim=8.
		"hover","home":anim=9.
	return anim

func skin_for(key:String) -> ShaderMaterial:
	if materials.has(key):return materials[key]
	var row=records[key]
	var mat=ShaderMaterial.new()
	mat.shader=preload("res://gfx/jelly.gdshader") if row.style=="drift" else FishShader
	if row.style=="drift":mat.render_priority=40
	if row.style in ["squid","octopus"]:mat.shader=preload("res://gfx/mantle.gdshader")
	mat.set_shader_parameter("wavefield",sea.wave)
	mat.set_shader_parameter("ocean_noise",sea.noise)
	mat.set_shader_parameter("biology",load("res://assets/ocean/micro.res"))
	if int(row.skin) in [0,50]:mat.set_shader_parameter("fish_tex",load("res://assets/fauna/"+row.model+".webp"))
	mat.set_shader_parameter("motion",Vector4(row.freq,row.amplitude,row.wave,style_id(row)))
	mat.set_shader_parameter("model_length",row.length)
	mat.set_shader_parameter("photophores",row.light)
	mat.set_shader_parameter("skin",int(row.skin))
	if key=="platax_pinnatus":mat.set_shader_parameter("ember_edge",true)
	materials[key]=mat
	return mat
func model_for(key:String) -> Mesh:
	var k=records[key].model
	if not meshes.has(k):
		meshes[k]=load("res://assets/meshes/f_"+k+".res")
	return meshes[k]

func activate(s:Shoal):
	if s.node==null:
		var node=MultiMeshInstance3D.new()
		var mm=MultiMesh.new()
		mm.transform_format=MultiMesh.TRANSFORM_3D
		mm.use_custom_data=true
		mm.mesh=reef.geo("shoal_"+s.key) if s.vortex else model_for(s.key)
		mm.instance_count=s.count
		node.multimesh=mm
		node.material_override=skin_for(s.key)
		if s.vortex:
			var paint=node.material_override.duplicate()
			paint.set_shader_parameter("bait",true)
			paint.set_shader_parameter("shoal_kind",["maiwashi","katakuchi","urumeiwashi","nishin"].find(s.key))
			node.material_override=paint
		node.position=s.anchor
		node.scale=Vector3.ONE*s.length
		node.lod_bias=.62 if s.count<16 else .29
		node.extra_cull_margin=s.length*.6
		node.cast_shadow=1 if (s.length>.29 or s.count<7) and not s.vortex else 0
		add_child(node)
		s.node=node
	s.node.visible=true
	s.active=true
	s.teleported=true
	nearby.append(s)

func reselect(eye:Vector3,instant:bool):
	eye0=eye
	var keep=[]
	for school:Shoal in nearby:
		if school.anchor.distance_to(eye)>school.near_distance+7.:
			school.node.visible=false
			school.active=false
		else:keep.append(school)
	nearby=keep
	awaiting.clear()
	for school:Shoal in runs:
		if school.active:continue
		var dist=school.anchor.distance_to(eye)
		if dist>school.near_distance:continue
		if instant:activate(school)
		else:awaiting.append(school)
	if awaiting:awaiting.sort_custom(func(a,b):return a.anchor.distance_squared_to(eye)>b.anchor.distance_squared_to(eye))

func update(eye:Vector3,dt:float,reset=false):
	frame_number+=1
	school_clock=sea.clock
	if reset or eye.distance_squared_to(eye0)>6.25:reselect(eye,reset)
	if awaiting:
		var cutoff=Time.get_ticks_usec()+800
		while awaiting:
			activate(awaiting.pop_back())
			if Time.get_ticks_usec()>cutoff:break
	visible_animals=0
	shadow_candidates.clear()
	var lit=sea.quality>0 and sea.day>.074 and eye.y>-65.
	for s:Shoal in nearby:
		s.advance+=dt
		var d=eye.distance_to(s.centre)
		s.closeness=d
		var skip=1 if d<9.+s.length*4. else (2 if d<18.+s.length*3. else 4)
		if s.kind=="shoal" and s.count>40:skip=maxi(skip,2)
		if s.vortex:
			skip=1 if d<17. else (2 if d<26. else 4)
			var close=75.
			var hunter=Vector3(0.,200.,0.)
			for other:Shoal in nearby:
				if other.kind!="cetacean":continue
				for f:Fish in other.group:
					var pt=f.p+f.head*(.24*other.length)
					var d2=pt.distance_squared_to(s.centre)
					if d2<close:
						close=d2
						hunter=pt
						s.avoidance=minf(3.4,1.72+other.length*.33)
			if s.hunter.y<10. and hunter.y<10. and not reset:
				s.hunter=s.hunter.lerp(hunter,1.-exp(-dt*6.8))
			else:s.hunter=hunter
		if reset or s.teleported or (frame_number+s.source_id)%skip==0:
			s.simulate(school_clock+s.pass_offset,s.advance,eye,reef,reset)
		if s.node.visible:visible_animals+=s.count
		if lit and s.length>=2.32 and s.kind in ["giant","cetacean","ray"] and d<47.:
			for f:Fish in s.group:
				var dist=f.p.distance_to(eye)
				var r=f.size*s.length
				if dist<34. and f.p.y>-49.:
					var weight=(1.-smoothstep(20.,34.,dist))*smoothstep(2.15,5.6,r)
					if weight>.001:shadow_candidates.append([weight*r/(4.+dist),s,f,r,weight])
	project_shadows(eye)
	if reset:
		last_school_update=school_clock
		for s:Shoal in nearby:s.next_sense=school_clock+.015+fmod(s.source_id*.0611,.153)
	elif school_clock-last_school_update>.009 or school_clock<last_school_update:
		last_school_update=school_clock
		steer_local(eye)

# Limit close-range pair tests to shoals with overlapping bounds. Relative
# motion is predicted slightly ahead so a passing shark splits a school
# before the two meshes meet. Sampling is staggered, motion interpolated.
func steer_local(eye:Vector3):
	var left=4
	var nearby_hunters=[]
	var active_schools=[]
	for s:Shoal in nearby:
		if s.vortex or s.teleported or s.closeness>26.+s.extent+s.length:continue
		if s.length>.72 and s.patrol:nearby_hunters.append(s)
		if s.responsive or s.host:active_schools.append(s)
	for j in active_schools.size():
		var slot=(sensor_cursor+j)%active_schools.size()
		var swarm:Shoal=active_schools[slot]
		if swarm.host or swarm.closeness>22. or swarm.next_sense>school_clock:continue
		swarm.next_sense=school_clock+.114+swarm.tag*.008
		var companions=[]
		var hunters=[]
		for rival:Shoal in active_schools:
			if rival.length>1.46 or rival==swarm:continue
			var radius=rival.extent+swarm.extent+1.44
			if rival.centre.distance_squared_to(swarm.centre)<radius*radius:companions.append(rival)
		for adult:Shoal in nearby_hunters:
			if adult.length<swarm.length*1.74 or adult==swarm:continue
			var radius=adult.extent+swarm.extent+adult.length*.68+3.5
			if adult.centre.distance_squared_to(swarm.centre)<radius*radius:hunters.append(adult)
		var near_player=swarm.centre.distance_squared_to(eye)<100.
		for f:Fish in swarm.group:
			var len_m=swarm.length*f.size
			var p=f.p+f.head*swarm.speed*.22-f.drift*.16
			var correction=Vector3.ZERO
			var pulse=.0
			for big:Shoal in hunters:
				for animal:Fish in big.group:
					var length_m=big.length*animal.size
					var r=clampf(.42+length_m*.37,.56,3.6)
					var rel=p-animal.p-animal.head*minf(.82,big.speed*.23)
					var h=rel.dot(animal.head)
					var nearest=rel-animal.head*clampf(h,-length_m*.33,length_m*.46)
					var dist=nearest.length_squared()
					if dist>r*r:continue
					var extent=sqrt(dist)
					var outside=nearest/maxf(.001,extent)
					var impact=smoothstep(r,r*.17,extent)
					var slip=animal.head.cross(Vector3.UP)
					var side=1. if f.seed<.5 else -1.
					var evade=(outside+slip*.22*side+animal.head*.16).normalized()
					correction+=evade*impact*(r*.69+.15)
					pulse=maxf(pulse,impact)
			var personal=.85*len_m+.036
			if swarm.count<=24 or near_player:
				for other:Fish in swarm.group:
					if f==other:continue
					var gap=f.p-other.p
					var dist=gap.length_squared()
					if dist>personal*personal:continue
					var reach=sqrt(dist)
					if reach<.0001:continue
					var n=gap/reach
					var spacing=personal*(.56+.42*absf(f.head.dot(n)))
					if reach<spacing:correction+=n*(spacing-reach)*.64
			for adjacent:Shoal in companions:
				var range_m=.75*(len_m+adjacent.length)+.16
				if p.distance_squared_to(adjacent.centre)>(adjacent.extent+range_m+.7)**2:continue
				for other:Fish in adjacent.group:
					var rel=p-other.p-other.head*adjacent.speed*.22
					var dist=rel.length_squared()
					if dist>range_m*range_m or dist<.000001:continue
					var d=sqrt(dist)
					var n=rel/d
					var support=len_m*(.19+.34*absf(n.dot(f.head)))+adjacent.length*other.size*(.19+.34*absf(n.dot(other.head)))+.08
					if d<support:
						correction+=n*(support-d)*.85
						pulse=maxf(pulse,.55*smoothstep(support,.0,d))
			f.steer=correction.limit_length(.25+len_m*.47+pulse*1.39)
			f.alarm=pulse
			if pulse>.095:local_responses+=1
		left-=1
		if left<=0:
			sensor_cursor=(slot+1)%active_schools.size()
			break

# Approximate the missing sunlight under a swimming animal as the extrusion
# of a projected ellipsoid. Its basis and end plane are constant for a frame.
func project_shadows(eye:Vector3):
	var count=mini(4,shadow_candidates.size())
	if count!=shadow_count:
		sea.water.set_shader_parameter("shadow_bodies",count)
		shadow_count=count
	if count<1:return
	if shadow_x.is_empty():
		shadow_x.resize(4)
		shadow_y.resize(4)
		shadow_cap.resize(4)
	if shadow_candidates.size()>4:shadow_candidates.sort_custom(func(a,b):return a[0]>b[0])
	var sun:Vector3=sea.sun_dir
	for i in count:
		var row=shadow_candidates[i]
		var s:Shoal=row[1]
		var f:Fish=row[2]
		var r:float=row[3]
		var ray=s.kind=="ray"
		var axis=f.head.cross(Vector3.UP).normalized() if ray else f.head
		var long_radius=r*(.62 if ray else .414)
		var short_radius=r*(.207 if ray else (.101 if s.kind=="giant" and s.key!="rhincodon_typus" else .122))
		var dc=eye-(f.p+f.head*r*(.125 if ray else .088))
		var tilt=axis.dot(sun)
		var major=axis-sun*tilt
		var plane_length=major.length()
		if plane_length<.0001:major=sun.cross(Vector3.RIGHT)
		major=major.normalized()
		var minor=major.cross(sun).normalized()
		var width=sqrt(pow(plane_length*long_radius,2.)+pow(tilt*short_radius,2.))
		var cap=sun-major*(tilt*plane_length*(long_radius*long_radius-short_radius*short_radius)/(width*width))
		major/=width
		minor/=short_radius
		shadow_x[i]=Vector4(major.x,major.y,major.z,dc.dot(major))
		shadow_y[i]=Vector4(minor.x,minor.y,minor.z,dc.dot(minor))
		shadow_cap[i]=Vector4(cap.x,cap.y,cap.z,dc.dot(cap))
		# Fade the weakest shadow at priority ties to avoid a pop as two
		# animals trade the last available slot.
		var blend=1.
		if shadow_candidates.size()>4:
			blend=smoothstep(.0,.22,1.-shadow_candidates[4][0]/maxf(.0001,row[0]))
		shadow_density[i]=row[4]*blend
	sea.water.set_shader_parameter("body_u",shadow_x)
	sea.water.set_shader_parameter("body_v",shadow_y)
	sea.water.set_shader_parameter("body_cap",shadow_cap)
	sea.water.set_shader_parameter("body_alpha",shadow_density)

func local_home(key:String,eye:Vector3,use_wild=false):
	var best=null
	var best_distance=1e9
	if not habitats.has(key):return null
	for s:Shoal in habitats[key]:
		if s.zone=="*" and not use_wild:continue
		var d=eye.distance_squared_to(s.centre if s.active else s.anchor)
		if d<best_distance:
			best=s
			best_distance=d
	return best

func line_of_sight(a:Vector3,b:Vector3) -> bool:
	var delta=b-a
	var dist=delta.length()
	if reef.wreck and reef.wreck.occludes(a,b):return false
	if a.y<-100. and reef.thermal.occludes(a,b):return false
	if a.z>404. and reef.stations.occludes(a,b):return false
	var n=ceili(dist/.62)
	for i in range(1,n):
		var p=a+delta*(float(i)/n)
		if reef.floor_at(p.x,p.z)>p.y:return false
	for rock in reef.far_rocks:
		var radius:Vector3=rock[1]
		var c:Vector3=rock[0]
		if c.distance_squared_to(a)>(dist+radius.length())**2:continue
		var rel=(a-c).rotated(Vector3.UP,-rock[2])/radius
		var dir=delta.rotated(Vector3.UP,-rock[2])/radius
		var t=clampf(-rel.dot(dir)/maxf(.0001,dir.length_squared()),.02,.96)
		if (rel+t*dir).length_squared()<.86:return false
	return true

func observer_target(s:Shoal,eye:Vector3,last_index:int):
	# Maintain the identity of the followed swimmer across turns. Reacquire
	# only after the terrain breaks the sight line or the animal dives away.
	if not s.active:return -1
	if s.vortex:
		return s.count/2 if last_index<0 else mini(last_index,s.count-1)
	if last_index>=0 and last_index<s.count:
		var old=s.group[last_index].p
		if old.distance_squared_to(eye)>.28 and line_of_sight(eye,old):return last_index
	var score=1e8
	var id=0
	for j in s.count:
		var p=s.group[j].p
		var d=p.distance_squared_to(eye)
		if d<.25 or d>=score:continue
		if line_of_sight(eye,p):
			id=j
			score=d
	return id

func identify(camera:Camera3D,loose=false):
	var a=camera.global_position
	var ray=-camera.global_basis.z
	var best_cost=1e8
	var mark={}
	var scale=tan(deg_to_rad(camera.fov*.5))
	var limit=(.138 if loose else .083)*scale
	for s:Shoal in nearby:
		if not s.node.visible:continue
		var centre=s.centre-a
		if centre.dot(ray)<-4.-s.length:continue
		if centre.length()>minf(63.,12.+s.length*17.):continue
		if centre.cross(ray).length()>maxf(1.,s.length)*sqrt(s.count)*1.45+centre.length()*.28+3.:continue
		for fish:Fish in s.group:
			var len_m=fish.size*s.length
			var to=fish.p-a
			var dist=to.dot(ray)
			if dist<.12 or dist>clampf(5.+len_m*19.,7.,48.):continue
			var tangent=fish.head-ray*ray.dot(fish.head)
			if s.kind in ["upright","drift"] or s.key=="magnapinna":tangent=Vector3.UP-ray*ray.y
			var wide=to-ray*dist
			var edge=clampf(-wide.dot(tangent)/maxf(.0001,tangent.length_squared()),-len_m*.36,len_m*.38)
			var err=maxf(0.,(wide+tangent*edge).length()-len_m*(.32 if s.kind in ["ray","turtle","drift","octopus"] else .118))/dist
			if err>limit:continue
			var cost=err*.95+dist*.0016+wide.length()/dist*.034
			if following==s.key and err<limit*.51:cost-=minf(.016,limit*.36)
			if cost>=best_cost or not line_of_sight(a,fish.p):continue
			best_cost=cost
			mark={"key":s.key,"p":fish.p,"at":to.length(),"length":len_m,"direction":fish.head,"quality":err,"count":s.count,"run":s.source_id,"zone":s.zone,"individual":fish}
	return mark


# Analytic clearance around the largest moving bodies. The axes follow each
# swimmer. Push towards the nearest part of the surface so glancing contact
# slides naturally and a passing whale does not carry the player with its snout.
func outside_body(rel:Vector3,centre:Vector3,axes:Vector3)->Vector3:
	var p=rel-centre
	var q=p/axes
	if q.length_squared()>=1.:return rel
	var normal=(q/axes).normalized()
	if normal.length_squared()<.5:normal=Vector3.BACK
	var local=normal/axes
	var a=local.length_squared()
	var b=q.dot(local)
	var dist=(sqrt(maxf(0.,b*b+a*(1.-q.length_squared())))-b)/a
	return rel+normal*(dist+.001)

func clearance(body:Fish,s:Shoal,p:Vector3)->Vector3:
	var length_m=body.size*s.length
	var difference=p-body.p
	var head=body.head
	var side=head.cross(Vector3.UP).normalized()
	var up=side.cross(head)
	var q=Vector3(difference.dot(head),difference.dot(up),difference.dot(side))/length_m
	var radius=.214/length_m
	var r=Vector3.ONE*radius
	var l=q
	if s.kind=="ray":
		l=outside_body(l,Vector3(.16,.003,0.),Vector3(.353,.142,.293)+r)
		# Tips sweep above and below the shoulder. Sample the travelling wave
		# on the near wing rather than barring the entire span of water.
		var span=.77 if s.key=="mobula_birostris" else (.71 if s.key=="mobula_alfredi" else .392)
		if absf(l.z)<span+radius:
			var wing=clampf(absf(l.z),.0,span)
			var phase=school_clock*records[s.key].freq*TAU*(.91+.18*body.seed)+TAU*body.seed
			var bend=sin(phase-wing*2.42+(.5-l.x)*2.46)*.62*smoothstep(.041,span,wing)
			var at=Vector3(.08-.14*wing/span,wing*sin(bend),l.z)
			l=outside_body(l,at,Vector3(.26-.17*wing/span,.047,.08)+r)
	elif s.kind=="turtle":
		l=outside_body(l,Vector3(-.065,.0,0.),Vector3(.459,.208,.313)+r)
		l=outside_body(l,Vector3(.34,.034,0.),Vector3(.162,.127,.12)+r)
	elif s.key=="mola_mola":
		l=outside_body(l,Vector3(.0,-.013,0.),Vector3(.51,.349,.122)+r)
	elif s.kind=="squid":
		l=outside_body(l,Vector3(.221,.0,0.),Vector3(.278,.067,.087)+r)
	else:
		var mammal=s.kind=="cetacean"
		var shark=s.kind=="giant"
		var thick=.12 if mammal or s.key=="rhincodon_typus" else (.093 if shark else .137)
		var depth=.14 if mammal else (.115 if shark else .159)
		l=outside_body(l,Vector3(.121,-.003,0.),Vector3(.411,depth,thick)+r)
		l=outside_body(l,Vector3(.33,.0,0.),Vector3(.19,depth*.81,thick*.94)+r)
		if s.key=="sphyrna_mokarran":l=outside_body(l,Vector3(.423,.013,0.),Vector3(.104,.06,.201)+r)
		# Approximate tail displacement with the same frequency and seed used
		# by the vertex animation. The caudal fin moves up on cetaceans.
		if l.x<.035+radius:
			var phase=school_clock*records[s.key].freq*TAU*(.91+.18*body.seed)+TAU*body.seed
			var u=clampf(.5-l.x,.53,1.)
			var swing=records[s.key].amplitude*(.018+.161*pow(u,3.))*sin(phase-u*(5.4 if mammal else TAU/records[s.key].wave))
			var centre=Vector3(-.285,swing if mammal else 0.,0. if mammal else swing)
			l=outside_body(l,centre,Vector3(.251,.101 if mammal else .076,.084)+r)
			centre.x=-.414
			l=outside_body(l,centre,(Vector3(.11,.068,.157) if mammal else Vector3(.103,.144,.052))+r)
	var shift=(l-q)*length_m
	return p+head*shift.x+up*shift.y+side*shift.z

func keep_clear(p:Vector3)->Vector3:
	var result=p
	for s:Shoal in nearby:
		if s.length<1. or s.vortex or s.kind in ["drift","ribbon","eel","octopus","flat"]:continue
		if s.closeness>3.2+s.length*(sqrt(s.count)*1.74+.78):continue
		for a in s.group:
			if a.p.distance_squared_to(result)>pow(s.length*1.10+.36,2.):continue
			result=clearance(a,s,result)
	return result

