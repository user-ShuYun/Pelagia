extends Node3D
## Pelagia. The game runs one continuous underwater world at metre scale.
const SeaScript=preload("res://scripts/sea.gd")
const ReefScript=preload("res://scripts/reef.gd")
const Report=preload("res://scripts/survey.gd")
const Hud=preload("res://scripts/hud.gd")
var sea
var fauna
var reef
var cam:Camera3D
var logbook=Report.new()
var hud
var audio
var pad=preload("res://scripts/pad.gd").new()
var bubbles
var wake
var opts={}
var yaw=0.
var pitch=-.04
var velocity=Vector3.ZERO
var eye=Vector3(0,-5.5,8.)
var automatic=false
var start_msec=0
var expedition=false
var mode="title"
var history=[]
var site=0
var aim={}
var mark={}
var pings=[]
var toast=""
var toast_time=0.
var help_time=0.
var fade=1.
var flash=0.
var telephoto=false
var lens_zoom=2.
var focus_dist=4.
var clean=false
var touring=false
var tour_time=0.
var tour_index=0
var last_input=-10.
var last_aim=-100.
var last_save=0.
var time_in_title=0.
var shooting=false
var ping_remain=0.
var speed_ratio=0.
var last_start=0.
var scene_ready=false
var menu_fps=0
var tracking_slot=-1
var tracking_stamp=-200.
var tracking_shoal
var timer=0.
var last_to_ast=0.
var paused_refresh=0
var chosen=""
var director=preload("res://scripts/tour.gd").new()

func _ready():
	start_msec=Time.get_ticks_msec()
	for arg in OS.get_cmdline_user_args():
		var parts=arg.split("=",true,1)
		opts[parts[0]]=parts[1] if parts.size()==2 else "1"
	automatic=opts.has("capture") or opts.has("test") or opts.has("movie") or opts.has("inspect") or opts.has("field")
	var loading=null
	var intro_layer=null
	if not automatic or opts.has("intro"):
		intro_layer=CanvasLayer.new()
		intro_layer.layer=64
		add_child(intro_layer)
		loading=preload("res://scripts/embark.gd").new()
		intro_layer.add_child(loading)
		await loading.step("准备潜水设备",.073)
	logbook.open(automatic)
	if opts.has("quality"):logbook.prefs.quality=clampi(int(opts.quality),0,2)
	cam=Camera3D.new()
	cam.near=.048
	cam.far=206.
	cam.fov=logbook.prefs.fov
	cam.current=true
	cam.position=eye
	cam.rotation.x=pitch
	add_child(cam)
	sea=SeaScript.new()
	add_child(sea)
	sea.quality=int(logbook.prefs.quality)
	sea.configure(cam)
	if loading:await loading.step("载入海床与礁群",.26)
	reef=ReefScript.new()
	add_child(reef)
	reef.build(sea)
	if loading:await loading.step("定位海洋生物",.736)
	fauna=preload("res://scripts/fauna.gd").new()
	add_child(fauna)
	fauna.setup(sea,reef)
	if logbook.target and not fauna.records.has(logbook.target):logbook.target=""
	var layer=CanvasLayer.new()
	add_child(layer)
	hud=Hud.new()
	layer.add_child(hud)
	hud.init(self)
	pad.setup(self)
	audio=preload("res://scripts/audio.gd").new()
	add_child(audio)
	audio.setup(cam,fauna)
	bubbles=preload("res://scripts/exhale.gd").new()
	add_child(bubbles)
	bubbles.setup(sea)
	audio.exhaled.connect(bubbles.begin)
	wake=preload("res://scripts/wake.gd").new()
	add_child(wake)
	wake.setup(sea,fauna)
	if loading:await loading.step("准备下潜",.917)
	get_tree().auto_accept_quit=false
	get_window().min_size=Vector2i(900,506)
	last_start=Time.get_ticks_msec()
	menu_fps=Engine.max_fps
	scene_ready=true
	apply_options()
	title()
	if loading:
		await loading.step("准备下潜",1.)
		intro_layer.queue_free()
	if automatic:call_deferred("proof")
	else:print("Pelagia ready (ms) ",Time.get_ticks_msec()-start_msec)

func _notification(what):
	if not scene_ready:return
	if what==NOTIFICATION_WM_CLOSE_REQUEST:
		close_game()
	elif what==NOTIFICATION_APPLICATION_FOCUS_OUT and not automatic and mode=="play":
		open_menu("pause")

func close_game():
	if not automatic:save_game()
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	get_tree().quit()

func save_game():
	if expedition:
		logbook.last={"x":eye.x,"y":eye.y,"z":eye.z,"pitch":pitch,"yaw":yaw,"sun":sea.water_level,"lamp":sea.lamp_mode}
	last_save=logbook.clocks
	var ok=logbook.save()
	if not ok:notice("保存未成功，请检查磁盘空间",5.)
	return ok

func apply_options():
	var prefs=logbook.prefs
	if not automatic:
		var full=get_window().mode in [Window.MODE_FULLSCREEN,Window.MODE_EXCLUSIVE_FULLSCREEN]
		if full!=prefs.full:
			get_window().mode=Window.MODE_FULLSCREEN if prefs.full else Window.MODE_WINDOWED
	if sea.quality!=int(prefs.quality):
		sea.tune(prefs.quality)
		reef.refresh(eye,true)
	sea.exposure_bias=prefs.exposure
	if not telephoto:cam.fov=prefs.fov
	if audio:audio.preferences(prefs)
	sea.update_ocean(0.)
func change_pref(key:String,step:int):
	var prefs=logbook.prefs
	match key:
		"quality":prefs[key]=posmod(int(prefs[key])+step,3)
		"music","effects":prefs[key]=clampf(prefs[key]+.05*step,0.,1.)
		"exposure":prefs[key]=clampf(prefs[key]+.05*step,.55,1.95)
		"sensitivity":prefs[key]=clampf(prefs[key]+.00021*step,.00042,.0063)
		"fov":prefs[key]=clampf(prefs[key]+step*2.,45.,91.)
		_:prefs[key]=not prefs[key]
	apply_options()
	logbook.save()
func chime(key:String):
	if audio:audio.play(key)
func notice(line:String,duration=2.3):
	toast=line
	toast_time=duration
func set_mode(key:String,subject=""):
	if mode!=key:pad.reset()
	mode=key
	if not automatic:
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED if mode=="play" else Input.MOUSE_MODE_VISIBLE
		Engine.max_fps=menu_fps if mode=="play" else (60 if mode=="title" or mode=="guide" else 40)
	if mode!="play":
		telephoto=false
		velocity=Vector3.ZERO
		sea.water.set_shader_parameter("photo_focus",0.)
	hud.enter(key,subject)

func open_menu(key:String,subject=""):
	if mode=="play":
		save_game()
	if mode!=key:history.append(mode)
	set_mode(key,subject)
func shortcut(key:String):
	if key==mode:back()
	elif mode in ["title","pause","play"]:open_menu(key)
	else:set_mode(key)
func back():
	chime("back")
	if mode=="title":return
	if mode=="play":open_menu("pause");return
	if history:
		set_mode(history.pop_back())
	elif expedition:resume()
	else:title()
func resume():
	history.clear()
	set_mode("play")
func title():
	history.clear()
	expedition=false
	touring=false
	site=0
	time_in_title=0.
	mark.clear()
	aim.clear()
	sea.change_sun(0)
	sea.lamp_mode=0
	sea.clock=1.
	set_pose(Report.SITES[0][3],deg_to_rad(-2.4),.0)
	set_mode("title")
	fade=1.

func set_pose(p:Vector3,tilt:float,bearing:float):
	if audio:audio.release_voices()
	if bubbles:bubbles.reset_air()
	if wake:wake.calm()
	reef.refresh(p,true)
	eye=reef.safe_position(p)
	pitch=clampf(tilt,-1.545,1.545)
	yaw=wrapf(bearing,-PI,PI)
	cam.position=eye
	cam.rotation=Vector3(pitch,yaw,0.)
	cam.fov=logbook.prefs.fov
	velocity=Vector3.ZERO
	sea.update_ocean(0.,true)
	fauna.update(eye,0.,true)
	site=logbook.closest(eye)
	last_aim=-100.
	pings.clear()
	aim.clear()
	mark.clear()

func dive(index=-1,directed=false):
	var first=not logbook.profile_exists
	if index<0 and expedition:
		resume()
		return
	touring=false
	if not directed:clean=false
	expedition=true
	var place=logbook.last
	if index<0 and place:
		sea.change_sun(int(place.get("sun",0)))
		sea.lamp_mode=clampi(int(place.get("lamp",0)),0,2)
		set_pose(Vector3(place.x,place.y,place.z),place.pitch,place.yaw)
	else:
		if index<0:index=0
		var row=Report.SITES[index]
		director.arrive(self,index,directed)
		set_pose(row[3],deg_to_rad(row[4]),deg_to_rad(row[5]))
		if logbook.route==row[0]:logbook.route=""
	site=logbook.closest(eye)
	logbook.visited[Report.SITES[site][0]]=true
	resume()
	fade=.81
	help_time=26. if first else 6.
	save_game()
	notice(Report.SITES[site][1]+"    /    "+Report.SITES[site][2],3.)
	chime("dive")
	update_mark()

func cancel_mark():
	logbook.route=""
	logbook.target=""
	mark.clear()
	tracking_shoal=null
	tracking_slot=-1
	fauna.following=""
func track(key:String,chosen_animal:Dictionary={}):
	if not key:
		cancel_mark()
		return
	var home=fauna.local_home(key,eye)
	var selection=-1
	if chosen_animal and chosen_animal.has("run"):
		var local=fauna.runs[int(chosen_animal.run)]
		if local.active and local.key==key:
			home=local
			selection=home.group.find(chosen_animal.get("individual"))
	if not home:return
	cancel_mark()
	logbook.target=key
	tracking_shoal=home
	tracking_slot=selection
	if selection>=0:tracking_stamp=sea.clock
	var where=Report.SITES.find(logbook.location(home.zone))
	if not expedition or not home.active:
		dive(maxi(0,where))
	else:resume()
	update_mark()
	notice("追踪    "+fauna.records[key].name+("     ·     按住 R3 跟随镜头     ·     X 取消" if pad.active else "     ·     按住 Q 跟随镜头     ·     E 取消"),4.)
	save_game()
func update_mark():
	fauna.following=logbook.target
	if logbook.target:
		var k=logbook.target
		if tracking_shoal==null or tracking_shoal.key!=k:
			tracking_shoal=fauna.local_home(k,eye)
			tracking_slot=-1
		var s=tracking_shoal
		if not s:return
		var where=s.anchor
		if s.active:
			if tracking_slot<0 or absf(sea.clock-tracking_stamp)>.42:
				tracking_slot=fauna.observer_target(s,eye,tracking_slot)
				tracking_stamp=sea.clock
			where=s.group[tracking_slot].p
		else:tracking_slot=-1
		mark={"p":where,"label":fauna.records[k].name}
	elif logbook.route:
		var spot=logbook.location(logbook.route)
		mark={"p":spot[3],"label":spot[1]}
		if eye.distance_to(spot[3])<4.5:
			notice("已到达    "+spot[1])
			cancel_mark()
	else:mark.clear()
func advance_goal():
	if logbook.target or logbook.route:
		cancel_mark()
		notice("导航已关闭")
		return
	var k=logbook.next_subject()
	if k:track(k)
	else:notice("本项目已完成    ·    Y 选择考察" if pad.active else "本项目已完成    ·    L 选择考察")
func action(id:String):
	if not id:return
	chime("select")
	match id:
		"back":back()
		"quit":close_game()
		"dive":dive()
		"resume":resume()
		"title":save_game();title()
		"map","tasks","settings","help","album","guide":open_menu(id)
		"next":hud.turn_page(1)
		"prev":hud.turn_page(-1)
		"newer":hud.open_album(hud.album_index+1)
		"older":hud.open_album(hud.album_index-1)
		"entry":open_menu("guide",logbook.pages[hud.album_index].key)
		"sample":
			var path=logbook.filed[fauna.library[hud.book_index].key].path
			for i in logbook.pages.size():
				if logbook.pages[i].path==path:
					hud.album_index=i
					open_menu("album")
					break
		"folder":
			if not automatic:OS.shell_open(ProjectSettings.globalize_path(logbook.root_path+"Photos"))
		"coast":hud.location=hud.location%9
		"ocean":hud.location=9+hud.location%9
		"flipregion":hud.location=(hud.location+9)%18;hud.hot=""
		"travel":
			cancel_mark()
			dive(hud.location)
		"waypoint":
			var dest=Report.SITES[hud.location]
			var clear=logbook.route==dest[0]
			if not expedition:dive()
			else:resume()
			cancel_mark()
			if clear:notice("航点已清除")
			else:
				logbook.route=dest[0]
				notice("航点    "+dest[1])
			update_mark()
		"assign":
			logbook.mission=hud.mission_pick
			cancel_mark()
			if not expedition:dive()
			else:resume()
			var k=logbook.next_subject()
			if k:track(k)
			save_game()
		"reset_search":
			hud.clear_search()
			hud.scope=0
			hud.filter_guide()
		"find":
			if hud.selection:track(fauna.library[hud.book_index].key)
		"default":
			logbook.prefs=Report.new().prefs.duplicate(true)
			apply_options()
			logbook.save()
		_:
			if id.begins_with("site"):hud.location=int(id.substr(4))
			if id.begins_with("scope"):
				hud.scope=int(id.substr(5))
				hud.filter_guide()
			if id.begins_with("fish"):
				hud.book_index=int(id.substr(4))
				hud.select_model()
			if id.begins_with("mission"):hud.mission_pick=int(id.substr(7))
			if id.begins_with("chapter"):
				hud.mission_pick=9*int(id.substr(7))+hud.mission_pick%9
				hud.hot=""
			if id.begins_with("subject"):
				hud.last_mission=hud.mission_pick
				var k=Report.MISSIONS[hud.mission_pick][2][int(id.substr(7))]
				open_menu("guide",k)
			if id[0] in ["+","-"]:change_pref(id.substr(1),1 if id[0]=="+" else -1)


func sonar():
	if sea.clock-sea.pulse_start<1.2:return
	chime("sonar")
	sea.ping()
	ping_remain=5.1
	pings.clear()
	var sorted=fauna.nearby.duplicate()
	sorted.sort_custom(func(a,b):return a.closeness<b.closeness)
	var names={}
	for s in sorted:
		if s.key in names or not s.node.visible or s.closeness>35.:continue
		var p=s.group[0].p
		var ray=cam.to_local(p)
		if ray.z>-.16:continue
		var projected=Vector2(ray.x,-ray.y)/-ray.z
		if absf(projected.x)>1. or absf(projected.y)>.62:continue
		var near=false
		for k in pings:
			if k[2].distance_to(projected*Vector2(.77,1.7))<.277:near=true
		if near:continue
		names[s.key]=1
		pings.append([s.key,p,projected*Vector2(.77,1.7),s])
		if pings.size()>=5:break
	if pings.is_empty():notice("声呐    /    前方暂未发现鱼群",2.)
func photograph():
	if shooting or mode!="play":return
	shooting=true
	var focus=fauna.identify(cam)
	if not focus:focus=fauna.identify(cam,true)
	var key=focus.get("key","")
	var label=fauna.records[key].name if key else ""
	hud.visible=false
	chime("click")
	var camera_site=Report.SITES[site][0]
	var angle=cam.fov
	var depth=-cam.position.y
	var moment=sea.water_level
	var advancing=key and key==logbook.target
	await RenderingServer.frame_post_draw
	var snap=get_viewport().get_texture().get_image()
	hud.visible=true
	var result=logbook.record(snap,focus,camera_site,moment,depth,angle,label)
	shooting=false
	flash=.93
	if not result:
		notice("未能写入照片，请检查磁盘空间",4.)
		return
	hud.album_index=logbook.pages.size()-1
	if key:
		var s="新记录" if result.is_new else "已拍摄"
		if result.completed:s="考察完成"
		notice(s+"    ·    "+label+"    "+hud.stars(result.stars),3.)
		if result.completed:chime("complete")
		elif result.is_new:chime("found")
		if advancing and not result.completed:
			var k=logbook.next_subject()
			if k:
				var home=fauna.local_home(k,eye)
				if home and home.active:logbook.target=k
	else:notice("已保存风景照片    ·    View 查看相册" if pad.active else "已保存风景照片    ·    P 查看相册")
	update_mark()
	save_game()

func _input(event):
	if automatic or not scene_ready:return
	if pad.route(event):return
	if event is InputEventKey or event is InputEventMouseButton or (event is InputEventMouseMotion and event.relative.length_squared()>4.):
		pad.prefer_keyboard()
	control_input(event)

func control_input(event):
	if shooting and not (event is InputEventMouseButton and not event.pressed):return
	if event is InputEventKey and event.pressed and not event.echo and event.keycode==KEY_F11:
		change_pref("full",1)
		return
	if mode!="play":
		hud.handle(event)
		return
	if event is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		var sensitivity=logbook.prefs.sensitivity*cam.fov/logbook.prefs.fov
		yaw=wrapf(yaw-event.relative.x*sensitivity,-PI,PI)
		pitch=clampf(pitch+event.relative.y*sensitivity*(1. if logbook.prefs.invert else -1.),-1.545,1.545)
		last_input=sea.clock
	if event is InputEventMouseButton:
		if event.button_index==MOUSE_BUTTON_LEFT and event.pressed:photograph()
		if event.button_index==MOUSE_BUTTON_RIGHT:telephoto=event.pressed
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			lens_zoom=clampf(lens_zoom*(1.148 if event.button_index==MOUSE_BUTTON_WHEEL_UP else .871),1.2,6.)
			if not telephoto:notice("长焦  %.1f ×    ·    按住右键取景"%lens_zoom,1.3)
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_ESCAPE:open_menu("pause")
			KEY_F:
				sea.lamp_mode=(sea.lamp_mode+1)%3
				chime("switch")
				notice("探灯    /    "+["自动","常开","关闭"][sea.lamp_mode],1.6)
			KEY_T:
				sea.change_sun(sea.water_level+1)
				chime("switch")
				notice("光照    /    "+sea.lighting[sea.water_level],1.8)
			KEY_R:sonar()
			KEY_M:open_menu("map")
			KEY_J,KEY_TAB:open_menu("guide",aim.get("key",""))
			KEY_P:open_menu("album")
			KEY_L:open_menu("tasks")
			KEY_F1:open_menu("help")
			KEY_E:advance_goal()
			KEY_Q:
				if not mark and aim:
					track(aim.key,aim)
				elif not mark:notice("按 X 开启追踪，或先让目标进入取景框。" if pad.active else "按 E 开启追踪，或先让目标进入取景框。",2.)
				touring=false
			KEY_H:clean=not clean
			KEY_O:
				touring=not touring
				tour_time=0.
				tour_index=site
				if touring:director.begin(self)
				last_input=sea.clock
				notice("自动巡游已开启" if touring else "已退出自动巡游")
			KEY_W,KEY_A,KEY_S,KEY_D,KEY_CTRL,KEY_SPACE:touring=false

func follow_lens(dt):
	if not mark:return
	var q:Vector3=mark.p-eye
	if tracking_shoal and tracking_shoal.active and tracking_slot>=0 and logbook.target:
		var f=tracking_shoal.group[tracking_slot]
		q=f.p-eye
	if q.length_squared()<.0625:return
	var turn=1.-exp(-dt*(14. if telephoto else 8.))
	yaw=lerp_angle(yaw,atan2(-q.x,-q.z),turn)
	pitch=lerpf(pitch,clampf(asin(clampf(q.normalized().y,-1.,1.)),-1.545,1.545),turn)
func navigate(dt):
	var prefs=logbook.prefs
	var sway=1. if prefs.drift and not telephoto else 0.
	var clock0=sea.clock
	var local=Vector3(int(Input.is_key_pressed(KEY_D))-int(Input.is_key_pressed(KEY_A)),0,int(Input.is_key_pressed(KEY_S))-int(Input.is_key_pressed(KEY_W)))
	var vertical=int(Input.is_key_pressed(KEY_SPACE))-int(Input.is_key_pressed(KEY_CTRL))+pad.lift()
	var analog=pad.swim()
	local+=Vector3(analog.x,0.,analog.y)
	if touring:
		tour_time+=dt
		if tour_time>27.:
			var next=tour_index if director.off_route else (tour_index+1)%Report.SITES.size()
			dive(next,true)
			tour_index=next
			touring=true
			tour_time=0.
			director.begin(self)
			help_time=0.
			fade=1.
			return
		director.frame(self,dt)
		if tour_time>26.:fade=smoothstep(26.,27.,tour_time)
	if not automatic and (Input.is_key_pressed(KEY_Q) or pad.held(JOY_BUTTON_RIGHT_STICK)):follow_lens(dt)
	cam.rotation=Vector3(pitch+.00173*sway*sin(clock0*1.53),yaw,sway*(.0037*sin(clock0*.71)+.00181*cos(clock0*.47)))
	var direction=cam.basis*local+Vector3.UP*vertical
	var sprint=lerpf(6.64,12.61,smoothstep(170.,264.,maxf(absf(eye.x),absf(eye.z))))
	var speed=sprint if (Input.is_key_pressed(KEY_SHIFT) or pad.sprint) else 2.76
	var desired=direction.limit_length(1.)*speed*(.32 if telephoto else 1.)
	if touring:desired=director.glide
	velocity=velocity.lerp(desired,1.-exp(-dt*5.78))
	speed_ratio=clampf(velocity.length()/6.64,0.,1.)
	# Advance in bounded segments even through low frame rates and sprints.
	var motion=velocity*dt
	var steps=maxi(1,ceili(motion.length()/.194))
	for step in steps:eye=reef.safe_position(fauna.keep_clear(eye+motion/steps))
	if absf(eye.x)>717.98 or absf(eye.z)>717.98:
		if toast_time<=0. and velocity.length()>.1:notice("已到达考察海域边界    ·    方向键左查看海图" if pad.active else "已到达考察海域边界    ·    M 查看海图",3.)
	cam.position=eye+Vector3(0,sway*.032*sin(clock0*1.64),0)
	var new_fov=rad_to_deg(2.*atan(tan(deg_to_rad(prefs.fov*.5))/lens_zoom)) if telephoto else prefs.fov
	if touring and not telephoto:new_fov*=director.field
	cam.fov=lerpf(cam.fov,new_fov,1.-exp(-dt*12.))
	if absf(cam.fov-new_fov)<.005:cam.fov=new_fov
	var here=logbook.closest(eye)
	if site!=here and eye.distance_to(Report.SITES[here][3])+2.5<eye.distance_to(Report.SITES[site][3]):
		site=here
	if eye.distance_to(Report.SITES[site][3])<23.:
		var z=Report.SITES[site][0]
		if not logbook.visited.has(z):
			logbook.visited[z]=true
			notice("发现潜点    /    "+Report.SITES[site][1])
			chime("found")
			save_game()

func move_world(dt):
	reef.refresh(cam.position)
	sea.update_ocean(dt)
	fauna.update(cam.position,dt)
	if mode=="play":
		var shifted=fauna.keep_clear(eye)
		if shifted.distance_squared_to(eye)>.000001:
			var destination=reef.safe_position(shifted)
			cam.position+=destination-eye
			eye=destination
	wake.advance(velocity)
	if bubbles:bubbles.advance(mode=="play" and not telephoto and not clean and logbook.prefs.drift)
	if mode=="play":
		if sea.clock-last_aim>.047:
			last_aim=sea.clock
			aim=fauna.identify(cam)
			update_mark()
		if ping_remain>0.:
			ping_remain-=dt
			for k in pings:k[1]=k[3].group[0].p
			if ping_remain<=0.:pings.clear()
		focus_dist=lerpf(focus_dist,aim.get("at",6.),1.-exp(-dt*5.))
		sea.water.set_shader_parameter("photo_focus",minf(1.2,lens_zoom*.31) if telephoto else .0)
		sea.water.set_shader_parameter("focal_range",focus_dist)

func _process(delta):
	if not scene_ready:return
	if automatic:
		if audio:audio.advance(minf(.075,delta),mode,-cam.position.y,speed_ratio)
		return
	var dt=minf(.075,delta)
	pad.advance(dt)
	timer+=dt
	if mode in ["play","title"] and not shooting:
		if mode=="play":
			logbook.clocks+=dt
			navigate(dt)
			help_time=maxf(0.,help_time-dt)
			toast_time=maxf(0.,toast_time-dt)
			if logbook.clocks-last_save>25.:save_game()
		else:
			time_in_title+=dt
			cam.rotation=Vector3(-.039+.033*sin(time_in_title*.15),.085*sin(time_in_title*.12),0.)
			cam.position=eye+Vector3(.58*sin(time_in_title*.18),.16*sin(time_in_title*.31),-.55*sin(time_in_title*.137))
		move_world(dt)
	if audio:audio.advance(dt,mode,-cam.position.y,speed_ratio)
	hud.advance(dt)
	fade=maxf(0.,fade-dt*1.57)
	flash=maxf(0.,flash-dt*4.7)


func proof():
	var poses={
		"start":[0,-5.5,8.,-2.4,0.],
		"airlock":[-243.,-17.67,475.29,0.,-13.],
		"rov":[-236.5,-17.15,482.71,-3.,2.],
		"door":[-243.,-17.2,481.11,-4.,0.],
		"bones":[227.1,-186.12,495.1,-8.,-26.],
		"surface":[0,-5.5,8.,40.,-23.],
		"coral":[-.6,-6.1,4.,-10.,-42.],
		"bottom":[0,-7.2,6.,-32.,0.],
		"arch":[-5,-5.3,-4.,0.,8.],
		"night":[0,-5.5,8.,-2.,0.,2],
		"kelp":[-121,-8.6,35.,6.,0.],
		"wreck":[-47,-16.,85.,-17.,0.],
		"canopy":[-121.,-9.4,38.,39.,-13.],
		"forest":[-121.1,-8.9,40.,4.,-6.],
		"fan2":[66.,-11.7,3.5,4.,0.],
		"fan3":[66.,-12.8,-.6,9.,-4.],
		"fan4":[64.,-9.8,-2.,4.,-9.],
		"wreck2":[-37.,-11.9,82.,-17.,39.],
		"wreck3":[-40.,-12.,83.,-16.,33.],
		"wreck4":[-37.,-15.2,73.2,-7.,48.],
		"bridge":[-47.61,-14.56,71.8,-4.,1.],
		"cabin":[-47.46,-17.3,69.86,0.,0.],
		"deep":[111,-139.,108.,0.,0.]
	}
	var file_base=ProjectSettings.globalize_path("res://../checks/") if OS.has_feature("editor") else OS.get_executable_path().get_base_dir()+"/../checks/"
	fade=0.
	if opts.has("movie") and OS.has_feature("editor"):
		await preload("res://scripts/highlights.gd").new().record(self,file_base)
		return
	if opts.has("inspect"):
		await inspect_animals(file_base)
		return
	if opts.has("field"):
		await preload("res://scripts/field_checks.gd").new().run(self,file_base)
		return
	if opts.has("test"):
		await preload("res://scripts/acceptance.gd").new().run(self,file_base)
		return
	pad.active=opts.has("gamepad")
	var seq=opts.get("capture","start").split(",")
	for id in seq:
		var a=poses.get(id,poses.start)
		for target in Report.SITES:
			if target[0]==id or opts.get("spot")==target[0]:a=[target[3].x,target[3].y,target[3].z,target[4],target[5]]
		if id.begins_with("aa"):
			var stages=[[0,2,1.0],[1,2,1.],[0,2,1.24],[0,2,1.5],[0,1,1.32],[0,0,1.]]
			var aa=stages[int(id.substr(2))]
			get_viewport().msaa_3d=aa[0]
			get_viewport().screen_space_aa=aa[1]
			get_viewport().scaling_3d_scale=aa[2]
			get_viewport().use_taa=(id=="aa5")
		var menus=["outer","title","guide","tasks","map","play","pause","help","settings","album","sonar","zoom","nav"]
		hud.visible=id in menus
		site=0
		if id=="outer":set_mode("map");hud.location=9
		elif id in ["offshore","special","shelf","strange"]:
			hud.visible=true
			set_mode("tasks")
			hud.mission_pick={"offshore":13,"special":20,"shelf":29,"strange":42}[id]
		elif id=="search":
			hud.visible=true
			set_mode("guide")
			hud.query.text=opts.get("query","蝶鱼")
			hud.search(hud.query.text)
		elif id in menus:set_mode("play" if id in ["zoom","sonar","nav"] else id,opts.get("fish",""))
		if id.begins_with("host"):
			var home=fauna.colonies[clampi(int(id.substr(4)),0,fauna.colonies.size()-1)]
			var dir=deg_to_rad(float(opts.get("bearing",35.)))
			var range_m=float(opts.get("distance",1.63))
			var pivot=home.host_p+Vector3.UP*home.host_size*.238
			var off=Vector3(sin(dir),.51,cos(dir))*range_m
			var place=pivot+off
			reef.refresh(place,true)
			place=reef.safe_position(place)
			var sight=pivot-place
			a=[place.x,place.y,place.z,rad_to_deg(asin(sight.normalized().y)),rad_to_deg(atan2(-sight.x,-sight.z))]
			print("NEST ",id," ",home.key," at ",place," preset ",a)
		if opts.has("pose"):a=opts.pose.split_floats(",")
		cam.position=Vector3(a[0],a[1],a[2])
		cam.rotation_degrees=Vector3(a[3],a[4],0)
		eye=cam.position
		yaw=cam.rotation.y
		pitch=cam.rotation.x
		site=logbook.closest(eye)
		cam.fov=float(opts.get("fov",65))
		sea.change_sun(int(opts.get("sun",a[5] if a.size()>5 else 0)))
		sea.lamp_mode=int(opts.get("lamp",0))
		sea.clock=float(opts.get("time",1.))
		sea.update_ocean(0.,true)
		reef.refresh(cam.position,true)
		if opts.has("bench"):reef.breakdown(id)
		fauna.update(cam.position,0.,true)
		telephoto=id=="zoom"
		if telephoto:cam.fov=32.
		if id=="sonar":sonar()
		if id=="nav":logbook.target=logbook.next_subject();update_mark()
		help_time=24. if id=="play" else 0.
		if mode=="play":aim=fauna.identify(cam)
		print("NEAR ",fauna.nearby.size()," groups ",fauna.visible_animals," swimmers, ",fauna.shadow_count," light blockers")
		wake.calm()
		if opts.has("exhale"):bubbles.begin()
		var frames=int(opts.get("frames",18))
		var responses=fauna.local_responses
		var t0=Time.get_ticks_usec()
		for i in range(frames):
			if i==6:t0=Time.get_ticks_usec()
			var dt=1./60. if opts.has("motion") else 0.
			if dt>0:
				sea.update_ocean(dt)
				fauna.update(cam.position,dt)
				if opts.has("exhale"):bubbles.advance(true)
				wake.advance(Vector3(0.,0.,-3.7 if opts.has("swift") else 0.))
			if hud.visible:hud.advance(dt)
			await RenderingServer.frame_post_draw
		var t=(Time.get_ticks_usec()-t0)*.001
		print("BEHAVIOUR ",id," avoidance events ",fauna.local_responses-responses," surface reflection ",snappedf(sea.shell.material_override.get_shader_parameter("mirror_weight"),.01))
		print("PROFILE ",id, " draw calls ", Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," faces ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME), " ms ", snappedf(t/max(1,frames-6),.01)," graphics MB ",snappedf(Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.,.1))
		var path=file_base+opts.get("prefix","")+id+".png"
		get_viewport().get_texture().get_image().save_png(path)
	print("Finished after (ms) ",Time.get_ticks_msec()-start_msec)
	get_tree().quit()






func inspect_animals(file_base):
	var ids=opts.inspect.split(",")
	var angles=opts.get("angles","-0.24:0.08,0:1.46,-1.47:0.12").split(",")
	hud.specimen.transparent_bg=false
	set_mode("guide")
	sea.clock=0.
	for item in ids:
		if item.is_valid_int():item=fauna.library[int(item)-1].key
		hud.filter_guide(item)
		for i in angles.size():
			var a=angles[i].split_floats(":")
			hud.spin=a[0]
			hud.tilt=a[1]
			hud.zoom=float(opts.get("zoom",1.))
			hud.update_model()
			var rect=hud.body.mesh.get_aabb()
			var box=Transform3D(hud.body.basis,Vector3.ZERO)*rect
			hud.observatory.size=maxf(.36,maxf(box.size.x*.59,box.size.y*1.08))
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			var img=hud.specimen.get_texture().get_image()
			img.save_png(file_base+opts.get("prefix","mesh_")+item+"_"+str(i)+".png")
	print("VISUAL REVIEW ",ids.size()," species ",angles.size()," vantage points")
	get_tree().quit()

