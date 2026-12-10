# DEVELOPMENT LOG

## 2026-12-10 — Sessiya 1: PHASE 1 (Foundation)

### Boshlang'ich holat
Loyihada faqat `app.py` (taxminan 150 qatorlik demo PySide6 oynasi) mavjud edi.
Git yo'q, hujjat yo'q, test yo'q. `.venv` (Python 3.14.10) va PySide6 6.12.1 tayyor.

### Muhit tekshiruvi
- Python 3.14.10, PySide6 6.12.1 (+Addons/WebEngine) — ishlaydi.
- `opencode` CLI: `/home/server/.opencode/bin/opencode` mavjud.
- `xdotool`, `scrot` mavjud; `tesseract` **yo'q** (PHASE 4 da kerak).
- `DISPLAY=:0.0` faol (X11).

### Qilingan ishlar
1. `core/config.py` — `Settings` + `SettingsStore` (atomik JSON, buzilgan faylga chidamli).
2. `desktop/theme.py` — yagona qorong'i mavzu, palitra konstantalari, combo o'q ikonkasi.
3. `desktop/sidebar.py` — 7 bo'limli navigatsiya, yangi suhbat, ulanish holati.
4. `desktop/chat_widget.py` — xabar bubble'lari (avtomatik kenglik), kiritish paneli.
5. `desktop/pages.py` — kelajak bo'limlari uchun halol "placeholder" sahifalar.
6. `desktop/settings_page.py` — model/til/xavfsizlik sozlamalari, skroll, saqlash.
7. `desktop/main_window.py` — sidebar + QStackedWidget, model sinxronizatsiyasi.
8. `app.py` — yangi arxitekturaga o'tildi, xatolar yashirilmaydi.
9. `tests/` — `test_config.py` (5) + `test_ui_smoke.py` (9), offscreen.
10. Hujjatlar: `AGENTS.md`, `README.md`, `docs/ARCHITECTURE.md`, `ROADMAP.md`,
    `CURRENT_STATE.md`, `DEVELOPMENT_LOG.md`, `requirements*.txt`, `.gitignore`.

### Topilgan va tuzatilgan xatolar

**1. Testlar cheksiz osilib qoldi (hang).**
- Joy: `desktop/chat_widget.py` → `ChatWidget.clear()`.
- Sabab: `empty_state` layoutning 0-indeksida turardi; sikl uni olib yana 0-indeksga
  qo'yardi, `count()` o'zgarmasdi → cheksiz sikl.
- Tuzatish: oxiridan 1-indeksgacha olib tashlash; `empty_state` joyida qoladi.
  Qo'shimcha: `clear()` matn maydonini ham tozalaydi.

**2. "Yangi suhbat" dan keyin welcome matni ko'rinmasligi.**
- Sabab: `isVisible()` oyna ko'rsatilmaganda `False` qaytaradi.
- Tuzatish: `isHidden()` ishlatiladi (holatni, ko'rinishni emas, tekshiradi).

**3. Sahifalar har safar qayta yaratilardi.**
- Joy: `desktop/main_window.py` → `_page_widget()`.
- Muammo: `QStackedWidget.setCurrentWidget()` stekda yo'q yangi widgetga o'tmasdi.
- Tuzatish: barcha sahifalar `__init__` da bir marta yaratilib, lug'atda saqlanadi.

**4. Sozlamalar sahifasi oyna chetiga yopishib qolgan va pastda kesilgan.**
- Sabab: layout margin yo'q; kontent balandligi minimal oyna balandligidan katta.
- Tuzatish: `QScrollArea` + `(28, 22, 28, 20)` margin. "Sozlamalar fayli" yo'li endi ko'rsatiladi.

**5. Label fonlari panel fonini to'sib, qora to'rtburchaklar ko'rinardi.**
- Sabab: `QWidget { background: BG }` barcha `QLabel`/`QCheckBox` ga tegishli edi.
- Tuzatish: QSS da `QLabel { background: transparent; }`, `QCheckBox` uchun ham shaffof fon.

**6. Bubble'lar juda tor, matn noqulay o'ralardi.**
- Tuzatish: `QFontMetrics` bilan bir qatorli kenglik o'lchanadi, 200–620 px oralig'ida
  qat'iy kenglik beriladi.

**7. Combo box o'q belgisi ko'rinmasdi / qora kvadrat edi.**
- Tuzatish: `drop-down` shaffof, `desktop/assets/arrow_down.svg` ikonka ulandi.

### Test natijalari
- `python -m compileall app.py core desktop vision control voice storage tests` — OK.
- `python -m pytest tests -q` — **14 passed**, 0 failed.
- Dastur `DISPLAY=:0.0` da ishga tushdi; `xdotool search --name "Linux AI Assistant"`
  oynani topdi. Chat va Settings sahifalari screenshot orqali vizual tekshirildi.

### Qarorlar
- PHASE 1 da AI ulanmaydi — sun'iy "ishlayapti" degan taassurot berilmaydi.
- Model ro'yxati faqat taklif; Settings sahifasida tekshirilmaganligi yozilgan.
- `core/` Qt import qilmaydi (kelajakda testlash uchun).
- Sozlamalar JSON'da (PHASE 3 da SQLite'ga ko'chiriladi).

### Keyingi qadam
PHASE 2: OpenCode CLI imkoniyatlarini aniqlash va provider interfeysini qurish.

## 2026-12-10 — Sessiya 2: PHASE 2 (AI integratsiyasi)

### CLI tekshiruvi (taxmin emas, haqiqiy sinov)
- `opencode v2.5.0`; `opencode run [--format json] [--model] [--file]` mavjud.
- `opencode models` model ro'yxatini beradi (`opencode/*-free` modellar bor).
- `run` natijasi JSON-lines: `step_start`, `text` (javob), `step_finish`.
- Noma'lum model **exit 0** bilan `Error`/`provider.no-route` qaytaradi — muhim tuzoq.
- `--file` bilan rasm yuborish ishladi: `nemotron-3.5-super-vl-free` qizil rasmni
  "Red" deb aniqladi → vision imkoniyati tasdiqlandi.
- Streaming bayrog'i yo'q → `streaming=False` deb yozildi.

### Qo'shilgan modullar
- `core/provider_interface.py`, `core/opencode_provider.py`, `core/model_manager.py`,
  `core/ai_engine.py`, `desktop/ai_worker.py`.
- Chat: worker orqali javob, "AI javob bermoqda..." holati, xatolarning chatda
  ko'rsatilishi, markdown render, ulanish holati (header + sidebar).
- Sozlamalarda model imkoniyatlari tavsifi (`describe`).
- Testlar: +22 ta (provider 10, engine/model manager 8, GUI AI 5 — jami 36).

### Topilgan va tuzatilgan xatolar
1. **Eski UI testlari haqiqiy CLI ni chaqirib, QThread crashiga sabab bo'ldi.**
   Sabab: `MainWindow` default `AiEngine` yaratadi. Tuzatish: `tests/fakes.py` va
   `conftest.py` da `FakeEngine` beriladi, yopishdan oldin worker tugashi kutiladi.
2. **Mavjud emas model `ProviderError` bermadi** (dastlabki qo'lda sinov exit 0 ni
   ko'rsatdi). Tuzatish: `type=error` hodisasi, `Error:` satrlari va exit code birgalikda
   tekshiriladi.
3. **Sidebar model nomi kesilib qolardi.** Tuzatish: qisqa holat matni + tooltip.
4. **Javob markdown belgilar bilan ko'rinardi** (`**matn**`). Tuzatish: assistant
   bubble `Qt.MarkdownText` formatida.

### Tekshiruv natijalari
- `compileall` — OK.
- `pytest -q` — **36 passed**.
- Real model: "Linux nima?" → to'g'ri o'zbekcha javob.
- Real GUI (offscreen, QThread): javob chatda, `connected=True`, tarix `user/assistant`.
- Noma'lum model: chatda tushunarli xato, crash yo'q.

### Qarorlar
- OpenCode sessiyalari ishlatilmaydi; tarix har so'rovda promptga qo'shiladi (stateless).
- Bir vaqtda bitta so'rov; worker band bo'lsa yangi xabar qabul qilinmaydi.
- AI ish papkasi `data/workspace` — loyiha fayllari himoyalangan.

### Keyingi qadam
PHASE 3: SQLite asosidagi xotira va suhbat tarixi.
