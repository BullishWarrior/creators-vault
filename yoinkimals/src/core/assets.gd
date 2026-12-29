class_name Assets
## Loads generated meshes / textures and hands out shared materials.
static var _mesh := {}
static var _tex := {}
static var _sh := {}

static func mesh(n: String) -> ArrayMesh:
	if _mesh.has(n): return _mesh[n]
	var b := FileAccess.get_file_as_bytes("res://assets/gen/%s.ymesh" % n)
	assert(b.size() > 12 and b.decode_s32(0) == 0x4b59, "bad mesh " + n)
	var vc := b.decode_s32(4); var ic := b.decode_s32(8); var o := 12
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = b.slice(o, o + vc * 12).to_vector3_array(); o += vc * 12
	a[Mesh.ARRAY_NORMAL] = b.slice(o, o + vc * 12).to_vector3_array(); o += vc * 12
	a[Mesh.ARRAY_COLOR] = b.slice(o, o + vc * 16).to_color_array(); o += vc * 16
	a[Mesh.ARRAY_TEX_UV] = b.slice(o, o + vc * 8).to_vector2_array(); o += vc * 8
	a[Mesh.ARRAY_TEX_UV2] = b.slice(o, o + vc * 8).to_vector2_array(); o += vc * 8
	a[Mesh.ARRAY_INDEX] = b.slice(o, o + ic * 4).to_int32_array()
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_mesh[n] = m
	return m

static func tex(n: String) -> Texture2D:
	if not _tex.has(n):
		var i := Image.new()
		i.load_png_from_buffer(FileAccess.get_file_as_bytes("res://assets/gen/%s.pngx" % n))
		i.generate_mipmaps()
		_tex[n] = ImageTexture.create_from_image(i)
	return _tex[n]

static func material(shader: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	if not _sh.has(shader): _sh[shader] = load("res://shaders/%s.gdshader" % shader)
	m.shader = _sh[shader]
	if shader in ["world", "character"]: m.set_shader_parameter("grime", tex("grime"))
	if shader == "sign": m.set_shader_parameter("atlas", tex("signs"))
	return m

static func part(parent: Node, n: String, mat: Material) -> MeshInstance3D:
	var i := MeshInstance3D.new()
	i.mesh = mesh(n); i.material_override = mat; i.name = n
	i.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(i)
	return i
