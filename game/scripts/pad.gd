extends RefCounted
## Standard-layout controllers. Mode changes clear held controls, and left
## and right sticks have radial dead zones with separate response curves.
var g
var active=false
var device=-1
var axes=[0.,0.,0.,0.,0.,0.]
var buttons={}
var menu_axis=Vector2i.ZERO
var repeat_delay=0.
var selected=0
var trigger=false
var sprint=false
const LEFT=.184
const RIGHT=.161

func setup(game):
	g=game
	Input.joy_connection_changed.connect(connection)

func connection(id:int,is_connected:bool):
	if is_connected or device!=id:return
	if trigger:g.telephoto=false
	if active and g.mode=="play":g.open_menu("pause")
	reset()
	device=-1
	active=false

func reset():
	axes.fill(0.)
	buttons.clear()
	trigger=false
	sprint=false
	selected=0
	menu_axis=Vector2i.ZERO
	repeat_delay=0.

func prefer_keyboard():
	if not active:return
	if trigger:g.telephoto=false
	active=false
	reset()

func vector(v:Vector2,dz:float,curve:float):
	var length0=v.length()
	if length0<=dz:return Vector2.ZERO
	var strength=clampf((length0-dz)/(1.-dz),.0,1.)
	return v/length0*pow(strength,curve)

func swim()->Vector2:
	if not active:return Vector2.ZERO
	return vector(Vector2(axes[0],axes[1]),LEFT,1.39)
func camera()->Vector2:
	if not active:return Vector2.ZERO
	return vector(Vector2(axes[2],axes[3]),RIGHT,1.61)
func held(button:int)->bool:
	return active and buttons.get(button,false)
func lift():
	return int(held(JOY_BUTTON_RIGHT_SHOULDER))-int(held(JOY_BUTTON_LEFT_SHOULDER))

func key(code):
	var e=InputEventKey.new()
	e.pressed=true
	e.keycode=code
	g.control_input(e)

func menu_move(dx:int,dy:int):
	var hud=g.hud
	hud.hot="" if g.mode in ["guide","album","map","tasks"] else hud.hot
	if g.mode=="settings":
		if dy!=0:
			selected=posmod(selected+dy,hud.CONFIG.size())
			g.chime("hover")
		var k=hud.CONFIG[selected][0]
		hud.hot=("-" if dx<0 else "+")+k
		if dx!=0:g.action(hud.hot)
	elif g.mode=="album":
		if g.logbook.pages:hud.open_album(hud.album_index+dx+dy)
	elif g.mode=="map" and dx!=0:g.action("flipregion")
	elif g.mode=="tasks" and dx!=0:key(KEY_LEFT if dx<0 else KEY_RIGHT)
	elif dx!=0:key(KEY_LEFT if dx<0 else KEY_RIGHT)
	elif dy!=0:key(KEY_UP if dy<0 else KEY_DOWN)

func action(which:int):
	if g.mode=="play":
		match which:
			JOY_BUTTON_START:key(KEY_ESCAPE)
			JOY_BUTTON_BACK:key(KEY_P)
			JOY_BUTTON_LEFT_STICK:sprint=not sprint
			JOY_BUTTON_RIGHT_STICK:key(KEY_Q)
			JOY_BUTTON_A:key(KEY_R)
			JOY_BUTTON_B:key(KEY_H if trigger else KEY_F)
			JOY_BUTTON_X:key(KEY_E)
			JOY_BUTTON_Y:key(KEY_L)
			JOY_BUTTON_DPAD_LEFT:key(KEY_M)
			JOY_BUTTON_DPAD_RIGHT:key(KEY_J)
			JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN:
				if trigger:
					var factor=1.1892 if which==JOY_BUTTON_DPAD_UP else .8409
					g.lens_zoom=clampf(g.lens_zoom*factor,1.2,6.)
				else:key(KEY_T if which==JOY_BUTTON_DPAD_UP else KEY_O)
			JOY_BUTTON_RIGHT_SHOULDER,JOY_BUTTON_LEFT_SHOULDER:g.touring=false
		return
	var h=g.hud
	if h.query.has_focus():h.query.release_focus()
	match which:
		JOY_BUTTON_START:
			if g.mode=="title":g.action("dive")
			elif g.expedition:g.resume()
			else:g.back()
		JOY_BUTTON_B:g.back()
		JOY_BUTTON_A:
			match g.mode:
				"map":g.action("travel")
				"guide":g.action("find" if h.selection else "reset_search")
				"tasks":g.action("assign")
				"settings":menu_move(1,0)
				"album":
					if not g.logbook.pages:g.action("dive")
					elif g.logbook.pages[h.album_index].key:g.action("entry")
					else:g.back()
				_:key(KEY_ENTER)
		JOY_BUTTON_DPAD_UP:menu_move(0,-1)
		JOY_BUTTON_DPAD_DOWN:menu_move(0,1)
		JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_LEFT_SHOULDER:menu_move(-1,0)
		JOY_BUTTON_DPAD_RIGHT,JOY_BUTTON_RIGHT_SHOULDER:menu_move(1,0)
		JOY_BUTTON_X:
			match g.mode:
				"map":g.action("waypoint")
				"guide":g.action("scope"+str((h.scope+1)%4))
				"tasks":g.action("subject0")
				"title","pause":g.open_menu("map")
		JOY_BUTTON_Y:
			match g.mode:
				"guide":
					if h.selection and g.logbook.filed.has(g.fauna.library[h.book_index].key):g.action("sample")
				"pause","title":g.open_menu("guide")
				"tasks":g.action("subject1")
		JOY_BUTTON_RIGHT_STICK:
			if g.mode=="tasks":g.action("subject2")

func route(ev)->bool:
	if ev is InputEventJoypadButton:
		if not ev.pressed:
			if ev.device==device:buttons.erase(ev.button_index)
			return true
		if device!=ev.device:reset()
		active=true
		device=ev.device
		buttons[ev.button_index]=true
		if not g.shooting:action(ev.button_index)
		return true
	if ev is InputEventJoypadMotion:
		var n=int(ev.axis)
		if n>=axes.size() or n<0:return true
		if not active or ev.device!=device:
			if absf(ev.axis_value)<.34:return true
			if ev.device!=device:reset()
			device=ev.device
			active=true
		var prev=axes[n]
		axes[n]=ev.axis_value
		if g.mode=="play":
			if n==JOY_AXIS_TRIGGER_LEFT:
				if not trigger and axes[n]>.45:trigger=true
				if trigger and axes[n]<.23:trigger=false
				g.telephoto=trigger
			elif n==JOY_AXIS_TRIGGER_RIGHT and axes[n]>.68 and prev<=.68 and not g.shooting:
				g.photograph()
			if n<=1 and swim().length_squared()>.006:g.touring=false
		return true
	return false

func advance(dt:float):
	if not active or g.shooting:return
	var l=swim()
	var r=camera()
	if g.mode=="play":
		if l.length_squared()>.0001 or lift()!=0:g.touring=false
		if r.length_squared()>.00001:
			var multiplier=clampf(g.logbook.prefs.sensitivity/.0021,.58,2.17)
			var scalar=dt*2.36*multiplier*g.cam.fov/g.logbook.prefs.fov
			g.yaw=wrapf(g.yaw-r.x*scalar,-PI,PI)
			g.pitch=clampf(g.pitch+r.y*scalar*.781*(1. if g.logbook.prefs.invert else -1.),-1.545,1.545)
			g.last_input=g.sea.clock
		return
	if g.mode=="guide":
		if r.length_squared()>.001:
			g.hud.spin+=r.x*dt*2.65
			g.hud.tilt=clampf(g.hud.tilt+r.y*dt*2.26,-1.46,1.46)
			g.hud.dragged_at=g.hud.clock
		g.hud.zoom=clampf(g.hud.zoom+(axes[5]-axes[4])*dt*.94,.62,2.1)
	var d=Vector2i.ZERO
	if l.length()>.33:
		if absf(l.x)>absf(l.y):d.x=signi(roundi(l.x*10.))
		else:d.y=signi(roundi(l.y*10.))
	repeat_delay-=dt
	if d!=Vector2i.ZERO and (d!=menu_axis or repeat_delay<=.0):
		repeat_delay=.36 if d!=menu_axis else .113
		menu_move(d.x,d.y)
	menu_axis=d

