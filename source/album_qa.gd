extends SceneTree
## Replay field-test poses in the real game and exercise all catalogue photos.
class Session:
	extends "res://scripts/main.gd"
	var errors=[]
	var new_files=0
	var duds=0
	var retries=0
	func check(val,msg):
		if not val:
			errors.append(msg)
			print("FAILED ",msg)
	func align(key,pose):
		var xyz=pose.p.trim_prefix("(").trim_suffix(")").split_floats(",")
		var p=Vector3(xyz[0],xyz[1],xyz[2])
		sea.clock=pose.t
		set_pose(p,pose.pitch,pose.yaw)
		cam.fov=pose.fov
		sea.update_ocean(0.,true)
		fauna.update(cam.position,.19)
		var result=fauna.identify(cam)
		if result.get("key","")!=key:
			retries+=1
			var group=fauna.runs[int(pose.school)]
			if not group.active:return false
			var idx=fauna.observer_target(group,eye,-1)
			if idx<0:return false
			var focus=group.group[idx].p
			if focus.distance_to(eye)<.12:return false
			cam.look_at(focus,Vector3.UP)
			result=fauna.identify(cam)
		if result.get("key","")!=key:
			result=fauna.identify(cam,true)
		if result.get("key","")!=key:return false
		# Fit the subject to the sensor with a normal player lens.
		var diagonal=clampf(result.length/result.at,0.,3.)
		var minimum=rad_to_deg(2.*atan(tan(deg_to_rad(logbook.prefs.fov*.5))/6.))
		cam.fov=clampf(rad_to_deg(2.*atan(diagonal/1.065)),minimum,logbook.prefs.fov)
		cam.look_at(result.p,Vector3.UP)
		sea.update_ocean(0.,true)
		if fauna.identify(cam).get("key","")!=key:
			cam.rotation=Vector3(pose.pitch,pose.yaw,0.)
			cam.fov=pose.fov
		sea.update_ocean(0.,true)
		return true
	func proof():
		if not automatic or "validation" not in logbook.root_path:
			get_tree().quit(2)
			return
		var base=ProjectSettings.globalize_path("res://../checks/")
		var source=base+opts.get("src","retail13_field")+".json"
		var poses=JSON.parse_string(FileAccess.get_file_as_string(source))
		var folder=base+opts.get("albumqa","albumQA")+"/"
		if DirAccess.dir_exists_absolute(folder) or not poses:
			push_error("Must use fresh destination and field QA poses.")
			get_tree().quit(3)
			return
		DirAccess.make_dir_recursive_absolute(folder+"Photos")
		logbook.root_path=folder
		dive(0)
		fade=0.
		hud.visible=false
		var t0=Time.get_ticks_msec()
		var test_subjects=[]
		for row in Report.MISSIONS:
			for key in row[2]:test_subjects.append(key)
		var num_in_missions=test_subjects.size()
		for row in fauna.library:
			if row.key not in test_subjects:test_subjects.append(row.key)
		var number=0
		for key in test_subjects:
			number+=1
			logbook.target=key
			fauna.following=key
			var row=poses[key]
			if not align(key,row):
				errors.append("Aim "+key)
				continue
			for f in 2:await RenderingServer.frame_post_draw
			var count=logbook.pages.size()
			await photograph()
			flash=0.
			hud.visible=false
			if logbook.pages.size()!=count+1:
				errors.append("Write "+key)
				continue
			var page=logbook.pages.back()
			if page.key!=key:
				errors.append("Wrong species "+key+" "+page.key)
				continue
			new_files+=1
			hud.open_album(count)
			if not hud.photo:
				errors.append("Decode "+key)
				continue
			var pic=hud.photo.get_image()
			if pic.get_size()!=Vector2i(get_viewport().get_texture().get_size()):errors.append("Size "+key)
			var lmin=1.
			var lmax=0.
			for y in range(12,pic.get_height()-9,29):
				for x in range(10,pic.get_width()-9,31):
					var tone=pic.get_pixel(x,y).get_luminance()
					lmin=minf(lmin,tone)
					lmax=maxf(lmax,tone)
			if lmax-lmin<.043:
				print("LOW CONTRAST ",key," ",lmin," ",lmax)
				duds+=1
			if number%25==0 or number==num_in_missions:
				print("ALBUM ",number," produced ",new_files," species, ",logbook.done()," complete, ",errors.size()," problems, ",Time.get_ticks_msec()-t0," ms")
		save_game()
		var reopened=Report.new()
		reopened.root_path=folder
		reopened.restore()
		check(reopened.done()==Report.MISSIONS.size(),"Tasks restored")
		check(reopened.pages.size()==test_subjects.size(),"Album restored")
		check(reopened.filed.size()==fauna.library.size(),"Guide restored")
		print("ALBUM COMPLETE ",new_files," distinct photographs, ",reopened.filed.size()," stored entries, ",reopened.pages.size()," files, ",reopened.done()," expeditions completed, ",retries," camera realignments, ",duds," low contrast, ",errors.size()," errors ",errors)
		get_tree().quit(0 if not errors else 1)
func _initialize():
	var app=Session.new()
	app.opts["capture"]="album"
	root.call_deferred("add_child",app)

