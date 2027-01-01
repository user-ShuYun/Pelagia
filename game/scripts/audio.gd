extends Node
## Ogg streams embedded in the PCK. The score, the shallows, and the
## abyss crossfade independently, with a separate current tied to velocity.
const LOOPS=["theme","water","abyss","swim","spring"]
const VOLUMES={"hover":.19,"back":.33,"select":.35,"found":.53,"switch":.31,"complete":.53,"sonar":.5,"dive":.60,"click":.68,"breath0":.26,"breath1":.23,"breath2":.28}
const SOUNDS_3D=["song_a","song_b","low_call","biosonar","whistle","orca","steel","motor","reef_snaps","swish"]
var voices=[]
var next_call=3.
var next_room=6.
var next_pass=.37
var song_index=0
var domain
var bands={}
var clips={}
var blend={}
var music=.44
var effects=.71
signal exhaled
var breath=3.8
var next_breath=0
var hover_timer=0.
var bus="Pelagia"
var cam
var rng=RandomNumberGenerator.new()
var ducks=0.

func setup(camera,world):
	cam=camera
	domain=world
	rng.seed=3336
	if AudioServer.get_bus_index(bus)<0:
		AudioServer.add_bus()
		var ix=AudioServer.bus_count-1
		AudioServer.set_bus_name(ix,bus)
		AudioServer.set_bus_send(ix,"Master")
		var limiter=AudioEffectLimiter.new()
		limiter.ceiling_db=-1.
		limiter.threshold_db=-2.
		AudioServer.add_bus_effect(ix,limiter)
	for file in LOOPS+VOLUMES.keys()+SOUNDS_3D:
		var data=FileAccess.get_file_as_bytes("res://assets/audio/"+file+".pdat")
		if data.size()<1024:continue
		var stream=AudioStreamOggVorbis.load_from_buffer(data)
		if not stream:continue
		stream.loop=file in LOOPS
		clips[file]=stream
		if stream.loop:
			var player=AudioStreamPlayer.new()
			player.stream=stream
			player.bus=bus
			player.volume_db=-80.
			add_child(player)
			bands[file]=player
			blend[file]=0.
			player.play()
func preferences(prefs):
	music=prefs.music
	effects=prefs.effects
func play(key:String):
	if not key in clips or effects<.001:return
	if key=="hover":
		if hover_timer>0.:return
		hover_timer=.088
	elif key in ["complete","sonar","dive"]:ducks=1.8
	var player=AudioStreamPlayer.new()
	add_child(player)
	player.bus=bus
	player.stream=clips[key]
	player.volume_db=linear_to_db(VOLUMES.get(key,.35)*effects)
	if key.begins_with("breath") or key=="click":player.pitch_scale=rng.randf_range(.88,1.1)
	player.finished.connect(player.queue_free)
	player.play()
func change(key:String,amp:float,dt:float,rate=2.4):
	if not key in bands:return
	var value=lerpf(blend[key],amp,1.-exp(-dt*rate))
	if absf(amp-value)<.00012:value=amp
	blend[key]=value
	bands[key].volume_db=linear_to_db(maxf(.00003,value))
func advance(dt,mode,depth,speed):
	update_voices(dt,mode)
	var deep=smoothstep(15.,72.,depth)
	var play_mode=mode=="play"
	var in_water=play_mode or mode=="title"
	var vol=effects*(1. if play_mode else (.67 if mode=="title" else .29))
	var song=music*(1.07 if mode=="title" else (.83 if play_mode else .65))
	var vent=1.-smoothstep(4.,25.,cam.position.distance_to(Vector3(111.,-142.,108.)))
	hover_timer=maxf(0.,hover_timer-dt)
	ducks=maxf(0.,ducks-dt)
	change("theme",song*(1.-.27*deep)*(.73 if ducks>.3 else 1.),dt,1.87)
	change("water",vol*.48*(1.-deep),dt)
	change("abyss",vol*.61*deep,dt)
	change("spring",vol*.57*vent,dt)
	change("swim",effects*speed*.43 if play_mode else .0,dt,4.)
	if in_water and play_mode:
		breath-=dt*(1.+speed*.54)
		if breath<=0.:
			play("breath"+str(next_breath))
			exhaled.emit()
			next_breath=(next_breath+1+rng.randi_range(0,1))%3
			breath=rng.randf_range(7.2,11.6)


# Independent 3-D emitters. The hydrophone follows a moving animal by
# reference so the stereo image pans naturally as either listener turns.
func release_voices():
	for v in voices:
		if is_instance_valid(v[0]):v[0].queue_free()
	voices.clear()
	next_call=rng.randf_range(1.24,4.86)
	next_room=rng.randf_range(1.18,4.46)
	next_pass=.53

func emit_at(key:String,origin:Vector3,amplitude:float,distance:float,source=null):
	if effects<=.001 or not clips.has(key) or voices.size()>=5:return null
	var speaker=AudioStreamPlayer3D.new()
	add_child(speaker)
	speaker.bus=bus
	speaker.stream=clips[key]
	speaker.global_position=origin
	speaker.attenuation_model=AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	speaker.attenuation_filter_cutoff_hz=6890.
	speaker.attenuation_filter_db=-11.
	speaker.panning_strength=.68
	speaker.unit_size=distance
	speaker.max_distance=distance*6.
	speaker.max_db=linear_to_db(amplitude*effects)
	speaker.volume_db=linear_to_db(amplitude*effects)
	speaker.pitch_scale=rng.randf_range(.929,1.065)
	speaker.finished.connect(speaker.queue_free)
	speaker.play()
	voices.append([speaker,source,amplitude,key])
	return speaker

func wildlife():
	var point=cam.global_position
	var candidates=[]
	var weight=0.
	for s in domain.nearby:
		if s.kind!="cetacean":continue
		var range0=clampf(s.length*6.7,33.,117.)
		var near=null
		var best=range0
		for f in s.group:
			var d=point.distance_to(f.p)
			if d<best:near=f;best=d
		if near:
			weight+=.24+1.-best/range0
			candidates.append([s.key,near,weight])
	if not candidates:return false
	var draw=rng.randf_range(.0,weight)
	for item in candidates:
		if draw>item[2]:continue
		var animal=item[1]
		match item[0]:
			"megaptera_novaeangliae":
				emit_at(["song_a","song_b"][song_index],animal.p,.52,31.,animal)
				song_index=1-song_index
				next_call=rng.randf_range(15.,26.)
			"balaenoptera_musculus":
				emit_at("low_call",animal.p,.59,43.,animal)
				next_call=rng.randf_range(18.,32.)
			"orcinus_orca":
				emit_at("orca",animal.p,.48,23.,animal)
				next_call=rng.randf_range(8.7,19.)
			_:
				emit_at("biosonar" if rng.randf()<.62 else "whistle",animal.p,.335,16.,animal)
				next_call=rng.randf_range(5.1,14.)
		return true
	return false

func update_voices(dt:float,mode:String):
	for i in range(voices.size()-1,-1,-1):
		var entry=voices[i]
		var speaker=entry[0]
		if not is_instance_valid(speaker) or speaker.is_queued_for_deletion():
			voices.remove_at(i)
			continue
		speaker.stream_paused=mode!="play"
		if entry[1]!=null:speaker.global_position=entry[1].p
		speaker.volume_db=linear_to_db(maxf(.00001,entry[2]*effects))
		speaker.max_db=speaker.volume_db
	if mode!="play" or effects<.0001:return
	next_call-=dt
	next_room-=dt
	next_pass-=dt
	var eye=cam.global_position
	if next_call<=.0:
		if not wildlife():next_call=1.38
	if next_room<=.0:
		var iron=Vector3(-47.6,-18.,69.9)
		var boat=Vector3(-236.2,-18.2,478.)
		if eye.distance_to(iron)<31.:
			emit_at("steel",iron+Vector3(.0,.0,rng.randf_range(-8.,7.)),.284,16.)
			next_room=rng.randf_range(13.,21.)
		elif eye.distance_to(boat)<36.:
			emit_at("motor",boat,.199,13.)
			next_room=rng.randf_range(7.7,18.)
		elif eye.y> -26. and eye.y-domain.reef.floor_at(eye.x,eye.z)<10.:
			var bed=eye+Vector3(rng.randf_range(-5.,5.),0.,rng.randf_range(-6.,6.))
			bed.y=domain.reef.floor_at(bed.x,bed.z)+.35
			emit_at("reef_snaps",bed,.147,6.)
			next_room=rng.randf_range(5.,11.)
		else:next_room=2.2
	if next_pass<=.0:
		next_pass=.31
		for school in domain.nearby:
			if school.vortex and eye.distance_to(school.centre)<7.4:
				emit_at("swish",school.centre,.328,5.)
				next_pass=3.5
				break
			if school.length<1.74 or school.kind in ["drift","ribbon","octopus","squid","flat"]:continue
			for f in school.group:
				if eye.distance_to(f.p)<clampf(school.length*.49,2.52,7.61):
					emit_at("swish",f.p,.188,4.,f)
					next_pass=5.8
					break
			if next_pass>.5:break

