# Linux AI Assistant

Kali Linux (XFCE, X11) uchun zamonaviy ish stoli AI yordamchisi. Loyiha bosqichma-bosqich
qurilmoqda — hozir **PHASE 4 (ekran tahlili)** tayyor.

## Hozir ishlaydigan narsalar

- Professional qorong'i (dark) interfeys: sidebar, chat, model tanlash, holat ko'rsatkichlari.
- 7 bo'lim: Chat, Screen Vision, Computer Control, AI Agents, Memory, Automation, Settings.
- Sozlamalar `data/settings.json` ga saqlanadi (model, til, xavfsizlik bayroqlari).
- Haqiqiy AI javoblari: OpenCode CLI orqali bepul model (API kalitsiz), worker threadda.
- Model tanlash (header yoki Settings), imkoniyatlar ko'rsatkichi.
- Xatolar chatda tushunarli ko'rsatiladi (model yo'q, timeout, CLI yo'q).
- Suhbatlar SQLite bazasida saqlanadi (`data/assistant.db`), qayta ochilganda tiklanadi.
- Memory sahifasida suhbatlarni ko'rish, ochish va o'chirish; sidebar'da oxirgi suhbatlar.
- Parol/token/API kalitlar bazaga yozilmaydi (filtrlanadi); tarixni Settings'dan o'chirish mumkin.
- Screen Vision: skrinshot + oldindan ko'rish, OCR (agar tesseract bo'lsa) va
  vision modelga tasdiq bilan yuborish.
- Javoblar markdown bilan chiqadi; GUI bloklanmaydi.
- 72 ta avtomatik test o'tadi.

## Hali yo'q (keyingi bosqichlar)

- Sichqoncha/klaviatura boshqaruvi (PHASE 5), ovoz (PHASE 6), agentlar (PHASE 7).
- Suhbatni qidirish, nomini o'zgartirish, eksport qilish.
- Rasmga annotatsiya, ekran sohasini tanlash.

## OCR (ixtiyoriy)

Skrinshotdan matn ajratish uchun tizim paketi kerak:

```bash
sudo apt update
sudo apt install tesseract-ocr tesseract-ocr-uzb tesseract-ocr-rus
```

O'rnatilmagan bo'lsa ilova ishlayveradi, OCR tugmasi holati va yo'riqnoma ko'rsatiladi.

## Screen Vision xavfsizligi

Skrinshot hech qachon avtomatik yuborilmaydi. Settings → «Skrinshotni AI ga yuborishga
ruxsat» yoqilishi va har safar tasdiqlash dialogida ruxsat berilishi kerak; dialogda
fayl nomi va model ko'rsatiladi.
- Streaming javob (CLI hozircha bitta to'liq javob qaytaradi).

## AI qanday ishlaydi

`opencode run --format json --model <model> "<prompt>"` buyrug'i `subprocess` bilan,
`shell=True`siz chaqiriladi. Javob `text` hodisalaridan yig'iladi. Suhbatning oxirgi
20 xabari har so'rovda promptga qo'shiladi. AI bo'sh `data/workspace` papkasida
ishlaydi — loyiha fayllariga tegmaydi.

Tekshirilgan bepul modellar (2026-12-10):

- `opencode/deepseek-v4.1-flash-free` — matn.
- `opencode/nemotron-3.5-super-vl-free` — matn + rasm (`--file`).

## Ishga tushirish

```bash
cd ~/linux-ai-assistant
.venv/bin/python app.py
```

Suhbatlar `data/assistant.db` da saqlanadi. Bazani tozalash uchun shu faylni
o'chirish kifoya (ilova keyingi ochilishda yangisini yaratadi).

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
storage/            SQLite: baza va suhbat store
tests/              pytest testlari
data/               sozlamalar va foydalanuvchi ma'lumotlari (git'ga kirmaydi)
docs/               arxitektura, jurnal, roadmap, joriy holat
```

Batafsil: `docs/ARCHITECTURE.md`, `docs/CURRENT_STATE.md`, `docs/ROADMAP.md`.
Agentlar uchun qoidalar: `AGENTS.md`.

## Ma'lumotlar va maxfiylik

Sozlamalar faylida API kalit, token yoki parol saqlanmaydi. Skrinshotlar `data/screenshots/`
ichida saqlanadi va hech qayerga avtomatik yuborilmaydi.
