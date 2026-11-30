# Alpamish — 3D Action-RPG (Godot 4.3)

O‘zbek xalq qahramonlik dostoni **«Alpomish»** asosida yaratilgan ochiq dunyoli **3D Action-RPG** o‘yini.

## Asosiy Imkoniyatlar (1–16-Bosqichlar)

* **36 ta PBR Teksturali va Animatsiyali 3D Model (`assets/models/*.glb`)**:
  * Alpomish, Oltin Alp Qilichi, Afsonaviy Quyosh Qalqoni, Afsonaviy Oltin Sovut, 14 Botmon Yoy
  * Afsonaviy **Boychibor** tulpori (minish, galop, Pegas sakrashi, ot ustida jang)
  * Ipak yo‘li tuyalar karvoni, adashgan qo‘ylar, Boysun o‘tovlari, Chorsu bozori, Qalmoq qal'asi va zindon obyektlari
  * 6 ta Boss: **Qaroqchilar Sardori**, **Surxayil**, **Yetti Boshli Qora Ajdaho**, **Qalmoq Bosh Shomoni**, **Tosh Koloss** va yakuniy boss **Ultontoz**
* **Ochiq Dunyo va Kvestlar (`[J]`, `[M]`)**:
  * Boysun Ovuli, Chorsu Bozori (Usta Temirchi & Savdogar Karvonboshi), Sahro biomi, ko‘p qavatli Zindon (aylanuvchi tig‘lar, bosim plitalari, tosh ko‘zgu boshqotirmasi, muallaq temir qafas)
  * **HUD Minimap**, **Fog of War** va 4 ta Qadimiy Tosh Balbal orqali **Fast Travel** (`[M]`)
* **RPG Rivojlanish (`[K]`, `[V]`)**:
  * 3 yo‘nalishli **Mahorat Daraxti** (Qilichbozlik, Merganlik — *Triple Volley*, Alp Ruhi — *Simurg‘ Zarbasi*)
  * Hunarmandchilik (`[V]`), 3D qurol/zirh evolyutsiyasi va **15 ta Doston Yutug‘i** (`Achievements`)
* **Dinamik Muhit va Milliy Audio**:
  * Real-vaqtli Kun/Tun sikli, **Dinamik Ob-havo** (Ochiq dasht, Shamol, Yomg‘ir + Chaqmoq, Qoraqum Qum Bo‘roni)
  * Sof 16-bit PCM protsedural **O‘zbek Milliy Musiqasi** (Do‘mbira, Doira Usul, Nay, Surnay — 4 hududga moslashadi)
* **Doston Finali va Qayta O‘ynash (Endgame)**:
  * **14 Botmon Parli Yoy Sinovi**, **Ultontoz** 3-bosqichli yakuniy dueli va Boysun To‘yi tantanasi
  * **10-To‘lqinli Boysun Kurash Arenasi**, **Boss Rush** va **New Game+** (`+50%` qiyinlik)

---

## Boshqaruv Tugmalari

| Tugma | Vazifa |
| :--- | :--- |
| `W A S D` | Harakatlanish |
| `Shift` / `Space` / `X` | Yugurish / Chap berish (Dodge) / Sakrash (Simurg‘ parvozi) |
| `Chap sichqoncha` / `R` | Yengil kombo zarba / Og‘ir zarba |
| `O‘ng sichqoncha` | Kamon bilan nishon olish va otish |
| `Q` / `C` / `V` | Qalqon bilan to‘sish (Parry) / Alp Gumburi / Bo‘ron Hayqirig‘i |
| `E` / `F` / `H` | Suhbatlashish va obyektlar / Boychiborga minish / Hushtak |
| `M` / `K` / `J` | Dunyo Xaritasi (Fast Travel) / Mahorat Daraxti / Vazifalar Jurnali |
| `F5` / `F9` | Tezkor saqlash / Yuklash |
| `F3` / `F4` | FPS ko‘rsatkichi / Grafika sifatini almashtirish (`Past / O‘rta / Yuqori`) |

---

## Ishga Tushirish va Sinovlar

### O‘yinni ochish (Godot 4.3+)
```bash
godot --path .
```

### 3D `.glb` modellarni qayta generatsiya qilish
```bash
python3 tools/generate_models.py
```

### Headless testlarni ishga tushirish
```bash
godot --headless --path . res://tests/models_3d_test.tscn
godot --headless --path . res://tests/map_fast_travel_test.tscn
godot --headless --path . res://tests/skill_tree_gear_test.tscn
godot --headless --path . res://tests/weather_audio_test.tscn
godot --headless --path . res://tests/ultontoz_finale_test.tscn
godot --headless --path . res://tests/endgame_modes_test.tscn
```
