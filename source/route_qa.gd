extends SceneTree
## Traverse all playable tour legs on the same ocean as the game. Save files use validation/.
class Probe:
	extends "res://scripts/main.gd"
	func press(key):
		var e=InputEventKey.new()
		e.pressed=true
		e.keycode=key
		control_input(e)

	func proof():
		if not automatic or "validation" not in logbook.root_path:
			get_tree().quit(2)
			return
		var folder=ProjectSettings.globalize_path("res://../checks/")
		DirAccess.make_dir_recursive_absolute(folder)
		var loop_count=int(opts.get("rounds",1))
		var start=int(opts.get("first",0))
		var num=int(opts.get("legs",Report.SITES.size()))
		var step=1./float(opts.get("sample",20))
		var prefix=opts.get("prefix","route_")
		dive(start)
		press(KEY_O)
		press(KEY_H)
		var f=0
		var errors=0
		var blocked_total=0
		var vram_max=0.
		var begin=Time.get_ticks_msec()
		for lap in loop_count:
			if lap:press(KEY_T)
			for i in num:
				var id=(i+start)%Report.SITES.size()
				if id!=tour_index or not touring:
					push_error("Tour index %s at %s"%[tour_index,id])
					get_tree().quit(3)
					return
				var code=Report.SITES[id][0]
				var worst_clearance=200.
				var blocked=0
				var nearby=0
				var max_step=0.
				var path=0.
				var shots=0
				var t0=Time.get_ticks_usec()
				var first_pos=eye
				var last_pos=eye
				var back=0.
				var slow=0.
				var slowest=0.
				var tick=0
				while tour_index==id and tour_time<=27.05:
					logbook.clocks+=step
					timer+=step
					navigate(step)
					move_world(step)
					hud.advance(step)
					help_time=maxf(0.,help_time-step)
					toast_time=maxf(0.,toast_time-step)
					fade=maxf(0.,fade-step*1.57)
					f+=1
					if id!=tour_index:
						await RenderingServer.frame_post_draw
						break
					tick+=1
					var p=cam.position
					var delta=eye-last_pos
					max_step=maxf(max_step,delta.length())
					path+=delta.length()
					if delta.length() < step*.17:slow+=step
					else:slow=0.
					slowest=maxf(slowest,slow)
					if delta.dot(cam.basis.z)>0:back+=delta.dot(cam.basis.z)
					last_pos=eye
					var clearance=p.y-reef.floor_at(p.x,p.z)
					worst_clearance=minf(worst_clearance,clearance)
					if clearance<.14 or p.y>-.2 or not p.is_finite() or not cam.basis.is_finite() or reef.safe_position(p,.17).distance_to(p)>.025:
						blocked+=1
					if not fauna.line_of_sight(p,p-cam.basis.z*.95):nearby+=1
					await RenderingServer.frame_post_draw
					if shots<6 and tour_time>1.+shots*4.927:
						if not opts.has("nodump"):
							var screenshot=get_viewport().get_texture().get_image()
							screenshot.resize(864,486,Image.INTERPOLATE_LANCZOS)
							if screenshot.save_jpg(folder+prefix+str(lap)+"_"+code+str(shots)+".jpg",.966)!=OK:errors+=1
						shots+=1
				blocked_total+=blocked
				var vram=Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.
				vram_max=maxf(vram_max,vram)
				var elapsed=(Time.get_ticks_usec()-t0)*.001
				print("ROUTE %d %s | %d samples | moved %.2f m | direct %.2f m | backward %.2f m | max step %.3f m | pause %.2f s | floor %.2f m | contact %d | occlusions %d | %.2f ms | %.1f MB VRAM"%[lap,code,tick,path,first_pos.distance_to(last_pos),back,max_step,slowest,worst_clearance,blocked,nearby,elapsed/maxi(tick,1),vram])
				if max_step>.6 or worst_clearance<.14:errors+=1
		print("TOUR COMPLETE ",f," frames, ",logbook.visited.size()," visited, ",errors," errors, ",blocked_total," contacts, peak VRAM ",snappedf(vram_max,.1)," MB, runtime ",Time.get_ticks_msec()-begin," ms.")
		get_tree().quit(0 if errors==0 else 1)

func _initialize():
	var g=Probe.new()
	g.opts["capture"]="route"
	root.call_deferred("add_child",g)

