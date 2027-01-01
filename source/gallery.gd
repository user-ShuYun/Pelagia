extends SceneTree
var base: Node3D
var camera: Camera3D
var labels: CanvasLayer
func _initialize():
	call_deferred("_run")

func _run():
	var args = OS.get_cmdline_user_args()
	var cat = args[0] if args else "c_"
	var content = args[1].split(",") if args.size()>=2 else []
	if not content:
		for name in DirAccess.get_files_at("res://assets/meshes/"):
			if name.begins_with(cat) and name.ends_with(".res"): content.append(name.get_basename().trim_prefix(cat))
	var env = Environment.new()
	env.background_mode=Environment.BG_COLOR
	env.background_color=Color("142633")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color(0.8,0.93,1.0)
	env.ambient_light_energy=.23
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.ssao_enabled=true
	env.ssao_radius=.08
	env.ssao_intensity=2.3
	env.ssao_power=1.8
	var wd=WorldEnvironment.new()
	wd.environment=env
	root.add_child(wd)
	var light=DirectionalLight3D.new()
	light.rotation_degrees=Vector3(-42,32,0)
	light.light_energy=1.04
	light.light_color=Color(1,.97,.9)
	root.add_child(light)
	labels=CanvasLayer.new()
	root.add_child(labels)
	camera=Camera3D.new()
	camera.projection=Camera3D.PROJECTION_ORTHOGONAL
	camera.size=5.0
	camera.position=Vector3(0,0,10)
	root.add_child(camera)
	var fish=cat=="f_"
	var columns=5 if fish else 6
	var rows=5
	if args.size()>=3:
		columns=int(args[2])
		rows=ceili(columns*.64)
		camera.size=rows
	var page=columns*rows
	for i in range(0,content.size(),page):
		for l in labels.get_children():l.queue_free()
		if base:base.queue_free()
		base=Node3D.new()
		root.add_child(base)
		for j in range(mini(page,content.size()-i)):
			var k = content[i+j]
			var path = "res://assets/meshes/"+cat+k+".res"
			if not ResourceLoader.exists(path):continue
			var node=MeshInstance3D.new()
			node.mesh=load(path)
			base.add_child(node)
			var material=StandardMaterial3D.new()
			material.roughness=.54
			if not fish: material.albedo_color=Color(.68,.59,.52)
			if fish:
				material.albedo_texture=load("res://assets/fauna/"+k+".webp")
				material.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				material.alpha_scissor_threshold=.33
				material.cull_mode=BaseMaterial3D.CULL_DISABLED
			node.material_override=material
			var x=(j%columns+.5)/float(columns)
			var y=((j/columns)+.5)/float(rows)
			var extent=node.mesh.get_aabb().size
			node.rotation_degrees=Vector3(0,-12,0) if fish else Vector3(20,-23,0)
			if args.size()>3:node.rotation_degrees=Vector3(float(args[3]),float(args[4]),0)
			var s=minf((rows*1.7778/columns-.12)/extent.x,.84/(extent.y+.25*extent.z))
			if not fish: s=.87
			node.scale=Vector3.ONE*s
			node.position=Vector3((x-.5)*rows*1.7778,(.5-y)*rows+.06,0)-node.basis*node.mesh.get_aabb().get_center()
			var label=Label.new()
			label.text=k
			label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
			label.size=Vector2(1600.0/columns,23)
			label.position=Vector2(x*1600.0-800.0/columns,y*900.0+450.0/rows-24)
			label.modulate=Color(.65,.82,1.0)
			labels.add_child(label)
		for frame in 7:await RenderingServer.frame_post_draw
		var shot=root.get_texture().get_image()
		var path=ProjectSettings.globalize_path("res://../checks/"+cat+"%02d.png"%(i/page))
		shot.save_png(path)
		print("Saved ",path)
	quit()

