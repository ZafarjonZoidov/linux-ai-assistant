# ARCHITECTURE — Linux AI Assistant

## Maqsad

Modulli, yengil va kengaytiriladigan ish stoli AI yordamchisi. Har bir qatlam alohida
test qilinadi; AI provayderi almashtiriladigan; xavfli amallar foydalanuvchi nazoratida.

## Qatlamlar

```
app.py                     kirish nuqtasi (QApplication, tema, MainWindow)
│
├── desktop/               FAQAT UI (Qt)
│   ├── main_window.py     sidebar + QStackedWidget + holat sinxronizatsiyasi
│   ├── sidebar.py         navigatsiya signallari
│   ├── chat_widget.py     xabar bubble'lari, kiritish paneli
│   ├── settings_page.py   sozlamalar formasi
│   ├── pages.py           rejalashtirilgan bo'limlar
│   └── theme.py           palitra + QSS
│
├── core/                  mantiq (Qt yo'q)
│   ├── config.py          Settings + SettingsStore
│   ├── provider_interface.py  (PHASE 2) abstrakt provayder
│   ├── ai_engine.py           (PHASE 2) so'rov/javob orkestratsiyasi
│   ├── model_manager.py       (PHASE 2) model ro'yxati va imkoniyatlari
│   ├── agent.py               (PHASE 7) ko'p qadamli vazifalar
│   ├── memory.py              (PHASE 3) kontekst boshqaruvi
│   └── permissions.py         (PHASE 5) tasdiqlash siyosati
│
├── vision/                screenshot.py (Qt + scrot), ocr.py (tesseract subprocess)
├── control/               (PHASE 5) mouse.py, keyboard.py, window_manager.py, terminal.py
├── voice/                 (PHASE 6) speech_to_text.py, text_to_speech.py, voice_manager.py
└── storage/               (PHASE 3) database.py, conversation_store.py
```

## Ma'lumot oqimi (PHASE 2 da amalga oshirilgan)

```
Foydalanuvchi matni
   → ChatWidget.message_submitted
   → MainWindow._on_message_submitted (UI thread, darhol user bubble)
   → AiWorker (QThread) → AiEngine.complete
   → OpenCodeProvider.complete
   → subprocess: opencode run --format json --model ... "prompt"
   → JSON-lines: type=text → javob
   → succeeded/failed signal orqali UI threadga qaytadi
   → ChatWidget.add_assistant_message (markdown)
```

GUI thread **hech qachon** tarmoq/subprocess kutmaydi. Bir vaqtda bitta worker.

## Provayder interfeysi (amaldagi)

```python
class ProviderInterface(ABC):
    name: str
    streaming_supported: bool = False
    def is_available(self) -> bool: ...
    def list_models(self) -> list[str]: ...
    def capabilities(self, model: str) -> ModelCapabilities: ...
    def complete(self, messages: list[Message], model: str, timeout: float = 120.0) -> str: ...
```

Xatolar `ProviderError` (foydalanuvchi matni + detail) bilan uzatiladi.
Model imkoniyatlari (vision/tools/streaming) **tekshirilmasa** `False`.
Hozircha `streaming` qo'llanmaydi — OpenCode CLI oqim chiqarmaydi.

## Suhbat holati (PHASE 2)

`MainWindow._history` — `Message` ro'yxati (xotirada). Har so'rovda oxirgi 20 tasi
promptga qo'shiladi (stateless). PHASE 3 da bu ro'yxat SQLite dan tiklanadi.

## Xavfsizlik

- Ruxsat qarori `core/permissions.py` da qabul qilinadi, model taklif qiladi, xolos.
- Xavfli buyruqlar ro'yxati (o'chirish, `sudo`, `chmod`, paket o'rnatish) alohida
  tasdiqlash dialogini talab qiladi; buyruq to'liq ko'rsatiladi.
- Maxfiy ma'lumot (parol, kalit, cookie) yig'ilmaydi va logga yozilmaydi.
- `subprocess.run([...])` argumentlar ro'yxati bilan, `shell=True`siz.

## Saqlash

- `data/settings.json` — foydalanuvchi sozlamalari (atomik yozish, buzilgan faylga
  chidamli). Kalit/token saqlanmaydi.
- `data/assistant.db` — SQLite:
  - `conversations(id, title, created_at, updated_at)`
  - `messages(id, conversation_id → conversations, role, content, created_at)`
  - `PRAGMA foreign_keys=ON`, `ON DELETE CASCADE`, indekslar.
  - Sxema versiyasi `PRAGMA user_version` (SCHEMA_VERSION=1); yangiroq bazani
    ochish rad etiladi.
- Yozish qatlami `core/memory.py` orqali: sanitizatsiya, `save_history` hurmati.
- Hozircha `tasks` jadvali yo'q — PHASE 7 da qo'shiladi.

## Screen Vision oqimi

```
ScreenVisionPage
  → capture_requested → MainWindow.capture_screen
      → vision.screenshot (Qt grabWindow / scrot) → data/screenshots/*.png
      → preview (masshtablangan QPixmap), hech qayerga yuborilmaydi
  → ocr_requested → OcrWorker (QThread) → vision.ocr.extract_text
      → tesseract subprocess; yo'q bo'lsa aniq apt yo'riqnomasi
  → analyze_requested(path, question)
      → ruxsat: settings.send_screenshot_to_ai
      → tasdiq dialogi (fayl + model)
      → AiWorker(attachments=[path]) → opencode run ... --file <path>
      → javob vision sahifasida (markdown)
```

Vision modeli: joriy model vision bo'lmasa, tekshirilgan nemotron VL modeli
ishlatiladi va bu tasdiq dialogida ko'rsatiladi. Bir vaqtda bitta vision so'rovi.

## Xotira oqimi

```
Chat xabari → MainWindow
  → MemoryService.begin() (birinchi xabarda suhbat yaratiladi)
  → MemoryService.remember(user) → sanitize → SQLite
  → AI javobi → MemoryService.remember(assistant)
  → refresh_memory() → MemoryPage + sidebar recents

Suhbatni ochish: MemoryPage/Sidebar → MainWindow.open_conversation
  → MemoryService.load() → Message ro'yxati → chat bubble'lari
```

`MemoryService` faqat UI threadda ishlaydi; AI worker bazaga tegmaydi.

## Testlash strategiyasi

- `tests/conftest.py` — `QT_QPA_PLATFORM=offscreen`, sessiya bo'ylab bitta QApplication.
- UI testlari widget darajasida; AI testlari mock provider bilan (PHASE 2).
- Har o'zgarishdan keyin `compileall` + `pytest`.
