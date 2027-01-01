extends RefCounted
## In-engine camera tracks. Recording uses the same level, actors, light,
## material code, depth post-processing and fonts as regular exploration.
## Time is sampled at a fixed cadence, independent of disk readback speed.
const Report=preload("res://scripts/survey.gd")
# Code, starting / ending camera position relative to the dive station,
# pitch, yaw, vertical FOV, initial ocean time, fractional follow, subject.
const CUTS=[
	["A",Vector3(-.31,3.61,.69),Vector3(-.19,.04,-.11),Vector3(39.,-24.,68.),Vector3(4.,-5.,64.),.58,.0,""],
	["A",Vector3(-.49,-.01,.34),Vector3(.35,-.37,-1.83),Vector3(-1.1,2.,57.),Vector3(-3.7,-7.,41.),.0,.0,""],
	["A",Vector3(-1.04,-1.27,-2.64),Vector3(-1.608,-1.596,-2.88),Vector3(-22.,45.,31.),Vector3(-20.,28.,37.),.84,.0,""],
	["A",Vector3(.214,-.121,.61),Vector3(-.031,.0,-.69),Vector3(-4.,0.,62.),Vector3(-3.,0.,28.),-1.934,.978,"nanyouhagi"],
	["A",Vector3.ZERO,Vector3.ZERO,Vector3(-2.,0.,65.),Vector3(-2.,0.,65.),.7,.0,"nanyouhagi"],
	["M",Vector3(-.32,-.31,-.39),Vector3(-.79,-.04,-2.17),Vector3(-3.,3.,51.),Vector3(-9.,5.,39.),.0,.68,"chelonia_mydas"],
	["C",Vector3(-.89,-.4,1.21),Vector3(.47,-.24,-3.9),Vector3(3.,2.,66.),Vector3(13.,-7.,61.),.0,.0,""],
	["E",Vector3(-.41,-.331,1.44),Vector3(.84,.46,-2.416),Vector3(4.,-8.,61.),Vector3(24.,-14.,66.),.14,.0,""],
	["D",Vector3(-.18,.88,.52),Vector3(-1.6,-.19,-1.9),Vector3(-17.,43.,56.),Vector3(-15.,33.,53.),.51,.0,""],
	["R",Vector3(2.93,-.31,.41),Vector3(-1.51,-.77,-3.27),Vector3(-7.,9.,56.),Vector3(-4.,-4.,54.),.61,.0,""],
	["G",Vector3(-.87,-.477,-.41),Vector3(.72,.14,-2.32),Vector3(1.,0.,59.),Vector3(7.,-4.,51.),.0,.52,"sphyrna_mokarran"],
	["F",Vector3(1.94,-.187,-.47),Vector3(3.55,-.423,-3.96),Vector3(4.,-13.,50.),Vector3(5.,-18.,46.),.0,.724,"rhincodon_typus"],
	["I",Vector3(-.76,-.53,.33),Vector3(.47,-.92,-2.44),Vector3(-5.,3.,57.),Vector3(-8.,-7.,46.),.03,.61,"architeuthis_dux"],
	["L",Vector3(-.87,-.41,.289),Vector3(-.041,.361,-1.931),Vector3(1.,-9.,59.),Vector3(4.,-1.,54.),1.1,.0,""],
	["H",Vector3(.44,-.512,.76),Vector3(-1.11,-.465,-1.91),Vector3(-11.,4.,64.),Vector3(1.,4.,57.),.937,.0,""],
	["O",Vector3(-4.211,-.97,-1.93),Vector3(-2.17,-.66,-4.84),Vector3(-11.,-16.,62.),Vector3(-16.,-4.,56.),.11,.0,""],
	["K",Vector3(-1.52,-.536,1.57),Vector3(.11,-.321,-2.41),Vector3(9.,-7.,61.),Vector3(11.,3.,64.),.0,.0,""],
	["P",Vector3(-.291,-.77,.75),Vector3(-1.71,-.54,-2.4),Vector3(7.,4.,51.),Vector3(6.,.0,47.),.0,.32,"orcinus_orca"],
	["J",Vector3(-1.116,-.086,1.32),Vector3(2.133,-.426,-.81),Vector3(5.99,7.,56.),Vector3(5.41,-5.,53.),.0,.51,"megaptera_novaeangliae"],
	["A",Vector3(-.36,.016,.42),Vector3(.29,-.041,-.06),Vector3(-1.55,1.9,65.),Vector3(-1.93,-.81,65.),.0,.0,""]]
var g
var destination=""
var prefix=""
var fps=60
var seconds=3.75
var frame_count=0
var audition=false
var user_width=1920
var started=0
var identity=0
var portrait=0
var current=0
var site=-1
var school
var track
func cue(i):
	current=i
	track=CUTS[i]
	site=Report.SITES.find(g.logbook.location(track[0]))
	var start=Report.SITES[site][3]
	g.sea.change_sun(0)
	g.sea.clock=track[5]
	g.sea.pulse_start=-200.
	g.sea.lamp_mode=0
	g.cam.fov=track[3].z
	g.set_pose(start+track[1],deg_to_rad(track[3].x),deg_to_rad(track[3].y))
	g.set_mode("play")
	g.hud.visible=i in [3,4,19]
	g.help_time=0.
	g.toast_time=0.
	g.telephoto=false
	g.clean=false
	g.flash=0.
	g.fade=0.
	g.touring=false
	g.ping_remain=0.
	g.logbook.target=""
	g.mark.clear()
	g.site=site
	g.hud.clock=.0
	g.hud.panel_time=.0
	if i==19:g.set_mode("title")
	if i==4:g.set_mode("guide",track[7])
	school=null
	if track[7]:
		for s in g.fauna.nearby:
			if s.key==track[7] and s.zone==track[0]:
				school=s;break
	var distance=start+track[1]
	g.cam.position=distance
	g.sea.update_ocean(0.,true)
func move(t:float,dt:float):
	var k=clampf(t/seconds,0.,1.)
	var x=lerpf(k,smoothstep(.0,1.,k),.424)
	var p=Report.SITES[site][3]+track[1].lerp(track[2],x)
	var angle=track[3].lerp(track[4],x)
	if current==3:
		var w=smoothstep(1.14,2.87,t)
		angle.z=lerpf(62.,12.05,w)
		g.telephoto=w>.048
		g.lens_zoom=tan(deg_to_rad(62.)/2.)/tan(deg_to_rad(angle.z)/2.)
		g.flash=.85*(1.-smoothstep(3.357,3.663,t)) if t>=3.357 else 0.
	if current==4:
		g.hud.spin=-.83+1.43*x
		g.hud.tilt=.081+.176*sin(pi0(x))
		g.hud.dragged_at=g.hud.clock
	g.eye=p
	g.cam.position=p
	g.cam.rotation_degrees=Vector3(angle.x,angle.y,.27*sin(x*3.14159))
	g.cam.fov=angle.z
	g.reef.refresh(p,audition)
	g.sea.clock=track[5]+t
	g.sea.update_ocean(0.)
	g.fauna.update(p,dt,audition)
	g.wake.advance(Vector3.ZERO)
	if school and track[6]>.0 and school.active:
		var pt=school.group[mini(portrait,school.group.size()-1) if current==3 else 0].p
		var n=(pt-p).normalized()
		var heading=(-g.cam.basis.z).slerp(n,track[6]).normalized()
		g.cam.look_at(p+heading,Vector3.UP)
	g.pitch=g.cam.rotation.x
	g.yaw=g.cam.rotation.y
	if current==2:
		var anemone:Vector3=g.fauna.colonies[0].host_p
		g.cam.look_at(anemone+Vector3.UP*lerpf(.368,.314,x),Vector3.UP)
		g.sea.water.set_shader_parameter("focal_range",p.distance_to(anemone))
		g.sea.water.set_shader_parameter("photo_focus",.78)
	elif current==3:
		if t>=.37 and g.sea.pulse_start<-100.:g.sonar()
		for ping in g.pings:ping[1]=ping[3].group[0].p
		if t>1.8:g.pings.clear()
		g.aim=g.fauna.identify(g.cam)
		var d=g.aim.get("at",4.1)
		g.sea.water.set_shader_parameter("focal_range",d)
		g.sea.water.set_shader_parameter("photo_focus",.55*smoothstep(1.4,2.8,t))
	else:g.sea.water.set_shader_parameter("photo_focus",.0)
	if g.hud.visible:g.hud.advance(dt)
func pi0(t):return 3.14159265*t
func record(game,checks):
	g=game
	fps=int(g.opts.get("fps",60))
	frame_count=roundi(fps*seconds)
	audition=g.opts.has("audition")
	prefix=g.opts.get("prefix","reel_")
	destination=checks if audition else ProjectSettings.globalize_path("res://../build/take%02d/"%int(g.opts.movie))
	DirAccess.make_dir_recursive_absolute(destination)
	var selected=range(CUTS.size())
	if g.opts.has("cuts"):
		selected.clear()
		for n in g.opts.cuts.split(","):selected.append(int(n))
	portrait=int(g.opts.get("portrait",3))
	if audition and g.opts.has("variants"):selected=[3,3,3,3,3]
	started=Time.get_ticks_msec()
	for i in selected:
		if audition and g.opts.has("variants"):
			portrait=identity/3
			prefix=g.opts.get("prefix","portrait_")+str(portrait)+"_"
		cue(i)
		move(.0,.0)
		for w in 6:await RenderingServer.frame_post_draw
		var steps=3 if audition else frame_count
		var min_space=1e5
		var bad=0
		for j in steps:
			var t=[.0,seconds*.5,seconds-1./fps][j] if audition else float(j)/fps
			var dt=0. if j==0 else (t if audition else 1./fps)
			move(t,dt)
			if current==3 and j==(2 if audition else roundi(fps*3.35)):
				g.photograph()
			var p=g.cam.position
			min_space=minf(min_space,p.y-g.reef.floor_at(p.x,p.z))
			if g.reef.safe_position(p,.19).distance_to(p)>.019:bad+=1
			await RenderingServer.frame_post_draw
			if current==3 and j==(2 if audition else roundi(fps*3.35)):
				print("PHOTOGRAPH ",g.logbook.filed.keys())
			var img=g.get_viewport().get_texture().get_image()
			if identity==0:print("BUFFER ",img.get_size()," at ",fps," fps")
			var name=(prefix+"%02d_%d.png"%[i,j]) if audition else ("frame%06d.jpg"%(i*frame_count+j))
			var res=img.save_png(destination+name) if audition else img.save_jpg(destination+name,.987)
			if res!=OK:
				push_error("Frame output failed "+str(res))
				g.get_tree().quit(2)
				return
			identity+=1
		print("SHOT ",i," ",track[0]," clearance ",snappedf(min_space,.01)," obstructed ",bad," at (ms) ",Time.get_ticks_msec()-started," total ",identity)
	print("CAPTURE DONE ",identity)
	g.get_tree().quit()
