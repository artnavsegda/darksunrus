extends Control

const TILE := 16
const BONE := Color(0.91, 0.87, 0.77)
const GOLD := Color(0.95, 0.78, 0.38)
const DIM := Color(0.62, 0.64, 0.58)
const INK := Color(0.05, 0.05, 0.06)

# Both realities share the same geometry: the gate and the stairwell are the
# same place. Tab swaps the world under the character's feet.
const WORLDS := {
	"fantasy": {
		"name": "ХОЛЬМГАРДР",
		"bg": preload("res://art/world_fantasy_bg.png"),
		"player": preload("res://art/player_fantasy.png"),
		"npc": preload("res://art/npc_fantasy.png"),
		"portrait": preload("res://art/portrait_fantasy.png"),
		"start": Vector2(176, 128),
		"npc_at": Vector2(208, 96),
		"blocks": [Rect2(34, 128, 32, 32), Rect2(240, 118, 48, 32)],
		"speaker": "АСТРИД",
		"root": {
			"text": "Ты пришёл за водой или за правдой? Колодец открыт до третьего крика петуха. Потом я закрываю его для тех, кто не назвал имя.",
			"choices": [
				{
					"text": "Я не назову имя. Скажи, что ты хочешь за молчание.",
					"next": {
						"text": "Молчание стоит дорого. За него платят не серебром, а тем, что скажут о тебе, когда ты выйдешь за ворота. Ты готов слушать?",
						"choices": [
							{
								"text": "Готов. Говори, но не жди, что я соглашусь.",
								"next": {
									"text": "Согласие мне не нужно. Мне нужно, чтобы кто-то, кроме меня, помнил его лицо. Ты помнишь?",
									"choices": [
										{
											"text": "Помню. Каждую ночь, когда закрываю глаза.",
											"next": {"text": "Тогда пей. Вода не снимает вины, но этой ночью ты будешь не один.", "choices": []},
										},
										{
											"text": "Не помню. И не хочу вспоминать.",
											"next": {"text": "Тогда уходи. И не возвращайся, пока не вспомнишь. Колодец подождёт.", "choices": []},
										},
									],
								},
							},
							{
								"text": "Нет. Я пришёл за водой, а не за приговором.",
								"next": {"text": "Приговор уже вынесен, Хельги. Я его не выносила. Я только слежу, чтобы он исполнялся.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Мне нужна вода, а не твой суд. Отойди от колодца.",
					"next": {
						"text": "Суд не мой. Суд — это те, кто соберётся на площади. Я только помню, как его вели на закат. Иди. Вода не знает, кто её черпает.",
						"choices": [
							{
								"text": "Я вернусь на площадь. Пусть скажут мне в лицо.",
								"next": {"text": "Они скажут. Только не сегодня. Сегодня они боятся тебя больше, чем ненавидят.", "choices": []},
							},
							{
								"text": "Тогда я не возьму воду. Ни сегодня, ни потом.",
								"next": {"text": "Как хочешь. Но лошади не спрашивают, чья рука держит ведро. Им всё равно.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Вира будет уплачена. Не сегодня, но я не буду бегать.",
					"next": {
						"text": "Все так говорят. Пока трава не прорастёт на могиле. Я подожду ещё одну зиму. Не потому, что верю тебе.",
						"choices": [
							{
								"text": "Назови цену. Я найду её, даже если продам меч.",
								"next": {"text": "Цену? Ты думаешь, у человека есть цена. Спроси у его матери. Она назовёт тебе другую.", "choices": []},
							},
							{
								"text": "Я вернусь весной. С тем, что смогу достать.",
								"next": {"text": "Весной. Хорошо. Я запомню. И колодец запомнит.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Ты хочешь, чтобы я просил прощения. Научи меня.",
					"next": {
						"text": "Прощения? Нет. Я хочу, чтобы ты перестал делать вид, что ничего не было. Начни с этого. Скажи это вслух.",
						"choices": [
							{
								"text": "Это было. Я убил его. И я не знаю, как жить дальше.",
								"next": {"text": "Вот теперь ты говоришь. Не мне — себе. Иди. Приходи, когда сможешь повторить это без дрожи.", "choices": []},
							},
							{
								"text": "Я не скажу этого. Даже тебе.",
								"next": {"text": "Тогда и я не скажу, где его похоронили. Мы оба будем молчать. Каждый по-своему.", "choices": []},
							},
						],
					},
				},
			],
		},
	},
	"modern": {
		"name": "ГОРОД",
		"bg": preload("res://art/world_modern_bg.png"),
		"player": preload("res://art/player_modern.png"),
		"npc": preload("res://art/npc_modern.png"),
		"portrait": preload("res://art/portrait_modern.png"),
		"start": Vector2(176, 128),
		"npc_at": Vector2(208, 96),
		"blocks": [Rect2(34, 118, 32, 32), Rect2(244, 96, 50, 26)],
		"speaker": "АСЯ",
		"root": {
			"text": "Ты опять не выходишь. Я стою здесь двадцать минут. В подъезде горит лампа, у меня нет ключа, а ты смотришь в глазок и думаешь, что я уйду.",
			"choices": [
				{
					"text": "Я открою, если скажешь зачем. Но не про тот файл.",
					"next": {
						"text": "Зачем? Я хочу посмотреть тебе в глаза, когда ты будешь врать. В прошлый раз ты врал в чате. Это было проще.",
						"choices": [
							{
								"text": "Я не буду врать. Но и правды ты не услышишь.",
								"next": {
									"text": "Правда — это когда ты называешь вещи своими именами. Начни с его имени. Не с ника.",
									"choices": [
										{
											"text": "Его звали Сергей. Я знал, что делаю.",
											"next": {"text": "Вот и всё. Теперь открой дверь. Мне не нужно, чтобы ты плакал. Мне нужно, чтобы ты вышел.", "choices": []},
										},
										{
											"text": "Я не назову его. Не тебе.",
											"next": {"text": "Тогда я буду стоять здесь, пока не назовёшь. У меня много времени. У тебя — меньше.", "choices": []},
										},
									],
								},
							},
							{
								"text": "Хорошо. Смотри. Только не входи.",
								"next": {"text": "Я и не собиралась. Мне достаточно, чтобы ты открыл. Остальное — твоё дело, пока оно не станет моим.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Уходи. Я верну долг, но не так, как ты хочешь.",
					"next": {
						"text": "Долг? Ты думаешь, это считается деньгами. Он сидел три месяца. Я считала дни, а ты — строки в логе.",
						"choices": [
							{
								"text": "Я знаю. Я каждый день вижу этот лог. Он в голове.",
								"next": {"text": "Тогда выключи его. Хотя бы на один вечер. Приди туда, где нас видно. Без капюшона.", "choices": []},
							},
							{
								"text": "Скажи, что я должен сделать. Я сделаю.",
								"next": {"text": "Приди к нему. Не ко мне. Скажи ему то, что сказал сейчас. Я передам адрес.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Я знаю, что дело не в деньгах. Скажи, что тебе нужно.",
					"next": {
						"text": "Мне нужно, чтобы кто-то, кроме меня, знал, что это был не он. Остальное я сделаю сама. Мне не нужен герой.",
						"choices": [
							{
								"text": "Я скажу это. Публично, если надо. Под своим именем.",
								"next": {"text": "Под своим? У тебя их несколько. Выбери то, которое не жалко.", "choices": []},
							},
							{
								"text": "Я не могу. Это будет конец.",
								"next": {"text": "Для кого? Для тебя или для него? Вот с этого вопроса и начнём.", "choices": []},
							},
						],
					},
				},
				{
					"text": "Дай пять минут. Я соберусь и выйду. Я обещаю.",
					"next": {
						"text": "Пять минут. Я считаю. Начинай собираться, а не искать, что сказать. Слова подождут.",
						"choices": [
							{
								"text": "Я выйду. Даже если не смогу смотреть в глаза.",
								"next": {"text": "Смотреть не обязательно. Главное — дойти до двери. Остальное я возьму на себя.", "choices": []},
							},
							{
								"text": "Я не выйду. Прости. Я не могу.",
								"next": {"text": "Хорошо. Я не буду ломать дверь. Но я оставлю адрес под ней. На случай, если сможешь.", "choices": []},
							},
						],
					},
				},
			],
		},
	},
}

var world_id := "fantasy"
var data: Dictionary = WORLDS[world_id]
var node: Dictionary = {}
var font: FontFile

var world_root: Control
var bg: TextureRect
var player: TextureRect
var npc: TextureRect
var prompt: Label
var location: Label
var hud_hint: Label
var flash: ColorRect

var overlay: Control
var portrait: TextureRect
var speaker: Label
var body: Label
var close_hint: Label
var buttons: Array[Button] = []

var moving := false
var paused := false
var step_cooldown := 0.0


func _ready() -> void:
	_make_font()
	_build()
	var args := OS.get_cmdline_user_args()
	var shot := ""
	var talk := false
	var near := false
	for a in args:
		if a.begins_with("--branch="):
			world_id = a.substr("--branch=".length())
		elif a.begins_with("--shot="):
			shot = a.substr("--shot=".length())
		elif a == "--talk":
			talk = true
		elif a == "--near":
			near = true
		elif a == "--deep":
			talk = true
	_show_world(world_id, false)
	if near:
		player.position = data["npc_at"] + Vector2(-16, 16)
		player.z_index = int(player.position.y)
		_update_prompt()
	if talk:
		_open_dialog()
	if "--deep" in args:
		_choose(0)
		_choose(0)
	if shot != "":
		await get_tree().process_frame
		await get_tree().process_frame
		get_viewport().get_texture().get_image().save_png(shot)
		get_tree().quit()


func _make_font() -> void:
	font = FontFile.new()
	font.load_dynamic_font("res://fonts/PixelifySans.ttf")
	font.antialiasing = TextServer.FONT_ANTIALIASING_NONE
	font.subpixel_positioning = TextServer.SUBPIXEL_POSITIONING_DISABLED
	font.hinting = TextServer.HINTING_NONE


func _build() -> void:
	world_root = Control.new()
	world_root.size = Vector2(320, 200)
	world_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(world_root)

	bg = TextureRect.new()
	bg.position = Vector2.ZERO
	bg.size = Vector2(320, 200)
	bg.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(bg)

	npc = TextureRect.new()
	npc.size = Vector2(16, 24)
	npc.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(npc)

	player = TextureRect.new()
	player.size = Vector2(16, 24)
	player.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	world_root.add_child(player)

	var hud := ColorRect.new()
	hud.position = Vector2.ZERO
	hud.size = Vector2(320, 18)
	hud.color = Color(0.04, 0.04, 0.05, 0.86)
	hud.mouse_filter = Control.MOUSE_FILTER_IGNORE
	hud.z_index = 400
	add_child(hud)
	var rule := ColorRect.new()
	rule.position = Vector2(0, 18)
	rule.size = Vector2(320, 1)
	rule.color = Color(0.20, 0.17, 0.13)
	rule.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rule.z_index = 401
	add_child(rule)

	location = _label("", 10, GOLD)
	location.z_index = 402
	location.position = Vector2(8, 4)
	location.size = Vector2(160, 14)

	hud_hint = _label("WASD · E · TAB", 9, DIM)
	hud_hint.z_index = 402
	hud_hint.position = Vector2(168, 4)
	hud_hint.size = Vector2(144, 14)
	hud_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT

	prompt = _label("E — говорить", 10, GOLD)
	prompt.size = Vector2(110, 12)
	prompt.visible = false
	remove_child(prompt)
	world_root.add_child(prompt)

	flash = ColorRect.new()
	flash.position = Vector2.ZERO
	flash.size = Vector2(320, 200)
	flash.color = Color(0, 0, 0, 0)
	flash.z_index = 350
	flash.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(flash)

	overlay = Control.new()
	overlay.size = Vector2(320, 200)
	overlay.visible = false
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay.z_index = 500
	add_child(overlay)

	var choices_panel := TextureRect.new()
	choices_panel.position = Vector2(0, 62)
	choices_panel.size = Vector2(320, 58)
	choices_panel.texture = preload("res://art/ui_choices.png")
	choices_panel.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	overlay.add_child(choices_panel)

	for i in 4:
		var b := Button.new()
		b.position = Vector2(8, 63 + i * 14)
		b.size = Vector2(304, 14)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.focus_mode = Control.FOCUS_NONE
		b.add_theme_font_override("font", font)
		b.add_theme_font_size_override("font_size", 10)
		b.add_theme_color_override("font_color", BONE)
		b.add_theme_color_override("font_hover_color", GOLD)
		b.add_theme_color_override("font_pressed_color", GOLD)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0, 0, 0, 0)
		sb.content_margin_left = 6
		sb.content_margin_right = 4
		sb.content_margin_top = 0
		sb.content_margin_bottom = 0
		b.add_theme_stylebox_override("normal", sb)
		var hover := sb.duplicate()
		hover.bg_color = Color(0.16, 0.12, 0.06, 0.85)
		hover.border_width_left = 2
		hover.border_color = Color(0.55, 0.40, 0.18)
		b.add_theme_stylebox_override("hover", hover)
		b.add_theme_stylebox_override("pressed", hover)
		b.pressed.connect(_choose.bind(i))
		overlay.add_child(b)
		buttons.append(b)

	var text_panel := TextureRect.new()
	text_panel.position = Vector2(0, 121)
	text_panel.size = Vector2(320, 79)
	text_panel.texture = preload("res://art/ui_text.png")
	text_panel.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	overlay.add_child(text_panel)

	portrait = TextureRect.new()
	portrait.position = Vector2(11, 134)
	portrait.size = Vector2(40, 40)
	portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	overlay.add_child(portrait)

	speaker = _overlay_label("", 12, GOLD)
	speaker.position = Vector2(60, 122)
	speaker.size = Vector2(120, 13)

	body = _overlay_label("", 10, BONE)
	body.position = Vector2(60, 137)
	body.size = Vector2(252, 60)
	body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	body.add_theme_constant_override("line_spacing", 0)

	close_hint = _overlay_label("", 9, DIM)
	close_hint.position = Vector2(232, 123)
	close_hint.size = Vector2(80, 12)
	close_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT


func _label(text: String, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	l.add_theme_constant_override("outline_size", 2)
	l.add_theme_color_override("font_outline_color", INK)
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(l)
	return l


func _overlay_label(text: String, font_size: int, color: Color) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font)
	l.add_theme_font_size_override("font_size", font_size)
	l.add_theme_color_override("font_color", color)
	overlay.add_child(l)
	return l


func _show_world(id: String, keep_position := true) -> void:
	world_id = id
	data = WORLDS[id]
	bg.texture = data["bg"]
	player.texture = data["player"]
	npc.texture = data["npc"]
	npc.position = data["npc_at"]
	portrait.texture = data["portrait"]
	if keep_position:
		player.position = _clamp_walkable(player.position)
		player.flip_h = player.position.x > npc.position.x
	else:
		player.position = data["start"]
		player.flip_h = false
	player.z_index = int(player.position.y)
	npc.z_index = int(npc.position.y)
	location.text = data["name"]
	overlay.visible = false
	paused = false
	moving = false
	_update_prompt()


func _clamp_walkable(p: Vector2) -> Vector2:
	return Vector2(clampf(p.x, 16, 288), clampf(p.y, 60, 172))


func _walkable(target: Vector2) -> bool:
	if target.x < 16 or target.x > 288 or target.y < 60 or target.y > 172:
		return false
	var rect := Rect2(target, Vector2(16, 22))
	if rect.intersects(Rect2(data["npc_at"], Vector2(16, 24))):
		return false
	for b in data["blocks"]:
		if rect.intersects(b):
			return false
	return true


func _process(delta: float) -> void:
	if paused or moving:
		return
	step_cooldown -= delta
	if step_cooldown > 0:
		return
	var dir := Vector2.ZERO
	if Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP):
		dir = Vector2(0, -1)
	elif Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN):
		dir = Vector2(0, 1)
	elif Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT):
		dir = Vector2(-1, 0)
	elif Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT):
		dir = Vector2(1, 0)
	if dir != Vector2.ZERO:
		_step(dir)
		step_cooldown = 0.16


func _step(dir: Vector2) -> void:
	var target: Vector2 = player.position + dir * TILE
	if not _walkable(target):
		player.flip_h = dir.x < 0
		return
	moving = true
	player.flip_h = dir.x < 0
	player.z_index = int(target.y)
	var t := create_tween()
	t.tween_property(player, "position", target, 0.10)
	t.finished.connect(func() -> void:
		moving = false
		_update_prompt()
	)


func _update_prompt() -> void:
	if overlay.visible:
		prompt.visible = false
		return
	var d := player.position.distance_to(npc.position)
	prompt.visible = d < 30
	if prompt.visible:
		prompt.position = Vector2(
			clampf(npc.position.x - 26, 4, 206),
			clampf(npc.position.y - 18, 22, 180))


func _open_dialog() -> void:
	if overlay.visible:
		return
	overlay.visible = true
	paused = true
	prompt.visible = false
	speaker.text = data["speaker"]
	_render_node(data["root"])
	var t := create_tween()
	t.tween_property(world_root, "position:y", -56.0, 0.18)


func _render_node(n: Dictionary) -> void:
	node = n
	body.text = n["text"]
	var choices: Array = n.get("choices", [])
	for i in buttons.size():
		var b := buttons[i]
		if i < choices.size():
			b.text = choices[i]["text"]
			b.visible = true
			b.disabled = false
			b.modulate = Color.WHITE
		else:
			b.visible = false
	close_hint.text = "1–4 — ответить" if choices.size() > 0 else "E — отойти"


func _choose(i: int) -> void:
	var choices: Array = node.get("choices", [])
	if i >= choices.size():
		return
	var nxt: Dictionary = choices[i].get("next", {})
	if nxt.is_empty():
		_close()
		return
	_render_node(nxt)


func _close() -> void:
	overlay.visible = false
	paused = false
	var t := create_tween()
	t.tween_property(world_root, "position:y", 0.0, 0.18)
	_update_prompt()


func _swap_world() -> void:
	var target := "modern" if world_id == "fantasy" else "fantasy"
	flash.color = Color(0, 0, 0, 0.85)
	var t := create_tween()
	t.tween_property(flash, "color", Color(0, 0, 0, 0.0), 0.22)
	_show_world(target, true)


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	var key: int = event.keycode
	if overlay.visible:
		match key:
			KEY_1:
				_choose(0)
			KEY_2:
				_choose(1)
			KEY_3:
				_choose(2)
			KEY_4:
				_choose(3)
			KEY_E, KEY_ESCAPE:
				if node.get("choices", []).is_empty():
					_close()
		return
	match key:
		KEY_TAB:
			_swap_world()
		KEY_R:
			_show_world(world_id, false)
		KEY_E:
			if not prompt.visible:
				return
			_open_dialog()
