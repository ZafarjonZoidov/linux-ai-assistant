# CURRENT STATE — Linux AI Assistant

> Oxirgi yangilanish: 2026-12-10 (PHASE 4 yakuni)
> Bu fayl har sessiya oxirida yangilanadi. Keyingi sessiya shu yerdan davom etadi.

## 1. Loyiha haqida qisqacha

Linux (Kali Rolling, XFCE, X11) uchun HeyClicky uslubidagi AI ish stoli yordamchisi.
Python 3.14 + PySide6. Maqsad: suhbat, ekranni tushunish, ruxsat bilan kompyuter
boshqaruvi, avtomatlashtirish, xotira. Bepul AI provayderlar ustuvor.

## 2. Joriy bosqich

**PHASE 4 — Screen Vision: TAYYOR.**
Skrinshot olinadi, oldindan ko'rsatiladi, OCR (tesseract mavjud bo'lsa) ishlaydi va
rasm foydalanuvchi tasdig'idan keyin vision modelga yuboriladi. Haqiqiy ekran bilan
sinovdan o'tgan.

## 3. Bajarilgan ishlar

**PHASE 1:** poydevor arxitektura, tema, sidebar, chat, sozlamalar, testlar, hujjatlar.
**PHASE 2:** OpenCode CLI provayderi, model imkoniyatlari, QThread worker, real AI.
**PHASE 3:** SQLite xotira, suhbatlarni saqlash/tiklash, maxfiy filtr.

**PHASE 4 (2026-12-10):**
- `vision/screenshot.py` — Qt `QScreen.grabWindow(0)` bilan 1920×1080 skrinshot;
  `scrot` zaxira usuli; `data/screenshots/` ga vaqt belgili PNG; aniq xatolar.
- `vision/ocr.py` — tesseract aniqlash, tillar ro'yxati (`uzb+rus+eng` ustuvor),
  matn ajratish, timeout va boshqa xatolar; o'rnatilmagan bo'lsa aniq `apt` yo'riqnomasi.
- `desktop/ocr_worker.py` — OCR `QThread` da (GUI muzlamaydi).
- `desktop/vision_page.py` — oldindan ko'rish (masshtab bilan), savol maydoni,
  OCR natijasi, AI natijasi, holatlar.
- Provayder `--file` qo'llab-quvvatlaydi (`attachments` parametri); `AiWorker` rasm bilan.
- Xavfsizlik: skrinshot **avtomatik yuborilmaydi**; `send_screenshot_to_ai` sozlamasi
  yoqilgan bo'lishi va har safar tasdiqlash dialogi kerak; dialogda fayl va model ko'rsatiladi.
- Model tanlash: joriy model vision bo'lmasa, tekshirilgan
  `opencode/nemotron-3.5-super-vl-free` ishlatiladi (dialogda ko'rsatiladi).
- Testlar: +17 (screenshot, OCR, attachments, vision UI) — jami **72**.

## 4. Hozir ustida ishlanayotgan narsa

Hech narsa — PHASE 4 yakunlandi. Keyingi ish PHASE 5 (Computer Control).

## 5. Hali amalga oshirilmagan

- Sichqoncha/klaviatura/oyna boshqaruvi va tasdiqlash tizimi (PHASE 5).
- Ovoz (PHASE 6). Agentlar/avtomatlashtirish (PHASE 7).
- OCR o'rnatilmagan (tizimda `tesseract` yo'q) — kod tayyor, paket kerak.
- Vision natijasini suhbat xotirasiga saqlash (hozir sahifada ko'rsatiladi).
- Rasmga annotatsiya (strelka/ramka) — PHASE 4 stage 4, keyinroq.
- Ko'p rasm biriktirish, ekranning faqat bir qismini tanlash (crop).

## 6. Joriy loyiha tuzilishi

```
app.py
AGENTS.md / README.md / .gitignore / requirements*.txt
core/      config.py provider_interface.py opencode_provider.py model_manager.py
           ai_engine.py memory.py
desktop/   main_window.py chat_widget.py sidebar.py settings_page.py pages.py
           memory_page.py vision_page.py ai_worker.py ocr_worker.py theme.py
           assets/arrow_down.svg
storage/   database.py conversation_store.py
vision/    screenshot.py ocr.py
control/   (bo'sh — PHASE 5)
voice/     (bo'sh — PHASE 6)
tests/     conftest.py fakes.py test_config.py test_ui_smoke.py test_provider.py
           test_ai_engine.py test_ai_ui.py test_storage.py test_memory.py
           test_memory_ui.py test_vision.py test_vision_ui.py
data/      (git'ga kirmaydi: assistant.db, useful settings, screenshots/, workspace/)
docs/      ARCHITECTURE.md DEVELOPMENT_LOG.md ROADMAP.md CURRENT_STATE.md
```

## 7. Muhim texnik qarorlar

1. **Skrinshot — Qt orqali**, zaxira `scrot`; X11 da DISPLAY tekshiriladi.
2. **OCR — tesseract subprocess** (`tesseract img stdout -l ...`); tizim paketi yo'qligi
   ilovani buzmaydi, aniq yo'riqnoma beriladi. Python OCR dependency qo'shilmadi.
3. **Rasm yuborish faqat tasdiq bilan**: sozlama + har safar QMessageBox tasdiq.
4. **Vision model tanlovi**: joriy model vision bo'lsa — u; aks holda tekshirilgan
   nemotron modeli; dialogda aniq ko'rsatiladi.
5. **`--file` provayder shartnomasida** `attachments` ko'rinishida — kelajakda fayl
   biriktirish uchun qayta ishlatiladi.
6. AI natijasi hozircha vision sahifasida; chat tarixiga aralashtirilmaydi.

## 8. Tekshirilgan imkoniyatlar

| Imkoniyat | Holat | Izoh |
|---|---|---|
| Qt skrinshot (X11) | ✅ | 1920×1080, 15 xil rang namunasi |
| `--file` bilan rasm yuborish | ✅ | nemotron modeli oynalarni aniqladi |
| tesseract OCR | ⚠️ kod tayyor | tizimda o'rnatilmagan |
| Skrinshotni avtomatik yubormaslik | ✅ | sozlama + tasdiq |

## 9. Oxirgi muvaffaqiyatli tekshiruvlar

- `python -m compileall app.py core desktop storage vision tests` — OK.
- `python -m pytest tests -q` — **72 passed**.
- Haqiqiy ekran: skrinshot olindi (1920×1080) va vision modelga yuborildi; model
  "Linux AI Assistant, Google Chrome, terminal va XFCE" deb to'g'ri ta'rifladi.
- UI skrinshot orqali tekshirildi (preview, OCR holati, natija paneli).

## 10. Aniq keyingi vazifa — PHASE 5 (Computer Control)

1. `core/permissions.py` — amal turlari (`mouse_click`, `type_text`, `run_command`),
   xavflilik darajasi, tasdiq talabi; ruxsat tizimi modeldan tashqarida.
2. `control/mouse.py`, `control/keyboard.py` — `xdotool` orqali harakat/bosish/terish;
   buyruqlar argument ro'yxati bilan, `shell=True`siz.
3. `control/window_manager.py` — oynalarni ro'yxatlash/fokuslash (`xdotool search`,
   `windowactivate`).
4. `control/terminal.py` — faqat tasdiqlangan buyruqlar; `sudo`/o'chirish uchun qo'shimcha
   ogohlantirish; natija va kodni ko'rsatish.
5. UI: Computer Control sahifasida oddiy amallar, har biri oldidan tasdiq dialogi;
   buyruq matni to'liq ko'rsatiladi va bekor qilish mumkin.
6. Testlar: mock `xdotool` runner, ruxsat qoidalari, GUI oqimi; hujjatlarni yangilash.

## 10a. Git va repo holati

- Remote: `https://github.com/ZafarjonZoidov/linux-ai-assistant.git`, branch `main`.
- Obyekt formati: **SHA-256** (GitHub repo shu formatda; lokal ham shunga o'tkazilgan).
- Barcha bosqichlar (PHASE 1–4) commit qilingan va push qilingan.
- Push: `GIT_ASKPASS` orqali `~/githubtoken.txt` dagi token bilan; token repo ichida yo'q.
- Keyingi ish: PHASE 5 — Computer Control. Foydalanuvchi «davom et» desa shu yerdan boshlanadi.

## 11. Oxirgi o'zgargan fayllar

`vision/screenshot.py`, `vision/ocr.py`, `desktop/vision_page.py`,
`desktop/ocr_worker.py`, `desktop/main_window.py`, `desktop/settings_page.py`,
`desktop/theme.py`, `core/provider_interface.py`, `core/opencode_provider.py`,
`core/ai_engine.py`, `desktop/ai_worker.py`, `tests/*`, `docs/*`, `README.md`.

## 12. Ma'lum cheklovlar

- `tesseract` o'rnatilmagani uchun OCR amalda sinalmagan (faqat mock testlar).
- Skrinshot butun ekran; alohida oyna yoki soha tanlash yo'q.
- Vision natijasi bazaga/suhbat tarixiga yozilmaydi.
- Rasm yuborish sozlamasi standart holatda **o'chirilgan** (maxfiylik uchun).
- Bir vaqtda bitta vision so'rovi; biriktirilgan fayl soni cheklanmagan lekin UI bittasi.
- Streaming yo'q.
- Suhbat konteksti 20 xabar bilan cheklangan.
