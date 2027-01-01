extends SceneTree

func _initialize():
	var staging = ProjectSettings.globalize_path("res://../build/meshes/")
	var folder = DirAccess.open(staging)
	var n = 0
	var failures = 0
	var args = OS.get_cmdline_user_args()
	var prefix = args[0] if args else ""
	for name in folder.get_files():
		if not name.ends_with(".pm") or not name.begins_with(prefix): continue
		var src = staging + name
		var dst = "res://assets/meshes/" + name.get_basename() + ".res"
		if FileAccess.file_exists(dst) and FileAccess.get_modified_time(src) < FileAccess.get_modified_time(dst) and args.size() < 2: continue
		var f = FileAccess.open(src, FileAccess.READ)
		var nv = f.get_32()
		var ni = f.get_32()
		var flags = f.get_32()
		var lod = f.get_32()
		var a = []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = f.get_buffer(nv*12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = f.get_buffer(nv*12).to_vector3_array()
		if flags & 4: a[Mesh.ARRAY_TEX_UV] = f.get_buffer(nv*8).to_vector2_array()
		if flags & 8: a[Mesh.ARRAY_COLOR] = f.get_buffer(nv*16).to_color_array()
		if flags & 16: a[Mesh.ARRAY_TEX_UV2] = f.get_buffer(nv*8).to_vector2_array()
		a[Mesh.ARRAY_INDEX] = f.get_buffer(ni*4).to_int32_array()
		assert(f.get_position()==f.get_length())
		f.close()
		var m: ArrayMesh
		var levels = []
		if lod:
			var imp = ImporterMesh.new()
			imp.add_surface(Mesh.PRIMITIVE_TRIANGLES, a)
			imp.generate_lods(25.0, 60.0, [])
			for j in imp.get_surface_lod_count(0):
				levels.append("%d"%[imp.get_surface_lod_indices(0,j).size()/3])
			m = imp.get_mesh()
		else:
			m = ArrayMesh.new()
			m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		m.resource_name = name.get_basename()
		if ResourceSaver.save(m,dst,ResourceSaver.FLAG_COMPRESS) != OK: failures+=1
		n+=1
		if n<=5 or n%30==0: print("Baking ", name, "  ", ni/3, " faces  LOD ", levels)
	print("Assets baked ", n, " / errors ", failures)
	quit(failures)

