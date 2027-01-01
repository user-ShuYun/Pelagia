extends SceneTree
func _initialize():
	var blob=FileAccess.get_file_as_bytes(ProjectSettings.globalize_path("res://../build/atlas.data"))
	var im=Image.create_from_data(1441,1441,false,Image.FORMAT_RGB8,blob)
	im.generate_mipmaps()
	var tex=ImageTexture.create_from_image(im)
	assert(ResourceSaver.save(tex,"res://assets/ocean/atlas.res",ResourceSaver.FLAG_COMPRESS)==OK)
	quit()


