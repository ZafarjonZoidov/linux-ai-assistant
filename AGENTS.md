# AGENTS.md — Linux AI Assistant

Bu fayl loyihaning **yagona** agent instruction fayli. Freebuff (Codebuff) `AGENTS.md`
faylini o'qiydi. Boshqa ziddiyatli instruction fayl (`CLAUDE.md`, `.cursorrules` va h.k.)
yaratilmasin.

## 1. Loyiha maqsadi

Linux (Kali Rolling, XFCE, X11) uchun HeyClicky uslubidagi ish stoli AI yordamchisi:
matnli suhbat, ekranni tushunish, ruxsat bilan kompyuterni boshqarish, takrorlanuvchi
vazifalarni avtomatlashtirish va suhbat kontekstini eslab qolish.

- Asosiy interfeys tili: **o'zbekcha**; assistant ingliz va rus tillarini ham tushunadi.
- Maqsadli apparat: Intel i5-13420H, 8 GB RAM, Intel UHD — yengil va tejamkor bo'lishi shart.
- Hech qanday pullik API kalit talab qilinmaydi. Bepul provayderlar ustuvor.

## 2. Texnologiya to'plami

| Qatlam | Texnologiya |
|---|---|
| GUI | Python 3.14, PySide6 6.12, Qt Widgets |
| AI | modulli provider interfeys, OpenCode CLI (subprocess), keyinroq Ollama |
| Xotira | SQLite (PHASE 3), hozircha `data/settings.json` |
| Ekran | X11 skrinshot (`scrot` yoki Qt), OCR (PHASE 4) |
| Boshqaruv | `xdotool`, `subprocess` (faqat tasdiqlangan buyruqlar) |
| Ovoz | STT/TTS (PHASE 6) |
| Testlar | pytest (offscreen Qt: `QT_QPA_PLATFORM=offscreen`) |

Virtual muhit: `.venv` (Python 3.14.10). Buyruqlar doim `.venv/bin/python ...` bilan.

## 3. Arxitektura qoidalari

- `core/` — mantiq, AI, xotira, ruxsatlar; **Qt import qilmaydi** (test qilish oson bo'lsin).
- `desktop/` — faqat UI (oynalar, widgetlar, tema).
- `vision/`, `control/`, `voice/` — tizim bilan ishlash; UI dan mustaqil.
- `storage/` — SQLite va saqlash.
- `tests/` — pytest testlari.
- Modullar bir-birini faqat aniq interfeys orqali chaqiradi; siklik import taqiqlanadi.
- Uzoq davom etadigan ishlar (AI so'rovi, OCR, skrinshot) **GUI threadda bajarilmaydi** —
  `QThread` / worker ishlatiladi.

## 4. Kod uslubi

- Python 3.14, `from __future__ import annotations`, type hints.
- Fayl boshida qisqa o'zbekcha docstring (nima uchun kerakligi).
- `snake_case` funksiyalar, `PascalCase` klasslar, `UPPER_SNAKE` konstantalar.
- Har bir xato **yashirilmaydi**: `except Exception: pass` taqiqlanadi.
- Matnlar foydalanuvchi tilida (o'zbekcha), kod identifikatorlari inglizcha.
- Keraksiz dependency qo'shilmaydi; avval mavjud vosita tekshiriladi.

## 5. Xavfsizlik qoidalari (qat'iy)

1. Xavfli amallar (fayl o'chirish, tizim sozlamalari, paket o'rnatish, `chmod`,
   `sudo`, tashqi xizmatga ma'lumot yuborish) **har doim** foydalanuvchi tasdig'ini talab qiladi.
2. Bajariladigan aniq buyruq ko'rsatiladi va bekor qilish imkoniyati beriladi.
3. AI modeli ruxsat tizimini chetlab o'ta olmaydi — tekshiruv UI/qatlamda, modelda emas.
4. Parol, shaxsiy kalit, cookie, token yig'ilmaydi va saqlanmaydi; loglarga chiqarilmaydi.
5. `shell=True` faqat majburiy holatda; afzal — argumentlar ro'yxati bilan `subprocess.run`.
6. Skrinshot faqat foydalanuvchi so'raganda olinadi va yuborishdan oldin tasdiqlanadi.

## 6. Test talablari

- Har o'zgarishdan keyin: `.venv/bin/python -m compileall app.py core desktop vision control voice storage tests`
- `.venv/bin/python -m pytest tests -q`
- Testlar ekransiz ishlashi shart (`tests/conftest.py` buni ta'minlaydi).
- Testni "yashil" qilish uchun assertionni bo'shashtirish yoki testni o'chirish taqiqlanadi.
- Yangi funksiya qo'shilsa, unga test yoziladi.

## 7. Xatolar bilan ishlash

Xato yuz berganda: manbani aniqlash → sababini tushuntirish → tuzatish → testni qayta
ishga tushirish. Tuzatib bo'lmasa, `docs/CURRENT_STATE.md` dagi formatda hisobot yoziladi:

```
ERROR REPORT
1. Error title:
2. Affected file:
3. Exact location:
4. Error message:
5. What caused it:
6. Why it happened:
7. What has already been tried:
8. Recommended solution:
9. Exact next action for the user:
```

Foydalanuvchi ChatGPT'dan olgan tuzatish promptini yuborsa: fayllarni o'qib, sababni
tekshirib, faqat kerakli joyni o'zgartirish; ishlaydigan kodni ko'r-ko'rona almashtirmaslik.

## 7a. Git qoidalari

- Repozitoriy: `https://github.com/ZafarjonZoidov/linux-ai-assistant.git` (branch `main`).
- Remote **SHA-256** obyekt formatida. Lokal repo ham SHA-256
  (`git rev-parse --show-object-format`). Repozitoriyni qayta `git init` qilishda
  `--object-format=sha256` ko'rsatilishi shart, aks holda push rad etiladi.
- Har muhim bosqich (PHASE) yakunida **commit** qilinadi, xabar qisqa va aniq bo'ladi.
- Katta o'zgarishdan oldin `git status` tekshiriladi; ishlaydigan kod saqlanadi.
- **Hech qachon** token, API kalit, parol, `.env`, baza fayli yoki shaxsiy ma'lumot
  commit qilinmaydi. `.gitignore` maxfiy fayllarni qamrab oladi.
- Push faqat foydalanuvchi ruxsat berganda. Token fayldan `GIT_ASKPASS` orqali
  o'qiladi va hech qachon terminalga, kodga yoki `git remote` URL ga yozilmaydi.

## 8. Hujjatlar va sessiya davomiyligi

Har muhim o'zgarishdan keyin yangilanadi:

- `docs/CURRENT_STATE.md` — joriy holat (12 bo'lim, quyida).
- `docs/DEVELOPMENT_LOG.md` — qilingan ishlar, qarorlar, xatolar, test natijalari.
- `docs/ROADMAP.md` — bosqichlar holati.

"Read the project instructions and continue from where we stopped" deyilsa:
AGENTS.md → CURRENT_STATE.md → DEVELOPMENT_LOG.md → ROADMAP.md → haqiqiy fayllar →
`git status` tekshiriladi, so'ng hujjatdagi "keyingi vazifa"dan davom etiladi.
Hujjatga ko'r-ko'rona ishonilmaydi.

## 9. Joriy bosqich

**PHASE 4 — Screen Vision (tayyor).** Skrinshot, oldindan ko'rish, OCR (tesseract
mavjud bo'lsa) va tasdiq bilan vision modelga yuborish ishlaydi. Keyingi vazifa:
PHASE 5 — xavfsiz kompyuter boshqaruvi (`xdotool`, tasdiqlash tizimi).
Batafsil: `docs/CURRENT_STATE.md`.

Foydalanuvchi «davom et» desa — PHASE 5 dan davom etiladi (qaytadan boshlanmaydi).

Ma'lumotlar: `data/assistant.db` — hech qachon git'ga qo'shilmaydi va commit
qilinmaydi. Maxfiy ma'lumot (parol, token) bazaga ham yozilmaydi.
