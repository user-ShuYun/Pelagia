extends SceneTree
# Rasterize the in-game vector emblem at each target resolution.
func _initialize():
	var svg=FileAccess.get_file_as_string("res://icon.svg")
	var ico=FileAccess.open("res://../build/pelagia.ico",FileAccess.WRITE)
	var widths=[16,24,32,40,48,64,96,128,256]
	var images=[]
	var pointer=6+16*widths.size()
	ico.store_16(0)
	ico.store_16(1)
	ico.store_16(widths.size())
	for px in widths:
		var crest=Image.new()
		var err=crest.load_svg_from_string(svg,float(px)*4./256.)
		assert(err==OK)
		crest.resize(px,px,Image.INTERPOLATE_LANCZOS)
		if px==128:crest.save_png("res://assets/emblem.png")
		var raw=crest.save_png_to_buffer()
		images.append(raw)
		ico.store_8(px%256)
		ico.store_8(px%256)
		ico.store_16(0)
		ico.store_16(1)
		ico.store_16(32)
		ico.store_32(raw.size())
		ico.store_32(pointer)
		pointer+=raw.size()
	for img in images:ico.store_buffer(img)
	ico.close()
	quit()
