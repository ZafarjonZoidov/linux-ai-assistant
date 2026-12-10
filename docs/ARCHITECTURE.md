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
├── vision/                (PHASE 4) screenshot.py, screen_reader.py, ocr.py
├── control/               (PHASE 5) mouse.py, keyboard.py, window_manager.py, terminal.py
├── voice/                 (PHASE 6) speech_to_text.py, text_to_speech.py, voice_manager.py
└── storage/               (PHASE 3) database.py, conversation_store.py
```

## Ma'lumot oqimi (rejalashtirilgan)

```
Foydalanuvchi matni
   → ChatWidget.message_submitted
   → MainWindow (UI thread)
   → QThread worker → core.ai_engine
   → ProviderInterface (OpenCode CLI subprocess / Ollama)
   → javob signal orqali UI threadga qaytadi
   → ChatWidget.add_assistant_message
```

GUI thread **hech qachon** tarmoq/subprocess kutmaydi.

## Provayder abstraksiyasi (PHASE 2 uchun shartnoma)

```python
class ProviderInterface(Protocol):
    name: str
    def is_available(self) -> bool: ...
    def capabilities(self, model: str) -> ModelCapabilities: ...  # text, vision, tools
    def complete(self, messages: list[Message], model: str) -> str: ...
    def stream(self, messages: list[Message], model: str) -> Iterator[str]: ...
```

Model imkoniyatlari (vision/tools) **tekshirilmasa** `False` deb hisoblanadi.

## Xavfsizlik

- Ruxsat qarori `core/permissions.py` da qabul qilinadi, model taklif qiladi, xolos.
- Xavfli buyruqlar ro'yxati (o'chirish, `sudo`, `chmod`, paket o'rnatish) alohida
  tasdiqlash dialogini talab qiladi; buyruq to'liq ko'rsatiladi.
- Maxfiy ma'lumot (parol, kalit, cookie) yig'ilmaydi va logga yozilmaydi.
- `subprocess.run([...])` argumentlar ro'yxati bilan, `shell=True`siz.

## Saqlash

- PHASE 1: `data/settings.json` (atomik yozish, buzilgan faylga chidamli).
- PHASE 3: `data/assistant.db` (SQLite: conversations, messages, tasks, preferences).
  Sxema migratsiyalari `storage/database.py` da versiyalanadi.

## Testlash strategiyasi

- `tests/conftest.py` — `QT_QPA_PLATFORM=offscreen`, sessiya bo'ylab bitta QApplication.
- UI testlari widget darajasida; AI testlari mock provider bilan (PHASE 2).
- Har o'zgarishdan keyin `compileall` + `pytest`.
