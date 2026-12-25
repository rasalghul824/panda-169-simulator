extends SceneTree
## Icone della cassetta: xvfb-run godot --path game --rendering-method gl_compatibility -s res://test/fai_icone.gd  -> res://icone/attrezzi.png, celle nell'ordine di attrezzi.json.
const LATO := 96
const RIGA := 16
func _init() -> void:
	_vai()
func _vai() -> void:
	await process_frame
	var g: Node3D = load("res://modelli/attrezzi.glb").instantiate()
	var v := SubViewport.new()
	v.size = Vector2i(LATO, LATO) * 2
	v.transparent_bg = true
	v.own_world_3d = true
	v.msaa_3d = Viewport.MSAA_8X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(v)
	var amb := WorldEnvironment.new()
	amb.environment = Environment.new()
	amb.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	amb.environment.ambient_light_color = Color.WHITE
	amb.environment.ambient_light_energy = 1.0
	amb.environment.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var cielo := Sky.new()
	var volta := ProceduralSkyMaterial.new()
	volta.ground_bottom_color = Color(0.55, 0.56, 0.58)
	volta.ground_horizon_color = Color(0.95, 0.95, 0.95)
	volta.sky_top_color = Color(0.5, 0.52, 0.55)
	volta.sky_horizon_color = Color.WHITE
	cielo.sky_material = volta
	amb.environment.sky = cielo
	v.add_child(amb)
	var luce := DirectionalLight3D.new()
	luce.rotation = Vector3(-0.9, 0.5, 0)
	v.add_child(luce)
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.near = 0.01
	cam.far = 20.0
	v.add_child(cam)
	var ids: Array = JSON.parse_string(FileAccess.get_file_as_string("res://dati/attrezzi.json")).attrezzi.keys()
	var atlante := Image.create(LATO * RIGA, LATO * ceili(ids.size() / float(RIGA)), false, Image.FORMAT_RGBA8)
	for i in ids.size():
		var n := g.get_node_or_null(NodePath(ids[i]))
		if n == null:
			continue
		n = n.duplicate()
		v.add_child(n)
		var b: AABB = n.mesh.get_aabb()
		var lungo := b.size.x > b.size.y * 1.5 or b.size.z > b.size.y * 1.5
		var dir := Vector3(0.25, 1.0, 0.75).normalized() if lungo else Vector3(0.55, 0.45, 1.0).normalized()
		cam.look_at_from_position(b.get_center() + dir * 5.0, b.get_center(), Vector3(1, 0.4, -1).normalized() if lungo else Vector3.UP)
		var m := 0.0
		for c in 8:
			var q := cam.global_transform.affine_inverse() * b.get_endpoint(c)
			m = maxf(m, maxf(absf(q.x), absf(q.y)))
		cam.size = m * 2.05
		for k in 3:
			await RenderingServer.frame_post_draw
		var im := v.get_texture().get_image()
		im.convert(Image.FORMAT_RGBA8)
		im.resize(LATO, LATO, Image.INTERPOLATE_LANCZOS)
		atlante.blit_rect(im, Rect2i(0, 0, LATO, LATO), Vector2i(i % RIGA, i / RIGA) * LATO)
		n.free()
	DirAccess.make_dir_recursive_absolute("res://icone")
	atlante.save_png("res://icone/attrezzi.png")
	quit()
