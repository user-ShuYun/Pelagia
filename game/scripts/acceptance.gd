extends RefCounted
## Deterministic integration test, invoked only by the explicit -- test option.
const Report=preload("res://scripts/survey.gd")
var errors=[]
var g
var checks=0
var base=""
var min_coverage=1.
var ignored=0
func check(state,reason):
	checks+=1
	if not state:
		errors.append(reason)
		push_error("QA "+reason)
func render(tag=""):
	g.hud.advance(.017)
	g.fade=0.
	g.flash=0.
	await RenderingServer.frame_post_draw
	if tag:g.get_viewport().get_texture().get_image().save_png(base+tag+".png")
func press(code):
	var ev=InputEventKey.new()
	ev.keycode=code
	ev.pressed=true
	g.hud.handle(ev)
func joy(id:int,down=true):
	var ev=InputEventJoypadButton.new()
	ev.device=0
	ev.button_index=id
	ev.pressed=down
	g.pad.route(ev)
func axis(id:int,amount:float):
	var ev=InputEventJoypadMotion.new()
	ev.device=0
	ev.axis=id
	ev.axis_value=amount
	g.pad.route(ev)
func reef_checks():
	var sea=g.sea
	var old=g.eye
	var old_yaw=g.yaw
	var old_pitch=g.pitch
	var shallow=Vector3(.0,-1.82,8.)
	g.set_pose(shallow,.226,-.23)
	await render()
	var f0=sea.mirror_frame
	check(sea.shell.material_override.get_shader_parameter("mirror_weight")>.94,"Shallow sight line sees reflected world")
	check(sea.mirror_camera.global_position.is_equal_approx(Vector3(shallow.x,-shallow.y,shallow.z)),"Reflected eye origin")
	check(absf(sea.mirror_camera.global_basis.determinant()-1.)<.0001,"Reflected camera orientation")
	check((sea.mirror_camera.cull_mask & sea.shell.layers)==0,"Exclude shell from reflection")
	g.move_world(.025)
	await render()
	check(sea.mirror_frame>f0,"Reflection refreshed")
	var image=sea.mirror_view.get_texture().get_image()
	check(image!=null and image.get_width()>=512 and image.get_height()>=280,"Off-screen reflection extent")
	if image:
		var lo=1.e4
		var hi=-.1
		for x in range(8,image.get_width(),16):
			for y in range(8,image.get_height(),16):
				var l=image.get_pixel(x,y).get_luminance()
				lo=minf(lo,l)
				hi=maxf(hi,l)
		check(hi>.043 and hi-lo>.03,"Reflection buffer has different brightnesses")
	g.change_pref("quality",-1)
	check(sea.mirror_view.render_target_update_mode==SubViewport.UPDATE_DISABLED,"Economy skips reflected geometry")
	g.change_pref("quality",1)
	g.cam.rotation.x=-1.33
	sea.update_ocean(0.,true)
	check(sea.shell.material_override.get_shader_parameter("mirror_weight")==0.,"Downward view skips reflection")
	g.set_pose(Vector3(-18.,-23.,-102.),.67,.04)
	check(sea.mirror_view.render_target_update_mode==SubViewport.UPDATE_DISABLED,"Deep view skips reflection")
	check(g.fauna.colonies.size()==17,"Anemone host count")
	for s in g.fauna.colonies:
		var claim=s.host_p
		check(s.host!=null and s.host.mesh and s.host.material_override,"Anemone geometry and shader "+s.key)
		check(claim.y>g.reef.floor_at(claim.x,claim.z)-.064,"Host attached above floor "+s.key)
		check(claim.distance_to(s.anchor)<1.77,"Host in home range "+s.key)
		var far=claim+Vector3(.8,1.,2.9)
		var close=claim+Vector3(.0,.32,.25)
		g.set_pose(far,-.15,.0)
		var t=sea.clock
		check(s.active and s.group.size()<=5,"Residents and host "+s.key)
		s.simulate(t,0.,far,g.reef,true)
		check(s.refuge<.01,"Residents explore "+s.key)
		s.simulate(t,0.,close,g.reef,true)
		check(s.refuge>.9,"Residents retreat "+s.key)
		var hidden=0.
		for f in s.group:hidden+=f.p.y
		check(s.host.material_override.get_shader_parameter("visitors")==s.group.size(),"Tentacle interaction count "+s.key)
		s.simulate(t,0.,far,g.reef,true)
		var exposed=0.
		for f in s.group:exposed+=f.p.y
		check(exposed>hidden+.045*s.group.size(),"Move out from cover "+s.key)
		if s.source_id%3==0:await render()
	g.set_pose(Vector3(436.,-4.46,-80.),-.04,.03)
	var before=g.fauna.local_responses
	for i in 93:
		sea.update_ocean(1./36.)
		g.fauna.update(g.eye,1./36.)
		if i%23==0:await render()
	check(g.fauna.local_responses>before,"Anticipatory separation among nearest fish")
	var finite=true
	for s in g.fauna.nearby:
		for f in s.group:
			if not f.p.is_finite() or not f.head.is_finite() or f.drift.length()>2.5:finite=false
	check(finite,"Bounded fish displacements")
	g.set_pose(old,old_pitch,old_yaw)

func controller_checks():
	g.resume()
	axis(JOY_AXIS_LEFT_X,.11)
	check(not g.pad.active,"Idle controller keeps keyboard prompts")
	axis(JOY_AXIS_LEFT_Y,-.87)
	check(g.pad.active and g.pad.swim().y<-.6 and g.pad.swim().y>-.99,"Controller analogue input")
	axis(JOY_AXIS_LEFT_Y,.09)
	check(g.pad.swim().is_zero_approx(),"Radial deadzone")
	axis(JOY_AXIS_LEFT_Y,-1.)
	joy(JOY_BUTTON_LEFT_STICK)
	g.pad.advance(.05)
	var start=g.eye
	g.navigate(.08)
	check(start.distance_to(g.eye)>.09 and g.pad.sprint,"Left stick sprint")
	axis(JOY_AXIS_LEFT_Y,0.)
	joy(JOY_BUTTON_RIGHT_SHOULDER)
	check(g.pad.lift()==1,"Ascend")
	joy(JOY_BUTTON_RIGHT_SHOULDER,false)
	joy(JOY_BUTTON_LEFT_SHOULDER)
	check(g.pad.lift()==-1,"Descend")
	joy(JOY_BUTTON_LEFT_SHOULDER,false)
	axis(JOY_AXIS_RIGHT_X,.84)
	var angle=g.yaw
	g.pad.advance(.064)
	check(g.yaw!=angle,"Controller yaw")
	axis(JOY_AXIS_RIGHT_X,0.)
	axis(JOY_AXIS_TRIGGER_LEFT,.84)
	check(g.telephoto,"Controller telephoto")
	g.lens_zoom=2.
	joy(JOY_BUTTON_DPAD_UP)
	check(g.lens_zoom>2.1,"Controller zoom in")
	joy(JOY_BUTTON_DPAD_DOWN)
	check(absf(g.lens_zoom-2.)<.01,"Controller zoom out")
	var prev=g.clean
	joy(JOY_BUTTON_B)
	check(g.clean!=prev,"Controller clean view")
	joy(JOY_BUTTON_B)
	axis(JOY_AXIS_TRIGGER_LEFT,.29)
	check(g.telephoto,"Trigger hysteresis")
	axis(JOY_AXIS_TRIGGER_LEFT,0.)
	check(not g.telephoto,"Release trigger")
	var pictures=g.logbook.pages.size()
	axis(JOY_AXIS_TRIGGER_RIGHT,.91)
	axis(JOY_AXIS_TRIGGER_RIGHT,.98)
	await render()
	await render()
	check(g.logbook.pages.size()==pictures+1,"One exposure per trigger press")
	axis(JOY_AXIS_TRIGGER_RIGHT,0.)
	joy(JOY_BUTTON_BACK)
	check(g.mode=="album","Controller opens gallery")
	await render()
	var idx=g.hud.album_index
	joy(JOY_BUTTON_DPAD_LEFT)
	check(g.hud.album_index!=idx,"Controller gallery browsing")
	joy(JOY_BUTTON_B)
	joy(JOY_BUTTON_DPAD_RIGHT)
	await render()
	check(g.mode=="guide" and g.hud.selection,"Controller guide")
	axis(JOY_AXIS_RIGHT_X,.92)
	var previous=g.hud.spin
	g.pad.advance(.06)
	check(g.hud.spin>previous,"Controller rotates specimen")
	var page=g.hud.book_page
	joy(JOY_BUTTON_RIGHT_SHOULDER)
	check(g.hud.book_page!=page,"Controller guide next page")
	joy(JOY_BUTTON_B)
	joy(JOY_BUTTON_Y)
	check(g.mode=="tasks","Controller missions")
	var task=g.hud.mission_pick
	joy(JOY_BUTTON_DPAD_RIGHT)
	check(g.hud.mission_pick==posmod(task+9,Report.MISSIONS.size()),"Controller chapter selection")
	joy(JOY_BUTTON_B)
	joy(JOY_BUTTON_DPAD_LEFT)
	check(g.mode=="map","Controller map")
	var dest=g.hud.location
	joy(JOY_BUTTON_DPAD_LEFT)
	check(g.hud.location==(dest+9)%18,"Controller flip map")
	joy(JOY_BUTTON_B)
	joy(JOY_BUTTON_START)
	await render()
	check(g.mode=="pause" and g.pad.swim()==Vector2.ZERO,"Controller pause")
	joy(JOY_BUTTON_DPAD_DOWN)
	await render()
	check(g.hud.hot=="map","Controller menu selection")
	joy(JOY_BUTTON_A)
	check(g.mode=="map","Controller selection confirm")
	joy(JOY_BUTTON_B)
	g.open_menu("settings")
	var exposed=g.logbook.prefs.exposure
	joy(JOY_BUTTON_DPAD_DOWN)
	joy(JOY_BUTTON_DPAD_LEFT)
	check(g.logbook.prefs.exposure<exposed,"Controller settings")
	joy(JOY_BUTTON_DPAD_RIGHT)
	joy(JOY_BUTTON_START)
	check(g.mode=="play","Controller resume")
	joy(JOY_BUTTON_DPAD_DOWN)
	check(g.touring,"Controller auto tour")
	axis(JOY_AXIS_LEFT_X,.82)
	check(not g.touring,"Controller takes over")
	g.pad.connection(0,false)
	check(g.mode=="pause" and not g.pad.active and not g.pad.sprint,"Disconnect pauses play")
	g.resume()
func click(id):
	for z in g.hud.zones:
		if z[1]==id:
			var ev=InputEventMouseButton.new()
			ev.position=z[0].get_center()+g.hud.anchor
			ev.button_index=MOUSE_BUTTON_LEFT
			ev.pressed=true
			g.hud.handle(ev)
			return
	check(false,"Missing button "+id+" in "+g.mode)
func aim_at(key):
	var focus=g.fauna.local_home(key,g.eye)
	if not focus or not focus.active:return false
	for f in focus.group:
		var d=f.p-g.eye
		if d.length_squared()<.0001:continue
		g.cam.look_at(f.p,Vector3.UP)
		var a=g.fauna.identify(g.cam,true)
		if a and a.key==key:
			g.aim=a
			return true
	return false
func shoot(key):
	var s=g.fauna.local_home(key,g.eye)
	var found=aim_at(key)
	if not found and s and s.active:
		var pos=s.group[0].p
		for i in 8:
			g.eye=g.reef.safe_position(pos+Vector3(1.26,.37,.0).rotated(Vector3.UP,i*PI*.25))
			g.cam.position=g.eye
			if aim_at(key):found=true;break
	check(found,"Could not frame "+key)
	if found:
		await render()
		await g.photograph()
		await render()
		check(g.logbook.filed.has(key),"Photo not recorded "+key)
	return found
func run(game,path):
	g=game
	base=path+g.opts.get("prefix","qa_")
	var b=g.logbook
	check(g.automatic and b.root_path.begins_with("user://validation/"),"Separate profile")
	check(g.mode=="title","Start at title")
	check(g.audio and g.audio.clips.size()==27 and g.audio.bands.size()==5,"Audio assets")
	for sound in g.audio.clips:check(g.audio.clips[sound].get_length()>.15,"Audio duration "+sound)
	await render()
	click("dive")
	await render()
	check(g.mode=="play" and g.expedition,"Main button")
	check(b.visited.has("A") and b.profile_exists,"New journal")
	g.open_menu("pause")
	await render()
	click("settings")
	await render()
	click("+sensitivity")
	check(absf(b.prefs.sensitivity-.00231)<.0000001,"Mouse adjustment")
	click("-quality")
	check(g.sea.quality==0,"Economy mode")
	click("+quality")
	click("default")
	check(g.sea.quality==1,"Restore settings")
	press(KEY_ESCAPE)
	press(KEY_ESCAPE)
	check(g.mode=="play","Pause stack")
	g.dive(0)
	g.move_world(.016)
	g.sonar()
	check(g.pings.size()>=1,"Sonar")
	g.pings.clear()
	g.sea.pulse_start=-100.
	g.sea.update_ocean(0.)
	for m in Report.MISSIONS:
		for key in m[2]:check(g.fauna.records.has(key),"Missing objective "+key)
	g.open_menu("tasks")
	await render()
	click("mission0")
	click("assign")
	check(b.target==Report.MISSIONS[0][2][0],"Assign expedition")
	for k in Report.MISSIONS[0][2]:await shoot(k)
	check(b.complete(0),"First expedition")
	if g.aim and g.aim.has("individual"):
		var f=g.aim.individual
		var focus=g.aim.run
		var p=g.eye
		g.track(g.aim.key,g.aim)
		check(g.tracking_shoal.source_id==focus and g.tracking_shoal.group[g.tracking_slot]==f,"Keep aimed individual")
		check(g.eye.is_equal_approx(p),"Follow without moving diver")
		g.cancel_mark()
	check(b.pages.size()==3,"Album size")
	g.open_menu("album")
	await render("photo")
	check(g.hud.photo!=null,"Photo decode")
	if b.pages:
		click("older")
		check(g.hud.album_index==1,"Album browse")
		click("entry")
		await render()
		check(g.hud.displayed_key==b.pages[1].key,"Album link")
		if g.hud.displayed_key==b.pages[1].key:
			click("sample")
			check(g.mode=="album" and g.hud.album_index==1,"Best photo")
	g.resume()
	g.open_menu("guide")
	await render()
	click("scope1")
	await render()
	check(g.hud.selection.size()==b.filed.size(),"Filter guide")
	click("scope0")
	press(KEY_RIGHT)
	check(g.hud.book_page==1,"Guide paging")
	press(KEY_LEFT)
	g.hud.query.text="蝶鱼"
	g.hud.search(g.hud.query.text)
	check(g.hud.selection.size()>=10,"Chinese search")
	g.hud.search("blUeFace angEl")
	check(g.hud.selection.size()==1 and g.hud.displayed_key=="pomacanthus_xanthometopon","English search")
	g.hud.search("205")
	check(g.hud.selection.size()==1 and g.hud.book_index==204,"Number search")
	g.hud.search("unlisted fish")
	check(g.hud.selection.is_empty(),"No results")
	await render()
	click("reset_search")
	check(g.hud.selection.size()==g.fauna.library.size(),"Clear filter")
	g.hud.filter_guide("nanyouhagi")
	press(KEY_G)
	check(g.mode=="play" and b.target!="","Track animal")
	g.cancel_mark()
	g.open_menu("tasks")
	await render()
	click("chapter1")
	press(KEY_6)
	await render()
	check(g.hud.mission_pick==14,"Select ocean task")
	click("subject1")
	await render()
	check(g.hud.displayed_key=="stygiomedusa_gigantea","Subject to guide")
	press(KEY_ESCAPE)
	check(g.hud.mission_pick==14,"Return to chapter")
	press(KEY_TAB)
	press(KEY_3)
	check(g.hud.mission_pick==20,"Tab specialist chapter")
	await render()
	click("assign")
	check(b.target=="pomacanthus_xanthometopon","Assign late expedition")
	check(g.mark and g.tracking_shoal and g.tracking_shoal.active,"Find angel")
	if g.mark:
		for i in 68:g.follow_lens(.016)
		var look=Basis.from_euler(Vector3(g.pitch,g.yaw,0.))*(-Vector3.BACK)
		check(look.dot(g.eye.direction_to(g.mark.p))>.989,"Lens tracking")
	g.cancel_mark()
	g.open_menu("map")
	await render()
	press(KEY_2)
	click("waypoint")
	check(b.route=="B" and g.mode=="play" and g.mark,"Set waypoint")
	g.cancel_mark()
	g.open_menu("tasks")
	await render()
	click("chapter3")
	press(KEY_3)
	check(g.hud.mission_pick==29,"Fourth chapter pick")
	press(KEY_TAB)
	press(KEY_9)
	await render()
	check(g.hud.mission_pick==44 and Report.MISSIONS.size()==45,"Last chapter pick")
	click("subject2")
	await render()
	check(g.hud.displayed_key=="metasepia_pfefferi","Last mission guide")
	press(KEY_ESCAPE)
	press(KEY_TAB)
	check(g.hud.mission_pick==8,"Wrap chapters")
	g.resume()
	var seen=[]
	var bad=[]
	var total=0
	for i in Report.SITES.size():
		var site=Report.SITES[i]
		g.open_menu("map")
		await render()
		if (i/9)!=(g.hud.location/9):press(KEY_TAB)
		press(KEY_1+(i%9))
		press(KEY_ENTER)
		check(g.site==i and g.mode=="play","Fast travel "+site[0])
		if site[0] in ["J","K","P"]:
			check(g.audio.wildlife() and g.audio.voices.size()>=1,"Hydrophone at "+site[0])
			g.audio.update_voices(.1,"play")
		print("QA arrival ",site[0]," p=",g.eye," offset=",g.eye.distance_to(site[3]))
		for t in 5:
			g.navigate(.016)
			g.move_world(.016)
			await render()
		check(g.eye.y>g.reef.floor_at(g.eye.x,g.eye.z),"Spawn under floor "+site[0])
		if site[0] in ["J","F","P"]:
			check(g.fauna.shadow_count>0,"Water shadows present "+site[0])
		if site[0] in ["H","O"]:
			check(g.fauna.shadow_count==0,"Deep zone sunlight disabled "+site[0])
		check(g.fauna.shadow_count<=4,"Occlusion budget "+site[0])
		for idx in g.fauna.shadow_count:
			check(g.fauna.shadow_cap[idx].is_finite() and g.fauna.shadow_x[idx].is_finite() and g.fauna.shadow_y[idx].is_finite(),"Shadow projection "+site[0])
		for s in g.fauna.nearby:
			if s.zone==site[0] and s.key not in seen:
				seen.append(s.key)
			if s.zone==site[0]:total+=s.count
			if s.zone==site[0] and s.kind in ["giant","cetacean","ray","turtle"] and s.length>=1.:
				var body=s.group[0]
				var wing=body.head.cross(Vector3.UP).normalized()
				var centre=body.p+wing*.014
				var result=g.fauna.clearance(body,s,centre)
				check(result.is_finite() and result.distance_to(centre)>.12,"Clear camera from "+s.key)
				var far=body.p+wing*(s.length*1.23+1.)
				check(g.fauna.clearance(body,s,far).is_equal_approx(far),"Do not push far from "+s.key)
		for row in g.fauna.library:
			if site[0] in row.sites:
				var has=false
				for habitat in g.fauna.habitats[row.key]:
					if habitat.zone==site[0]:has=true
				check(has,"No local school for "+row.name+"/"+site[0])
	check(b.visited.size()==Report.SITES.size(),"All locations")
	for row in g.fauna.library:
		if row.key not in seen:bad.append(row.key)
		check(g.fauna.local_home(row.key,g.eye)!=null,"No route "+row.key)
		check(g.fauna.model_for(row.key)!=null,"Mesh "+row.key)
		check(g.fauna.skin_for(row.key)!=null,"Material "+row.key)
	print("QA species active on arrival ",seen.size()," of ",g.fauna.library.size(),", swimmers ",total,", farther routes ",bad)
	# Swim the submerged transit lock from the front and emerge behind
	# the station, then test that the hull and the whale ribs are solid.
	var entrance=Vector3(-243.,-17.665,478.2)
	for step in 132:
		var p=entrance-Vector3.BACK*step*.096
		check(g.reef.safe_position(p).distance_to(p)<.012,"Wet lock exit "+str(step))
	var interior=Vector3(-245.,-17.661,472.)
	check(g.reef.safe_position(interior).distance_to(interior)>.152,"Hull collision")
	check(g.reef.stations.occludes(Vector3(-243.,-17.67,472.),Vector3(-251.,-17.67,472.)),"Hull blocks photography")
	check(not g.reef.stations.occludes(entrance,entrance-Vector3.BACK*12.),"Clear photography tunnel")
	var bones=g.reef.stations.bone_p
	check(bones.size()>85 and g.reef.stations.push(bones[5],.25).distance_to(bones[5])>.18,"Vertebral collision")
	for index in [-256.,256.]:
		for n in 34:
			var offset=-255.+15.*n
			check(absf(g.reef.offshore(index,offset)-g.reef.floor_at(index,offset))<.002,"Tile X seam")
			check(absf(g.reef.offshore(offset,index)-g.reef.floor_at(offset,index))<.002,"Tile Z seam")
	var before_wake=g.wake.sparks
	g.sea.change_sun(2)
	g.sea.update_ocean(.1,true)
	g.wake.advance(Vector3.FORWARD*3.)
	check(g.wake.sparks>before_wake and g.wake.visible,"Moonlight disturbance")
	g.sea.change_sun(0)
	g.sea.update_ocean(.1,true)
	g.wake.advance(Vector3.ZERO)
	check(not g.wake.visible,"Daytime wake hidden")
	await reef_checks()
	await controller_checks()
	var pos=g.eye
	g.save_game()
	var backup=Report.new()
	backup.root_path=b.root_path
	backup.restore()
	check(backup.filed.size()==b.filed.size() and backup.pages.size()==b.pages.size(),"Restore book")
	check(backup.last.has("x") and absf(backup.last.x-pos.x)<.01,"Restore coordinates")
	g.title()
	await render()
	click("dive")
	check(g.eye.distance_to(pos)<.1,"Resume exact position")
	var original=b.root_path+"dive.json"
	var f=FileAccess.open(original,FileAccess.WRITE)
	if f:
		f.store_string("{damage")
		f.close()
		var recovery=Report.new()
		recovery.root_path=b.root_path
		recovery.restore()
		check(recovery.profile_exists and recovery.filed.size()==b.filed.size(),"Rotated backup")
	g.save_game()
	print("INTEGRATION ",checks," checks ",errors.size()," failures ",errors)
	g.get_tree().quit(0 if errors.is_empty() else 1)

