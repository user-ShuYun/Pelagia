extends RefCounted
## Guided dives. Each knot is an offset in world metres from the station,
## a pitch and yaw in degrees and a fraction of the diver's normal FOV.
## All travel uses the actual player sweep so the player can leave a path
## with no discontinuity. The active school is never a separate cinematic prop.
const Survey=preload("res://scripts/survey.gd")
const PATHS={
	"A":[[-.35,-.16,-1.19,-4.,2.,.83],[-1.03,-1.16,-2.48,-24.,39.,.67],[-1.64,-1.53,-2.92,-20.,28.,.52],[-1.97,-1.31,-2.38,-17.,4.,.73]],
	"B":[[.81,-.51,-1.54,-19.,-.8,.86],[1.05,-1.13,-3.13,-12.,10.,.68],[.32,-.72,-4.31,-8.,18.,.73],[-1.87,.48,-5.95,4.,29.,.92]],
	"C":[[-.94,-.37,-2.97,6.,-6.,.91],[-.35,-.39,-6.11,4.,-5.,.85],[.38,-.48,-8.64,1.,3.,.90],[.24,-.17,-10.93,10.,9.,.98]],
	"D":[[-1.44,-.43,-2.32,-19.,35.,.87],[-3.56,-.74,-4.12,-23.,27.,.84],[-6.45,-.81,-5.24,-20.,12.,.87],[-9.84,-1.85,-6.66,-10.,-4.,.94]],
	"E":[[.34,.36,-1.41,9.,-8.,.91],[.53,1.49,-2.96,20.,-17.,.89],[.08,2.83,-4.72,31.,-24.,.93],[-1.17,4.47,-6.75,25.,-31.,.97]],
	"F":[[1.36,-.74,-1.88,6.,-4.,.81],[6.28,-1.39,-3.27,8.,-36.,.76],[13.48,-2.06,-3.09,13.,-75.,.83],[18.41,-2.14,.08,19.,-106.,.94]],
	"G":[[-1.1,.24,-2.21,5.,3.,.81],[-1.64,1.23,-4.31,4.,12.,.73],[-1.27,.49,-6.04,4.,22.,.80],[.37,-1.47,-8.33,9.,16.,.87]],
	"I":[[-.17,-.37,-1.69,-4.,.5,.74],[.51,-.94,-3.52,-5.,-14.,.73],[1.66,-1.72,-4.96,-11.,-31.,.82],[3.67,-2.19,-5.71,-8.,-50.,.92]],
	"H":[[-.66,-.73,-1.62,-11.,4.,.85],[-1.91,-1.43,-3.29,-8.,-5.,.85],[-2.91,-.72,-5.46,-3.,-18.,.92],[-2.23,.97,-7.59,8.,-31.,.91]],
	"J":[[-1.36,-.57,-1.07,11.,5.,.79],[3.22,-1.31,-2.65,9.,-21.,.76],[10.64,-1.41,-3.56,14.,-50.,.86],[18.98,-1.71,-3.58,18.,-85.,.88]],
	"K":[[-1.29,-.72,-2.51,12.,-5.,.91],[-1.27,-.14,-5.02,7.,-8.,.93],[1.52,-.34,-7.78,13.,26.,.99],[4.62,-2.35,-9.76,30.,87.,.98]],
	"L":[[-1.46,-.11,-1.67,5.,-9.,.88],[-1.82,-1.54,-3.03,16.,-19.,.87],[-.4,-2.52,-4.46,33.,-14.,.91],[1.53,-2.63,-5.75,46.,21.,.94]],
	"M":[[-1.21,-.46,-1.64,-8.,6.,.82],[-.52,-.96,-2.85,-6.,-10.,.67],[1.39,-.72,-4.97,-2.,-17.,.75],[2.59,.35,-6.44,-8.,-8.,.81]],
	"N":[[.37,-.61,-2.4,4.,-3.,.88],[-.29,-.83,-6.54,6.,-1.,.83],[-1.21,-.63,-10.62,6.,4.,.94],[-1.13,.17,-13.74,12.,6.,.98]],
	"O":[[-2.85,-.6,-1.93,-12.,-11.,.91],[-5.83,-.33,-4.41,-17.,-27.,.82],[-7.37,.68,-7.51,-25.,-45.,.83],[-7.84,.79,-11.17,-30.,-68.,.93]],
	"P":[[-2.37,-.69,-3.13,6.,5.,.77],[-5.19,-.48,-6.82,4.,9.,.77],[-6.76,-.35,-10.71,3.,6.,.86],[-6.12,-.72,-13.72,7.,29.,.93]],
	"Q":[[.96,-.59,-1.47,-7.,-9.,.79],[2.15,-1.02,-2.85,-7.,6.,.73],[2.74,-.37,-4.73,-3.,17.,.79],[1.74,.5,-6.17,1.,27.,.94]],
	"R":[[1.24,-1.21,-4.58,-8.,5.,.90],[.02,-2.54,-10.74,-2.,.4,.84],[0.,-2.55,-17.82,.2,.0,.93],[0.,-2.52,-24.35,1.4,1.,.99]]
}
# Time within a coordinated pass at the moment of an inter-site cut. Only
# featured wildlife in the destination is cued. Free swimming never re-phases
# an encounter, and the elapsed ocean time and day lighting are unaffected.
const PASSES={"A":.5,"B":1.1,"F":-6.3,"G":-1.81,"I":-2.94,"H":.45,"J":-6.59,"K":-2.17,"M":-2.37,"P":-4.21,"Q":.03}
const SUBJECTS={
	"F":["rhincodon_typus",.914],
	"G":["sphyrna_mokarran",.74],
	"I":["architeuthis_dux",.57],
	"J":["megaptera_novaeangliae",.94],
	"K":["maiwashi",.88],
	"M":["chelonia_mydas",.69],
	"P":["nishin",.61]
}
var leg=""
var origin=Vector3.ZERO
var knots=PackedVector3Array()
var views=PackedVector3Array()
var field=1.
var target
var weight=0.
var off_route=false
var glide=Vector3.ZERO
var gaze=Vector2.ZERO

func arrive(g,index:int,directed:bool):
	var row=Survey.SITES[index]
	var code=row[0]
	if not PASSES.has(code):return
	if not directed and g.eye.distance_squared_to(row[3])<1600.:return
	var at:float=PASSES[code]
	if not directed:
		# Allow small variations when jumping to a station from the map.
		at=at*.36+.75+sin(g.sea.clock*.431)*1.23
	var shift=at-g.sea.clock
	for s in g.fauna.runs:
		if s.zone==code and s.curated:s.pass_offset=shift

func begin(g):
	var row=Survey.SITES[g.tour_index]
	leg=row[0]
	origin=row[3]
	off_route=g.eye.distance_to(origin)>2.33
	target=null
	weight=0.
	field=1.
	glide=Vector3.ZERO
	gaze=Vector2(g.pitch,g.yaw)
	if off_route:
		# Fade to the nearest station rather than steering through obstacles.
		g.tour_time=23.62
		return
	knots=PackedVector3Array([g.eye-origin])
	views=PackedVector3Array([Vector3(row[4],row[5],1.)])
	for stop in PATHS[leg]:
		knots.append(Vector3(stop[0],stop[1],stop[2]))
		views.append(Vector3(stop[3],stop[4],stop[5]))
	if leg in SUBJECTS:
		var subject=SUBJECTS[leg]
		for s in g.fauna.habitats[subject[0]]:
			if s.zone!=leg or not s.curated or not s.active:continue
			if target==null or s.length>target.length:target=s
		weight=subject[1]

func interpolate(points:PackedVector3Array,at:float) -> Vector3:
	var i=clampi(floori(at),0,3)
	return points[i].cubic_interpolate(points[i+1],points[maxi(0,i-1)],points[mini(4,i+2)],clampf(at-i,0.,1.))

func frame(g,dt:float):
	if off_route:return
	var t=clampf(g.tour_time/27.,0.,1.)
	var where=interpolate(knots,4.*t)+origin
	var angles=interpolate(views,4.*t)
	glide=((where-g.eye)*3.94).limit_length(1.68)
	field=clampf(angles.z,.51,1.04)
	var pitch=deg_to_rad(angles.x)
	var yaw=deg_to_rad(angles.y)
	if target and target.active and target.node.visible:
		var point:Vector3=target.centre if target.vortex else target.group[0].p
		var delta=point-g.eye
		var dist=delta.length()
		var influence=weight*smoothstep(.0,3.24,g.tour_time)*smoothstep(1.6,4.07,dist)*(1.-smoothstep(25.,43.,dist))
		var bearing=atan2(-delta.x,-delta.z)
		var turn=angle_difference(yaw,bearing)
		influence*=1.-smoothstep(1.81,2.98,absf(turn))
		yaw+=turn*influence
		pitch=lerpf(pitch,asin(clampf(delta.y/maxf(.001,dist),-.962,.962)),influence)
	gaze=Vector2(pitch,yaw)
	if g.sea.clock-g.last_input>2.5 and not g.telephoto:
		# Smooth recentering after the player looks around or uses the zoom.
		var mix=1.-exp(-dt*2.09)
		g.yaw=wrapf(g.yaw+clampf(angle_difference(g.yaw,yaw)*mix,-dt*.49,dt*.49),-PI,PI)
		g.pitch+=clampf((pitch-g.pitch)*mix,-dt*.39,dt*.39)

