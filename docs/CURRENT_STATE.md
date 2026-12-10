# CURRENT STATE — Linux AI Assistant

> Oxirgi yangilanish: 2026-12-10 (PHASE 3 yakuni)
> Bu fayl har sessiya oxirida yangilanadi. Keyingi sessiya shu yerdan davom etadi.

## 1. Loyiha haqida qisqacha

Linux (Kali Rolling, XFCE, X11) uchun HeyClicky uslubidagi AI ish stoli yordamchisi.
Python 3.14 + PySide6. Maqsad: suhbat, ekranni tushunish, ruxsat bilan kompyuter
boshqaruvi, avtomatlashtirish, xotira. Bepul AI provayderlar ustuvor.

## 2. Joriy bosqich

**PHASE 3 — Memory: TAYYOR.**
Suhbatlar SQLite bazasida saqlanadi, dastur qayta ochilganda tiklanadi. Memory
sahifasida ko'rish, ochish va o'chirish mumkin. Maxfiy ma'lumotlar saqlanmaydi.

## 3. Bajarilgan ishlar

**PHASE 1:** poydevor arxitektura, tema, sidebar, chat, sozlamalar, testlar, hujjatlar.

**PHASE 2:** OpenCode CLI provayderi, model imkoniyatlari, `QThread` worker, haqiqiy
AI javoblari, xatolarni chatda ko'rsatish, markdown.

**PHASE 3 (2026-12-10):**
- `storage/database.py` — SQLite ulanishi, `PRAGMA user_version` bilan sxema
  versiyasi (SCHEMA_VERSION=1), foreign keys, indekslar, yangiroq bazani rad etish.
- `storage/conversation_store.py` — suhbat/xabar CRUD, count, cascade delete,
  `Conversation`/`StoredMessage` dataclasslari.
- `core/memory.py` — `MemoryService`: suhbat ochish, sanitizatsiya qilib yozish,
  yuklash, ro'yxat, o'chirish; `save_history` o'chirilganda hech narsa yozilmaydi.
  Parol/token/API kalit/shaxsiy kalit bloklari `[maxfiy ma'lumot olib tashlandi]`
  bilan almashtiriladi.
- `desktop/memory_page.py` — suhbatlar ro'yxati (sarlavha, xabar soni, vaqt),
  ochish/o'chirish/yangilash tugmalari, bo'sh holat.
- Sidebar: "SO'NGGI SUHBATLAR" (oxirgi 4 ta), bosilganda suhbat tiklanadi.
- MainWindow: joriy suhbat ID si, xabarlarni saqlash, suhbatni ochish, tasdiqlash
  bilan o'chirish, sozlamalar o'zgarganda xotirani yoqish/o'chirish.
- Testlar: +19 (storage, memory, memory UI) — jami **55**.

## 4. Hozir ustida ishlanayotgan narsa

Hech narsa — PHASE 3 yakunlandi. Keyingi ish PHASE 4 (Screen Vision).

## 5. Hali amalga oshirilmagan

- Skrinshot, OCR, vision modelni UI dan ishlatish (PHASE 4). `tesseract` o'rnatilmagan.
- Sichqoncha/klaviatura boshqaruvi va tasdiqlash oqimi (PHASE 5).
- Ovoz (PHASE 6). Agentlar/avtomatlashtirish (PHASE 7).
- Vazifalar tarixi (`tasks` jadvali) — PHASE 7 da qo'shiladi.
- Suhbatni qidirish/filterlash, nomini o'zgartirish UI si.
- Streaming javob (CLI qo'llamaydi).

## 6. Joriy loyiha tuzilishi

```
app.py
requirements.txt / requirements-dev.txt
AGENTS.md / README.md / .gitignore
core/
  config.py provider_interface.py opencode_provider.py
  model_manager.py ai_engine.py memory.py
desktop/
  main_window.py chat_widget.py sidebar.py settings_page.py pages.py
  memory_page.py ai_worker.py theme.py assets/arrow_down.svg
storage/
  database.py conversation_store.py
vision/ control/ voice/            (bo'sh paketlar — keyingi bosqichlar)
tests/ conftest.py fakes.py test_config.py test_ui_smoke.py
       test_provider.py test_ai_engine.py test_ai_ui.py
       test_storage.py test_memory.py test_memory_ui.py
data/                              (git'ga kirmaydi; assistant.db, workspace/)
docs/ ARCHITECTURE.md DEVELOPMENT_LOG.md ROADMAP.md CURRENT_STATE.md
```

## 7. Muhim texnik qarorlar

1. **SQLite bitta ulanish**, `row_factory=sqlite3.Row`, `foreign_keys=ON`,
   `with connection:` tranzaksiyalari. UI threaddagina ishlatiladi (worker AI
   chaqiradi, bazaga tegmaydi).
2. **Sxema versiyasi** `PRAGMA user_version` da; kelajakda migratsiya shu yerda.
   Yangiroq versiyadagi bazani ochish rad etiladi (ma'lumotni buzmaslik uchun).
3. **Xabar matni yozishdan oldin sanitizatsiya** qilinadi; parol/token saqlanmaydi.
4. **Suhbat birinchi xabarda yaratiladi**, sarlavha — birinchi xabardan 48 belgi.
5. **`save_history` o'chirilganda** bazaga umuman yozilmaydi, lekin joriy sessiya
   konteksti xotirada saqlanadi.
6. **Cascade delete**: suhbat o'chirilganda xabarlari ham o'chadi (FK).
7. `.db` fayllar git'ga kirmaydi (`.gitignore`: `data/*`).

## 8. Ma'lum xatolar

Hozircha ma'lum xato yo'q.

## 9. Oxirgi muvaffaqiyatli tekshiruvlar

- `python -m compileall app.py core desktop storage tests` — OK.
- `python -m pytest tests -q` — **55 passed**.
- Real AI + SQLite sinovi: xabar yuborildi → baza yozildi (`2 xabar`) → oyna yopildi
  → yangi oynada ro'yxatda ko'rindi → `open_conversation` tarixni tikladi
  (`['user','assistant']`) → o'chirildi (`0`).
- Memory sahifasi va sidebar recents skrinshot orqali vizual tekshirildi.

## 10. Aniq keyingi vazifa — PHASE 4 (Screen Vision)

1. `vision/screenshot.py` — `scrot` yoki Qt (`QScreen.grabWindow`) bilan skrinshot;
   `data/screenshots/` ga vaqt belgisi bilan saqlash; xatolarni tushunarli berish.
2. `vision/ocr.py` — `tesseract` mavjudligini tekshirish; o'rnatilmagan bo'lsa aniq
   xabar va o'rnatish bo'yicha yo'riqnoma (Kali: `sudo apt install tesseract-ocr`).
3. Screen Vision sahifasi: "Skrinshot olish" tugmasi, oldindan ko'rish, OCR matni.
4. Tasdiqlashdan keyin rasmni vision modelga (`nemotron-3.5-super-vl-free`) yuborish —
   `OpenCodeProvider.complete` ga `--file` qo'llab-quvvatlashini qo'shish.
5. Skrinshotni avtomatik yubormaslik (sozlamada ruxsat bo'lsa ham tasdiq so'ralsin).
6. Testlar (skrinshot/OCR mock bilan) va hujjatlarni yangilash.

## 11. Oxirgi o'zgargan fayllar

`storage/database.py`, `storage/conversation_store.py`, `core/memory.py`,
`desktop/memory_page.py`, `desktop/main_window.py`, `desktop/sidebar.py`,
`desktop/pages.py`, `desktop/theme.py`, `core/config.py`, `tests/*`, `docs/*`, `README.md`.

## 12. Ma'lum cheklovlar

- Bir vaqtda bitta AI so'rovi.
- Suhbatni davom ettirishda AI konteksti oxirgi 20 xabar bilan cheklanadi.
- Suhbatni qidirish, nomini o'zgartirish va eksport qilish hali yo'q.
- Maxfiy ma'lumot filtri regex asosida — 100% kafolat emas (foydalanuvchi baribir
  parol yubormasligi kerak).
- Memory sahifasi ko'p suhbatda (50+) sahifalashsiz ishlaydi.
- Skrinshot/OCR/vision UI hali yo'q.
- `tesseract-ocr` o'rnatilmagan.
