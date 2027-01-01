extends Control
## The boot emblem remains visible while the bathymetry, animals and audio
## are loaded. No artificial minimum duration on fast computers.
var logo=preload("res://assets/emblem.png")
var status="校准潜水设备"
var progress=.06
var face=SystemFont.new()
func _ready():
	mouse_filter=MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	face.font_names=PackedStringArray(["Microsoft YaHei UI","Microsoft YaHei","Noto Sans SC"])
	face.allow_system_fallback=true
func _draw():
	var view=get_viewport_rect().size
	draw_rect(Rect2(Vector2.ZERO,view),Color(.004,.045,.08))
	var c=view*.5
	draw_texture_rect(logo,Rect2(c-Vector2(64,64),Vector2(128.,128.)),false)
	var a=Vector2(c.x-140,c.y+137.)
	draw_string(face,a-Vector2(0.,24.),"深 澜     P E L A G I A",HORIZONTAL_ALIGNMENT_CENTER,280,21,Color("f1dbad"))
	draw_line(a,a+Vector2(280,0),Color("173641"),2.)
	draw_line(a,a+Vector2(280*progress,0),Color("86d5d0"),2.)
	draw_string(face,a+Vector2(0,38),status,HORIZONTAL_ALIGNMENT_CENTER,280,17,Color("88b7c7"))
func step(message:String,fraction:float):
	progress=fraction
	status=message
	queue_redraw()
	await RenderingServer.frame_post_draw
