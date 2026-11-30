extends Node
## 15-Bosqich: Alpomish Dostoni — 15 ta Afsonaviy Yutuqlar (Achievements) tizimi.

signal achievement_unlocked(id: String, title: String)

const ACHIEVEMENT_DEFS := {
	"first_blood": {"title": "Ilk G'alaba", "desc": "Birinchi dushmanni yengish"},
	"boychibor_rider": {"title": "Tulpor Sohibi", "desc": "Afsonaviy Boychiborga minish"},
	"shepherd_friend": {"title": "Cho'pon Do'sti", "desc": "Qultoyning barcha 3 qo'yini qutqarish"},
	"balbal_sage": {"title": "Ajdodlar Vorisi", "desc": "4 ta Qadimiy Tosh Balbal bilan suhbatlashish"},
	"caravan_savior": {"title": "Ipak Yo'li Posboni", "desc": "Tuyalar karvonini qaroqchilardan himoya qilish"},
	"dragon_slayer": {"title": "Yetti Bosh Qotili", "desc": "Yetti Boshli Qora Ajdahoni mag'lub etish"},
	"colossus_breaker": {"title": "Qoya Yanchar", "desc": "Qoya Yurar Tosh Kolossni yengish"},
	"shaman_bane": {"title": "Shomon Yenguvchisi", "desc": "Qalmoq Bosh Shomonini yengish"},
	"bow_master_14": {"title": "14 Botmon Yoychi", "desc": "14 botmon parli yoy sinovidan o'tish"},
	"boysun_liberator": {"title": "Boysun Xaloskori", "desc": "Bosqinchi Ultontozni mag'lub etish"},
	"golden_gear": {"title": "Afsonaviy Botir Libosi", "desc": "Oltin Alp Qilichi va Oltin Sovutni taqish"},
	"arena_champion": {"title": "Boysun Maydoni Chempioni", "desc": "10 to'lqinli Boysun Kurash Arenasi g'olibi"},
	"boss_rush_king": {"title": "Miflar Hukmdori", "desc": "Boss Rush rejimida barcha bosslarni yengish"},
	"ng_plus_hero": {"title": "Yangi Doston (NG+)", "desc": "New Game+ (Afsonaviy Botir) rejimini boshlash"},
	"explorer_all": {"title": "Dasht Sayyohi", "desc": "Dunyo xaritasidagi barcha 8 hududni kashf etish"},
}

var unlocked: Dictionary = {}


func unlock(id: String) -> bool:
	if not ACHIEVEMENT_DEFS.has(id) or unlocked.get(id, false):
		return false
	unlocked[id] = true
	var title := String(ACHIEVEMENT_DEFS[id].title)
	achievement_unlocked.emit(id, title)
	var qs = get_tree().get_first_node_in_group("quest_system")
	if qs and qs.has_signal("banner_requested"):
		qs.banner_requested.emit("🏆 YUTUQ OCHILDI!", "%s — %s" % [title, String(ACHIEVEMENT_DEFS[id].desc)])
	if Audio.has_method("play_level_up"):
		Audio.play_level_up()
	return true


func is_unlocked(id: String) -> bool:
	return bool(unlocked.get(id, false))


func get_unlocked_count() -> int:
	var c := 0
	for k in unlocked.keys():
		if unlocked[k]:
			c += 1
	return c


func get_total_count() -> int:
	return ACHIEVEMENT_DEFS.size()


func get_save_data() -> Array:
	var arr: Array = []
	for k in unlocked.keys():
		if unlocked[k]:
			arr.append(String(k))
	return arr


func load_save_data(saved: Array) -> void:
	unlocked.clear()
	for id in saved:
		var s := String(id)
		if ACHIEVEMENT_DEFS.has(s):
			unlocked[s] = true
