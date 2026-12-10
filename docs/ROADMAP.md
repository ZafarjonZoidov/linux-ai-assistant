# ROADMAP — Linux AI Assistant

Belgilar: `[x]` bajarildi · `[~]` qisman · `[ ]` rejalashtirilgan

## PHASE 1 — Foundation — TAYYOR
- [x] Muhitni tekshirish (Python 3.14, PySide6 6.12, CLI vositalar)
- [x] `AGENTS.md` va hujjatlar tizimi
- [x] Modulli papka tuzilishi
- [x] Ishlaydigan PySide6 interfeys (sidebar, chat, 7 bo'lim)
- [x] Sozlamalar tizimi (`data/settings.json`)
- [x] Avtomatik testlar (14 ta, offscreen)
- [x] Haqiqiy ekranda ishga tushirish va vizual tekshirish

## PHASE 2 — AI integratsiyasi — TAYYOR
- [x] OpenCode CLI haqiqiy imkoniyatlarini tekshirish (`run`, `--format json`, `--file`)
- [x] Bepul model bilan real so'rov sinovi (deepseek matn, nemotron vision)
- [x] `core/provider_interface.py` (text/capabilities; streaming CLI da yo'q)
- [x] `core/ai_engine.py` + `core/model_manager.py`
- [x] `QThread` worker: GUI bloklanmaydi
- [x] Model tanlash Settings va headerdan ishlaydi
- [x] Xatolarni tushunarli ko'rsatish (timeout, model yo'q, CLI yo'q)
- [x] Mock testlar (36 ta test)
- [ ] Haqiqiy streaming (CLI qo'llamaguncha mumkin emas)
- [ ] Tools imkoniyatini tekshirish (PHASE 5/7 da kerak)

## PHASE 3 — Memory — TAYYOR
- [x] SQLite sxemasi va migratsiya (`user_version`)
- [x] Suhbatlarni saqlash/tiklash, tarix ro'yxati (Memory sahifasi + sidebar)
- [x] O'chirish boshqaruvi (tasdiqlash bilan), maxfiy ma'lumot filtri
- [x] `save_history` sozlamasiga rioya qilish
- [ ] Suhbatni qidirish, nomini o'zgartirish, eksport (kelajakda)

## PHASE 4 — Screen Vision — TAYYOR (annotatsiyadan tashqari)
- [x] Skrinshot va oldindan ko'rish (Qt + scrot zaxira)
- [x] OCR kodi (`tesseract` tizimda o'rnatilmagan; aniqlash va yo'riqnoma bor)
- [x] Vision model bilan tahlil (tasdiq bilan, `--file`)
- [ ] Vizual yo'naltirish (strelka/ramka annotatsiyasi)
- [ ] Ekranning tanlangan sohasi yoki oynasi

## PHASE 5 — Computer Control
- [ ] `xdotool` orqali sichqoncha/klaviatura
- [ ] Oyna boshqaruvi, dastur ishga tushirish
- [ ] Tasdiqlash oqimi va buyruq ko'rsatish

## PHASE 6 — Voice
- [ ] Mikrofon va STT (uz/ru/en)
- [ ] TTS
- [ ] Ovozli buyruqlar

## PHASE 7 — AI Agents
- [ ] Vazifa rejalashtirish, vositalar, progress
- [ ] Xatodan tiklash, foydalanuvchi tasdig'i

## PHASE 8 — Final product
- [ ] UI sayqal, unumdorlik, xavfsizlik auditi
- [ ] Integratsion testlar, paketlash, o'rnatish yo'riqnomasi
