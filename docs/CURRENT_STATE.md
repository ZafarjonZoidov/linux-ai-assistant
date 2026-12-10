# CURRENT STATE — Linux AI Assistant

> Oxirgi yangilanish: 2026-12-10 (PHASE 2 yakuni)
> Bu fayl har sessiya oxirida yangilanadi. Keyingi sessiya shu yerdan davom etadi.

## 1. Loyiha haqida qisqacha

Linux (Kali Rolling, XFCE, X11) uchun HeyClicky uslubidagi AI ish stoli yordamchisi.
Python 3.14 + PySide6. Maqsad: suhbat, ekranni tushunish, ruxsat bilan kompyuter
boshqaruvi, avtomatlashtirish, xotira. Bepul AI provayderlar ustuvor.

## 2. Joriy bosqich

**PHASE 2 — AI integratsiyasi: TAYYOR.**
Chatdagi xabarlarga haqiqiy AI modeli javob beradi (OpenCode CLI orqali, bepul model,
API kalitsiz). Javob worker threadda olinadi — GUI muzlamaydi.

## 3. Bajarilgan ishlar

**PHASE 1 (2026-12-10):** poydevor arxitektura, tema, sidebar, chat, sozlamalar, testlar,
hujjatlar, `AGENTS.md`.

**PHASE 2 (2026-12-10):**
- OpenCode CLI o'rganildi (v2.5.0): `opencode run`, `--format json`, `--model`, `--file`.
- `core/provider_interface.py` — `Message`, `ModelCapabilities`, `ProviderError`,
  `ProviderInterface` shartnomasi.
- `core/opencode_provider.py` — JSON-lines chiqishini tahlil qiluvchi provayder;
  timeout, CLI yo'qligi, model mavjud emasligi, bo'sh javob — hammasi `ProviderError`.
- `core/model_manager.py` — model ro'yxati (`opencode models`), tekshirilgan
  imkoniyatlar reyestri, zaxira ro'yxat.
- `core/ai_engine.py` — suhbat tarixini tayyorlash (oxirgi 20 xabar), model tekshiruvi.
- `desktop/ai_worker.py` — `QThread` asosidagi worker (`succeeded` / `failed` signallari).
- Chat integratsiyasi: "AI javob bermoqda..." holati, xatoning chatda ko'rsatilishi,
  sidebar/header ulanish holati, javoblar markdown bilan chiqadi.
- Testlar: 36 ta (provider, engine, model manager, GUI integratsiyasi qo'shildi).

## 4. Hozir ustida ishlanayotgan narsa

Hech narsa — PHASE 2 yakunlandi. Keyingi ish PHASE 3 (SQLite xotira).

## 5. Hali amalga oshirilmagan

- Suhbat tarixini saqlash/tiklash, SQLite (PHASE 3).
- Skrinshot, OCR, vision modelni UI dan ishlatish (PHASE 4). `tesseract` o'rnatilmagan.
- Sichqoncha/klaviatura boshqaruvi va tasdiqlash oqimi (PHASE 5).
- Ovoz (PHASE 6). Agentlar/avtomatlashtirish (PHASE 7).
- Streaming javob: CLI `run` bitta `text` hodisasi beradi — oqim yo'q.
- Tools (fayl o'qish/yozish) imkoniyati tekshirilmagan va hozircha ishlatilmaydi.

## 6. Joriy loyiha tuzilishi

```
app.py
requirements.txt / requirements-dev.txt
AGENTS.md / README.md / .gitignore
core/
  config.py            sozlamalar + yo'llar
  provider_interface.py
  opencode_provider.py
  model_manager.py
  ai_engine.py
desktop/
  main_window.py chat_widget.py sidebar.py settings_page.py pages.py
  ai_worker.py theme.py assets/arrow_down.svg
vision/ control/ voice/ storage/    (bo'sh paketlar — PHASE 3+)
tests/ conftest.py fakes.py test_config.py test_ui_smoke.py
       test_provider.py test_ai_engine.py test_ai_ui.py
data/                                (git'ga kirmaydi; workspace/ — AI ish papkasi)
docs/ ARCHITECTURE.md DEVELOPMENT_LOG.md ROADMAP.md CURRENT_STATE.md
```

## 7. Muhim texnik qarorlar

1. **CLI integratsiyasi `subprocess` bilan**, `shell=True`siz; ish papkasi bo'sh
   `data/workspace` — model loyiha fayllarini tasodifan o'zgartirmaydi.
2. **`--format json`** ishlatiladi: `type=text` qatorlaridan javob yig'iladi.
   Noma'lum model **exit 0** bilan xato berishi aniqlandi, shuning uchun faqat exit
   code'ga ishonilmaydi — `error` hodisasi va matn ham tekshiriladi.
3. **Stateless suhbat**: har so'rovda oxirgi 20 xabar bitta promptga yig'iladi
   (OpenCode sessiyasiga bog'lanmaydi — oldindan aytish mumkin bo'lgan xatti-harakat).
4. **Imkoniyatlar konservativ**: faqat sinovdan o'tgan model uchun `verified=True`.
5. **Worker `QThread`** — GUI thread hech qachon subprocess kutmaydi.
6. **Model ro'yxati va versiya** sidebar/headerda halol ko'rsatiladi.

## 8. Tekshirilgan modellar (2026-12-10, opencode v2.5.0)

| Model | Matn | Rasm | Natija |
|---|---|---|---|
| `opencode/deepseek-v4.1-flash-free` | ✓ | ✗ (tekshirilmagan) | javob ~0.5 s, cost 0 |
| `opencode/nemotron-3.5-super-vl-free` | ✓ | ✓ (`--file` bilan "Red" dedi) | ishlaydi |
| boshqa `opencode/*-free` | tekshirilmagan | tekshirilmagan | taxmin qilinmaydi |

## 9. Ma'lum xatolar

Hozircha ma'lum xato yo'q.

## 10. Oxirgi muvaffaqiyatli tekshiruvlar

- `python -m compileall app.py core desktop tests` — OK.
- `python -m pytest tests -q` — **36 passed**.
- Haqiqiy model bilan `AiEngine` sinovi: Linux haqida to'g'ri javob; noma'lum model
  toza `ProviderError` berdi.
- GUI ichida (QThread, offscreen) real model javobi: `history roles: ['user','assistant']`,
  `connected: True`, markdown javob ko'rsatildi.

## 11. Aniq keyingi vazifa — PHASE 3 (Memory)

1. `storage/database.py` — SQLite sxemasi (conversations, messages, settings/tasks),
   `PRAGMA foreign_keys`, indekslar, sodda migratsiya versiyasi.
2. `storage/conversation_store.py` — suhbat yaratish, xabar qo'shish, ro'yxat, o'chirish.
3. `core/memory.py` — kontekstni bazadan yig'ish; `save_history` sozlamasiga rioya qilish.
4. UI: Memory sahifasida suhbatlar ro'yxati, ochish va o'chirish; sidebar tarixi.
5. Maxfiy ma'lumotni saqlamaslik: oddiy filtr + hujjat.
6. Testlar (temp DB) va hujjatlarni yangilash.

## 12. Oxirgi o'zgargan fayllar

`core/provider_interface.py`, `core/opencode_provider.py`, `core/model_manager.py`,
`core/ai_engine.py`, `desktop/ai_worker.py`, `desktop/main_window.py`,
`desktop/settings_page.py`, `desktop/chat_widget.py`, `desktop/sidebar.py`,
`core/config.py`, `tests/*`, `docs/*`, `README.md`, `AGENTS.md`.

## 13. Ma'lum cheklovlar

- Streaming yo'q — javob to'liq kelgach ko'rsatiladi (CLI cheklovi).
- Vision model mavjud, lekin UI da skrinshot yuborish PHASE 4 da qo'shiladi.
- Suhbat tarixi hozircha faqat xotirada; dastur yopilsa yo'qoladi.
- `opencode` CLI bo'lmasa AI ishlamaydi (chatda aniq xato ko'rsatiladi).
- Javoblar markdown sifatida ko'rsatiladi; juda katta kod bloklari uchun alohida
  ko'rish oynasi yo'q.
- Bir vaqtda faqat bitta AI so'rovi (worker band bo'lsa yangi xabar bloklanadi).
- `tesseract-ocr` hali o'rnatilmagan.
