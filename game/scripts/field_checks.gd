extends RefCounted
## Use real schools, terrain, anatomical scales, and the actual photographic
## picker to prove that every catalogued animal can be identified in the field.
const Report=preload("res://scripts/survey.gd")
var g
var base_path=""
var found={}
var missed=[]
var samples=0
var taken=0
var elapsed=0
var shots={}
func opportunity(s,min_distance=1.52):
	if s.group.is_empty():return {}
	var i0=s.count/2 if s.vortex else 0
	var f=s.group[i0]
	for j in mini(5,s.count):
		f=s.group[(i0+j)%s.count]
		var p=f.p
		var side=f.head.cross(Vector3.UP)
		if side.length_squared()<.002:side=Vector3.RIGHT
		side=side.normalized()
		# A telephoto close-up, a medium-wide broadside and a shot from above.
		var reach=clampf(maxf(min_distance,s.length*1.56),min_distance,36.)
		for angle in [0.,PI,.667,-.667,2.49,-2.49]:
			var q=p+side.rotated(Vector3.UP,angle)*reach+Vector3.UP*(reach*(.11 if angle>=0. else .51))
			g.reef.refresh(q)
			var a=g.reef.safe_position(q)
			var delta=p-a
			if a.distance_to(q)>reach*.813 or delta.length()<.43:continue
			if absf(delta.normalized().y)>.993:continue
			g.cam.position=a
			g.cam.look_at(p,Vector3.UP)
			g.cam.fov=31. if s.length<.368 else 64.
			samples+=1
			var aim=g.fauna.identify(g.cam,true)
			if aim and aim.key==s.key:
				return {"p":a,"pitch":g.cam.rotation.x,"yaw":g.cam.rotation.y,"range":aim.at,"fov":g.cam.fov,"school":s.source_id,"t":g.sea.clock}
	return {}
func repeat_shot(key,proof):
	g.sea.clock=proof.t
	g.set_pose(proof.p,proof.pitch,proof.yaw)
	g.cam.fov=proof.fov
	g.fauna.update(g.cam.position,.19)
	if g.fauna.identify(g.cam,true).get("key","")==key:return true
	var s=g.fauna.runs[proof.school]
	if s.active:
		var slot=g.fauna.observer_target(s,g.eye,-1)
		if slot<0:return false
		var p=s.group[slot].p
		if g.cam.position.distance_to(p)<.41:return false
		g.cam.look_at(p,Vector3.UP)
		if g.fauna.identify(g.cam,true).get("key","")==key:
			proof.pitch=g.cam.rotation.x
			proof.yaw=g.cam.rotation.y
			return true
	return false
func run(game,path):
	g=game
	base_path=path
	elapsed=Time.get_ticks_msec()
	var fauna=g.fauna
	var marks={}
	for m in Report.MISSIONS:
		for key in m[2]:marks[key]=true
	for row in Report.SITES:
		var point=row[3]
		g.sea.clock=1.43
		g.set_pose(point,deg_to_rad(row[4]),deg_to_rad(row[5]))
		var visible=0
		for s in fauna.nearby:
			if s.zone!=row[0] or found.has(s.key):continue
			var proof=opportunity(s)
			if proof:
				found[s.key]=proof
				visible+=1
		g.cam.position=point
		print("TEST ",row[0],"   ",visible," verified. Total ",found.size())
		await RenderingServer.frame_post_draw
	# Long trips, hiding garden eels and open water can require travel.
	for animal in fauna.library:
		if found.has(animal.key):continue
		for s in fauna.habitats[animal.key]:
			if found.has(s.key):break
			if s.zone=="*":continue
			for i in 5:
				g.sea.clock=[1.43,7.,16.,28.,47.][i]
				g.set_pose(s.anchor+Vector3(0.,.43,1.93),0.,0.)
				var proof=opportunity(s)
				if proof:
					found[s.key]=proof
					break
		if not found.has(animal.key):missed.append(animal.key)
		await RenderingServer.frame_post_draw
	for k in marks:
		if found.has(k):taken+=1
	# Validate again from the candidate position, allowing the active cells,
	# terrain following, garden eel retreat and evasive behavior to update.
	var revisit=[]
	for key in found:
		var proof=found[key]
		if not repeat_shot(key,proof):
			var ok=false
			for s in fauna.habitats[key]:
				if ok or s.zone=="*":continue
				for t in [3.,9.,14.,19.74]:
					g.sea.clock=t
					g.set_pose(s.anchor+Vector3(0.,1.4,2.26),0.,0.)
					if not s.active:continue
					var next=opportunity(s,clampf(1.9+s.length*2.,2.46,6.))
					if next and repeat_shot(key,next):
						print("FIELD reacquired ",key," after swimming to ",next.p)
						found[key]=next
						ok=true
						break
			if not ok:revisit.append(key)
		samples+=1
		if samples%15==0:await RenderingServer.frame_post_draw
	print("FIELD recheck after approaching ",found.size()," missed=",revisit)
	missed.append_array(revisit)
	var f=FileAccess.open(base_path+g.opts.get("prefix","")+"field.json",FileAccess.WRITE)
	if f:
		f.store_string(JSON.stringify(found,"\t"))
		f.close()
	print("FIELD verified ",found.size(),"/",fauna.library.size()," mission targets ",taken,"/",marks.size()," sample frames ",samples," missed ",missed," elapsed ",Time.get_ticks_msec()-elapsed," ms")
	g.get_tree().quit(0 if missed.is_empty() else 1)
