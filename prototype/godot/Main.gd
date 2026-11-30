extends Control

const FANTASY := {
	"name": "ХОЛЬМГАРДР",
	"speaker": "ХЕЛЬГИ",
	"bg": preload("res://art/fantasy_bg.png"),
	"portrait": preload("res://art/fantasy_portrait.png"),
	"text": "Ты пришёл за водой или за правдой?",
	"choices": [
		["За тем, что дешевле.", "Тогда тебе к северной цистерне. Там торгует человек, который умеет и то, и другое."],
		["За правдой.", "Правда стоит дороже воды. И её здесь не продают."],
		["Промолчать.", "Молчание — тоже ответ. Но не всегда хороший."],
	],
}

const MODERN := {
	"name": "ГОРОД",
	"speaker": "КИРИЛЛ",
	"bg": preload("res://art/modern_bg.png"),
	"portrait": preload("res://art/modern_portrait.png"),
	"text": "Ты опять не выходишь из комнаты?",
	"choices": [
		["Мне и здесь нормально.", "Нормально — это когда не смотришь в окно и не считаешь шаги до двери."],
		["Я работаю.", "Ты работаешь, чтобы не выходить. Это не одно и то же."],
		["Уходи.", "Дверь заперта с твоей стороны. Я просто напоминаю."],
	],
}

var branch := "fantasy"
var font: FontFile
var bg: TextureRect
var portrait: TextureRect
var speaker: Label
var body: Label
var world: Label
var hint: Label
var buttons: Array[Button] = []


func _ready() -> void:
	_make_font()
	_build()
	var args := OS.get_cmdline_user_args()
	var shot := ""
	for a in args:
		if a.begins_with("--branch="):
			branch = a.substr("--branch=".length())
		elif a.begins_with("--shot="):
			shot = a.substr("--shot=".length())
	_show(branch)
	if shot != "":
		await get_tree().process_frame
		await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(shot)
		get_tree().quit()


func _make_font() -> void:
	font = FontFile.new()
	font.load_dynamic_font("res://fonts/NotoSans-Regular.ttf")
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	font.hinting = TextServer.HINTING_NONE


func _build() -> void:
	bg = TextureRect.new()
	bg.position = Vector2.ZERO
	bg.size = Vector2(320, 200)
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(bg)

	var frame := ColorRect.new()
	frame.position = Vector2(7, 7)
	frame.size = Vector2(66, 66)
	frame.color = Color(0.08, 0.07, 0.06)
	add_child(frame)
	var edge := ColorRect.new()
	edge.position = Vector2(7, 7)
	edge.size = Vector2(66, 66)
	edge.color = Color(0.45, 0.38, 0.26, 0.0)
	edge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(edge)
	portrait = TextureRect.new()
	portrait.position = Vector2(8, 8)
	portrait.size = Vector2(64, 64)
	portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(portrait)

	var panel := TextureRect.new()
	panel.position = Vector2(0, 124)
	panel.size = Vector2(320, 76)
	panel.texture = preload("res://art/dialogue_frame.png")
	panel.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(panel)

	world = _label("", 9, Color(0.86, 0.78, 0.58))
	world.position = Vector2(250, 8)
	world.size = Vector2(64, 10)
	world.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT

	hint = _label("TAB: мир  1-3  R: сброс", 10, Color(0.55, 0.6, 0.55))
	hint.position = Vector2(80, 8)
	hint.size = Vector2(168, 10)

	speaker = _label("", 9, Color(0.95, 0.78, 0.35))
	speaker.position = Vector2(8, 127)
	speaker.size = Vector2(70, 12)

	body = _label("", 10, Color(0.9, 0.86, 0.72))
	body.position = Vector2(8, 141)
	body.size = Vector2(186, 54)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.vertical_alignment = VERTICAL_ALIGNMENT_TOP

	for i in 3:
		var b := Button.new()
		b.position = Vector2(200, 138 + i * 17)
		b.size = Vector2(114, 15)
		b.flat = false
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_font_override("font", font)
		b.add_theme_font_size_override("font_size", 10)
		b.add_theme_color_override("font_color", Color(0.86, 0.80, 0.66))
		b.add_theme_color_override("font_hover_color", Color(1.0, 0.86, 0.45))
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.08, 0.07, 0.06, 0.9)
		sb.border_width_left = 1
		sb.border_width_right = 1
		sb.border_width_top = 1
		sb.border_width_bottom = 1
		sb.border_color = Color(0.30, 0.25, 0.19)
		b.add_theme_stylebox_override("normal", sb)
		var hover := sb.duplicate()
		hover.bg_color = Color(0.16, 0.12, 0.08, 0.95)
		hover.border_color = Color(0.55, 0.40, 0.22)
		b.add_theme_stylebox_override("hover", hover)
		b.add_theme_stylebox_override("pressed", hover)
		b.pressed.connect(_choose.bind(i))
		add_child(b)
		buttons.append(b)


func _label(text: String, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	add_child(l)
	return l


func _show(id: String) -> void:
	var data: Dictionary = FANTASY if id == "fantasy" else MODERN
	bg.texture = data["bg"]
	portrait.texture = data["portrait"]
	world.text = data["name"]
	speaker.text = data["speaker"]
	body.text = data["text"]
	for i in buttons.size():
		buttons[i].text = data["choices"][i][0]
		buttons[i].disabled = false
		buttons[i].modulate = Color.WHITE


func _choose(i: int) -> void:
	var data: Dictionary = FANTASY if branch == "fantasy" else MODERN
	body.text = data["choices"][i][1]
	for b in buttons:
		b.disabled = true
		b.modulate = Color(1, 1, 1, 0.55)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		match event.keycode:
			KEY_TAB:
				branch = "modern" if branch == "fantasy" else "fantasy"
				_show(branch)
			KEY_1:
				_choose(0)
			KEY_2:
				_choose(1)
			KEY_3:
				_choose(2)
			KEY_R:
				_show(branch)
