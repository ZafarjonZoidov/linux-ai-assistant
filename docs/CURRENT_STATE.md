# CURRENT STATE — Linux AI Assistant

> Oxirgi yangilanish: 2026-12-10 (PHASE 1 yakuni)
> Bu fayl har sessiya oxirida yangilanadi. Keyingi sessiya shu yerdan davom etadi.

## 1. Loyiha haqida qisqacha

Linux (Kali Rolling, XFCE, X11) uchun HeyClicky uslubidagi AI ish stoli yordamchisi.
Python 3.14 + PySide6. Maqsad: suhbat, ekranni tushunish, ruxsat bilan kompyuter
boshqaruvi, avtomatlashtirish, xotira. Bepul AI provayderlar ustuvor.

## 2. Joriy bosqich

**PHASE 1 — Foundation: TAYYOR (asosan).**
Poydevor arxitektura, dokumentatsiya tizimi va ishlaydigan interfeys mavjud.
PHASE 2 (AI integratsiyasi) hali boshlanmagan.

## 3. Bajarilgan ishlar

- Muhit tekshirildi: Python 3.14.10, PySide6 6.12.1, `opencode` CLI, `xdotool`, `scrot`.
- `AGENTS.md` yagona agent instruction fayli sifatida yaratildi.
- Hujjatlar tizimi: `docs/ARCHITECTURE.md`, `DEVELOPMENT_LOG.md`, `ROADMAP.md`,
  `CURRENT_STATE.md`.
- `core/config.py`: `Settings` dataclass + `SettingsStore` (atomik JSON saqlash,
  buzilgan faylga chidamli, noma'lum/noto'g'ri qiymatlarni tashlaydi).
- `desktop/theme.py`: yagona qorong'i mavzu (palitra + QSS + combo o'q ikonkasi).
- `desktop/sidebar.py`: 7 bo'limli navigatsiya, "Yangi suhbat", ulanish holati.
- `desktop/chat_widget.py`: xabar bubble'lari, avtomatik kenglik, matn kiritish,
  yuborish, ovoz/ekran tugmalari (PHASE izohi bilan).
- `desktop/pages.py`: Screen Vision/Control/Agents/Memory/Automation uchun
  rejalashtirilgan imkoniyatlarni ko'rsatuvchi sahifalar.
- `desktop/settings_page.py`: model, til, xavfsizlik bayroqlari, saqlash/bekor qilish,
  skroll, sozlamalar fayli yo'li.
- `desktop/main_window.py`: sidebar + QStackedWidget, model tanlash, holat sinxronizatsiyasi.
- `app.py`: xatolarni yashirmaydigan kirish nuqtasi.
- Testlar: `tests/test_config.py`, `tests/test_ui_smoke.py` (offscreen).

## 4. Hozir ustida ishlanayotgan narsa

Hech narsa — PHASE 1 yakunlandi. Keyingi ish PHASE 2.

## 5. Hali amalga oshirilmagan

- AI provayderi va real javoblar (PHASE 2).
- SQLite xotira, suhbat tarixini tiklash (PHASE 3).
- Skrinshot, OCR, vision model (PHASE 4). `tesseract` hali o'rnatilmagan.
- Sichqoncha/klaviatura boshqaruvi va tasdiqlash oqimi (PHASE 5).
- Ovoz (PHASE 6). Agentlar va avtomatlashtirish (PHASE 7).

## 6. Joriy loyiha tuzilishi

```
app.py
requirements.txt / requirements-dev.txt
AGENTS.md / README.md / .gitignore
core/config.py
desktop/{theme,sidebar,chat_widget,pages,settings_page,main_window}.py
desktop/assets/arrow_down.svg
vision/ control/ voice/ storage/     (bo'sh paketlar — PHASE 3+)
tests/{conftest,test_config,test_ui_smoke}.py
data/                                 (git'ga kirmaydi)
docs/{ARCHITECTURE,DEVELOPMENT_LOG,ROADMAP,CURRENT_STATE}.md
```

## 7. Muhim texnik qarorlar

1. **QSettings emas, JSON** — PHASE 1 da oddiy, o'qish oson fayl; PHASE 3 da SQLite.
2. **`core/` Qt import qilmaydi** — mantiqni ekransiz test qilish uchun.
3. **Sahifalar bir marta yaratiladi** va `QStackedWidget` ga qo'shiladi (qayta yaratish xatosi tuzatilgan).
4. **Uzoq ishlar GUI threadda emas** — PHASE 2 dan `QThread` worker ishlatiladi.
5. **Halol holat ko'rsatkichi** — model ishlamaguncha "AI ULANMAGAN" yoziladi.
6. **Sahifa skrolli** — Settings kichik oynada ham to'liq ko'rinadi.
7. **Model ro'yxati hali tasdiqlanmagan** — Settings sahifasida shu haqda ogohlantirish bor.

## 8. Ma'lum xatolar

Hozircha ma'lum xato yo'q. (Sessiya davomida topilgan va tuzatilgan xatolar
`DEVELOPMENT_LOG.md` da.)

## 9. Oxirgi muvaffaqiyatli testlar

- `python -m compileall app.py core desktop vision control voice storage tests` — OK.
- `python -m pytest tests -q` — **14 passed**.
- Dastur `DISPLAY=:0.0` da ochildi, oyna topildi (`xdotool search`), UI skrinshot orqali
  vizual tekshirildi (chat, settings).

## 10. Aniq keyingi vazifa

**PHASE 2 — OpenCode CLI integratsiyasini tekshirish:**

1. `opencode --help`, `opencode run --help` va mavjud buyruqlarni o'rganish (taxmin qilmasdan).
2. Bitta bepul model bilan `subprocess` orqali oddiy prompt yuborib, haqiqiy chiqish
   formatini aniqlash (non-interactive rejim bormi, streaming bormi).
3. `core/provider_interface.py` + `core/ai_engine.py` + `core/model_manager.py` yaratish.
4. `QThread` worker orqali chatga real javob qo'shish va modelni Settings'dan tanlash.
5. Xatolarni (model yo'q, tarmoq yo'q, timeout) chatda tushunarli ko'rsatish.
6. Testlar yozish (provider mock bilan) va hujjatlarni yangilash.

## 11. Oxirgi o'zgargan fayllar

`app.py`, `core/config.py`, `desktop/*` (theme, sidebar, chat_widget, pages,
settings_page, main_window), `desktop/assets/arrow_down.svg`, `tests/*`,
`AGENTS.md`, `README.md`, `requirements*.txt`, `.gitignore`, `docs/*`.

## 12. Ma'lum cheklovlar

- AI javob bermaydi; chat faqat tushuntirish matni qaytaradi.
- Suhbat tarixi saqlanmaydi (PHASE 3).
- Ovoz va ekran tugmalari hozircha faqat izoh beradi.
- `tesseract-ocr` tizimda yo'q (PHASE 4 da kerak bo'ladi).
- UI faqat qorong'i mavzuda.
- Interfeys matni to'liq tarjima qilinmagan: sahifa nomlari inglizcha ataladi
  (Screen Vision, Settings), tavsiflar o'zbekcha.
- Git hali sozlanmagan bo'lishi mumkin — `git status` bilan tekshiriladi.
