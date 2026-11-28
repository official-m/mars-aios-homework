# MARS LMS: API ro'yxati va agentlar rejasi

Muallif: Mirobid (COO) · nF-2781 · 27.11.2026
Manba: Swagger `https://mars-backend-uvh8.onrender.com/api-docs.json` (MARS API 2.1.0, 605 endpoint, 103 bo'lim)

## Tekshiruv natijasi (27.11.2026, 20:03)
- Swagger'da borligi: rejadagi **48 ta endpoint'ning 48 tasi** Swagger'da bor.
- Jonli API (tokensiz GET): **45 tasi `401`** (route bor va himoyalangan), **3 tasi `200`** (ochiq: `/api/health`, `/courses`, `/curriculum/modules`).
- **Tekshirilmagan:** har bir rol (ceo, bm, finance, admin, curator) ushbu endpoint'larga ruxsatga egami. Buni haqiqiy token bilan tekshirish kerak, qilinmagan.
- Swagger izohi bo'yicha topilgan xato: `GET /branch-manager/inbox/requests` va `GET /branch-manager/inbox/expenses` endpoint'lari **"CEO only"**. Ular COO (`bm`) agentidan olinib, CEO agentiga o'tkazildi.

Belgilar: ✅ Swagger'da bor va jonli API javob berdi · ⚠️ rol ruxsati tokensiz tekshirilmagan · 🌐 ochiq (tokensiz 200)

## Ierarxiya (Digital Organization)
```
CEO agent (orkestrator)
├── COO agent ── Schedule · Resource · Reception · Operations (sub-agentlar)
├── CFO agent
├── CTO agent
├── CMO agent
├── HR agent
├── Academic agent (taklif)
└── CAO agent (mustaqil audit, CEO'ga to'g'ridan-to'g'ri)
```

## Agentlar, login roli va endpoint'lar (faqat GET)

| Agent | Vazifasi | Login (Swagger'da bor) | Endpoint'lar |
|---|---|---|---|
| **CEO** | Umumiy ko'rinish, tasdiqlar, orkestrator | `POST /ceo/login` | `GET /reports-v2/ceo`, `GET /stats/overview`, `GET /stats/trends/monthly`, `GET /ceo/stats`, `GET /branch-manager/inbox/requests`, `GET /branch-manager/inbox/expenses` |
| **COO / Schedule** | Jadval va xona to'qnashuvlari | `POST /bm/login` | `GET /branch-manager/schedule/conflicts`, `GET /branch-manager/rooms/availability` |
| **COO / Resource** | Mentor va guruh yuklamasi | `POST /bm/login` | `GET /mentors`, `GET /groups`, `GET /groups/stats/overview`, `GET /dashboard/groups/incomplete` |
| **COO / Reception** | So'rov, muammo, reception vazifalari | `POST /bm/login` | `GET /branch-manager/requests`, `GET /branch-manager/issues`, `GET /branch-manager/reception/tasks` |
| **COO / Operations** | Filial KPI va ogohlantirishlar | `POST /bm/login` | `GET /branch-manager/overview`, `GET /branch-manager/alerts`, `GET /branch-manager/activity`, `GET /branch-manager/finance/discount-requests` |
| **CFO** | Tushum, qarzdorlar, xarajat, kassa | `POST /finance/login` | `GET /finance/overview`, `GET /payments/stats/overview`, `GET /payments/stats/monthly-revenue`, `GET /dashboard/debtors`, `GET /expenses`, `GET /cash/balance`, `GET /reports-v2/finance` |
| **CTO** | Tizim salomatligi, audit jurnali | `POST /admins/login` | `GET /api/health` 🌐, `GET /meta/entities`, `GET /audit` (Swagger: "faqat admin") |
| **CMO** | Lead voronkasi, referral, SMS, so'rovnoma | rol tasdiqlanmagan ⚠️ | `GET /leads`, `GET /leads/stats/funnel`, `GET /referrals`, `GET /sms/history`, `GET /surveys` |
| **HR** | Mentorlar, stavkalar, oylik, yollash so'rovlari | `POST /bm/login` ⚠️ | `GET /mentors/stats`, `GET /mentor-rates`, `GET /payroll`, `GET /branch-manager/employees`, `GET /branch-manager/employees/hiring-requests` |
| **Academic** (taklif) | Kurs, o'quv reja, davomat, uy vazifa | `POST /curator/login` ⚠️ | `GET /courses` 🌐, `GET /curriculum/modules` 🌐, `GET /attendance/stats`, `GET /homework`, `GET /dashboard/groups/enrollment` |
| **CAO** | Mustaqil audit: hisobotlarni manba bilan solishtirish | `POST /admins/login` ⚠️ | `GET /stats/attendance`, `GET /stats/homework`, `GET /students/report/stats`, `GET /quizzes/analytics` |

Hamma endpoint'lar ✅, rol ruxsati esa ⚠️ (token bilan hali tekshirilmagan).

## 6 ta majburiy qatlam (qisqa)
- **Identity:** `agent_id`, `owner` (odam), `role`, `login endpoint`, har bir so'rovda `trace_id`. Token faqat MCP jarayoni xotirasida turadi.
- **RBAC:** agent → rol → yuqoridagi endpoint allowlist. Ro'yxatda yo'q endpoint kod darajasida bloklanadi.
- **ABAC:** `branchId` (BM faqat o'z filiali), `groupId`, `ownerId`, vaqt. Shaxsiy ma'lumot (telefon, to'lov tafsiloti) hisobotga chiqmaydi.
- **State:** `pending → running → waiting_approval → done / failed`.
- **Memory:** sessiya xotirasi (suhbat) + doimiy xotira (kechagi ochiq muammolar, qarorlar). Parol, token, telefon saqlanmaydi.
- **A2A:** `{from, to, task, payload, status, trace_id}`. Misol: COO → CEO `daily_report`; moliya masalasi → CFO; texnik nosozlik → CTO; CAO har qanday hisobotni tekshira oladi.

## Inson tasdig'i va Self-improvement
- `POST/PUT/PATCH/DELETE`, pul, chegirma va shaxsiy ma'lumot bilan bog'liq har qanday amal faqat inson tasdig'i bilan. Bu prompt bilan emas, kod darajasidagi guardrail bilan majburlanadi.
- Self-improvement: xato va javoblar logga yoziladi, CEO orkestratori tahlil qiladi, qoida yangilanishini inson tasdiqlaydi. Agent o'z ruxsatlarini o'zi kengaytira olmaydi.

## Keyingi qadam (28.11, 18:00 gacha)
1. Har bir rol uchun haqiqiy token bilan ruxsatni tekshirish (⚠️ larni yopish).
2. To'liq `.md` hujjat, Mermaid diagramma, policy, cheklovlar va repo havolasi.
3. COO sub-agentlarini (B varianti) Hermes profiliga ko'chirish; `inbox/*` endpoint'larini COO profilidan olib tashlash.
