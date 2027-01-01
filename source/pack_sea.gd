extends SceneTree
func _initialize():
	var f = FileAccess.open(ProjectSettings.globalize_path("res://../build/wave.data"), FileAccess.READ)
	var n=f.get_32()
	var layers=f.get_32()
	var images: Array[Image]=[]
	for i in range(layers):
		var im=Image.create_from_data(n,n,false,Image.FORMAT_RGB8,f.get_buffer(n*n*3))
		im.generate_mipmaps()
		images.append(im)
	var surface = Texture2DArray.new()
	var err=surface.create_from_images(images)
	print("Wave field ", surface.get_width(), " x ",surface.get_layers()," ", err)
	assert(err==OK)
	assert(ResourceSaver.save(surface,"res://assets/ocean/breakers.res",ResourceSaver.FLAG_COMPRESS)==OK)
	var b=FileAccess.get_file_as_bytes(ProjectSettings.globalize_path("res://../build/fractal.data"))
	var noise=Image.create_from_data(1024,1024,false,Image.FORMAT_RGBA8,b)
	noise.generate_mipmaps()
	var tex = ImageTexture.create_from_image(noise)
	assert(ResourceSaver.save(tex,"res://assets/ocean/fractal.res",ResourceSaver.FLAG_COMPRESS)==OK)
	quit()

