extends SceneTree
func _initialize():
	var b=FileAccess.get_file_as_bytes(ProjectSettings.globalize_path("res://../build/micro.data"))
	var data=Image.create_from_data(1024,1024,false,Image.FORMAT_RGBA8,b)
	data.generate_mipmaps()
	var tex=ImageTexture.create_from_image(data)
	assert(ResourceSaver.save(tex,"res://assets/ocean/micro.res",ResourceSaver.FLAG_COMPRESS)==OK)
	quit()
