# Linux AI Assistant

Kali Linux (XFCE, X11) uchun zamonaviy ish stoli AI yordamchisi. Loyiha bosqichma-bosqich
qurilmoqda — hozir **PHASE 1 (poydevor)** tayyor.

## Hozir ishlaydigan narsalar

- Professional qorong'i (dark) interfeys: sidebar, chat, model tanlash, holat ko'rsatkichlari.
- 7 bo'lim: Chat, Screen Vision, Computer Control, AI Agents, Memory, Automation, Settings.
- Sozlamalar `data/settings.json` ga saqlanadi (model, til, xavfsizlik bayroqlari).
- Xabarlar chatda ko'rsatiladi; GUI bloklanmaydi.
- 14 ta avtomatik test o'tadi.

## Hali yo'q (keyingi bosqichlar)

- AI javoblari (PHASE 2), suhbat tarixi bazasi (PHASE 3), ekran tahlili (PHASE 4),
  sichqoncha/klaviatura boshqaruvi (PHASE 5), ovoz (PHASE 6), agentlar (PHASE 7).

## Ishga tushirish

```bash
cd ~/linux-ai-assistant
.venv/bin/python app.py
```

Agar PySide6 topilmasa:

```bash
.venv/bin/pip install -r requirements.txt
```

## Testlar

```bash
.venv/bin/python -m pytest tests -q
```

Testlar ekransiz (offscreen) ishlaydi, shuning uchun GUI ochilmaydi.

## Loyiha tuzilishi

```
app.py              kirish nuqtasi
core/               sozlamalar, kelajakda AI, xotira, ruxsatlar
desktop/            PySide6 interfeys (tema, sidebar, chat, sahifalar)
vision/             skrinshot/OCR (PHASE 4)
control/            xdotool boshqaruvi (PHASE 5)
voice/              STT/TTS (PHASE 6)
storage/            SQLite (PHASE 3)
tests/              pytest testlari
data/               sozlamalar va foydalanuvchi ma'lumotlari (git'ga kirmaydi)
docs/               arxitektura, jurnal, roadmap, joriy holat
```

Batafsil: `docs/ARCHITECTURE.md`, `docs/CURRENT_STATE.md`, `docs/ROADMAP.md`.
Agentlar uchun qoidalar: `AGENTS.md`.

## Ma'lumotlar va maxfiylik

Sozlamalar faylida API kalit, token yoki parol saqlanmaydi. Skrinshotlar `data/screenshots/`
ichida saqlanadi va hech qayerga avtomatik yuborilmaydi.
