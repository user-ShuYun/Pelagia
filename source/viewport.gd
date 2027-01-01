extends SceneTree
func _initialize():
	for k in ClassDB.class_get_integer_constant_list("Viewport"):
		if "AA_" in k or "SCALING" in k:print(k," ",ClassDB.class_get_integer_constant("Viewport",k))
	quit()

