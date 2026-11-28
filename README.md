# MARS LMS: Digital Organization va AIOS arxitekturasi

Muallif: **Mirobid Mirqobilov** (COO, Jamol jamoasi, nF-2781) · 28.11.2026
SaaS: MARS LMS · Backend: `https://mars-backend-uvh8.onrender.com` · Swagger: `/api-docs` (MARS API 2.1.0, 605 endpoint, 103 bo'lim)
Kod manbasi: `LMS-JAMOL/MARS-backend`, `main` (`9e45c17`)

---

## 0. Qisqacha
MARS LMS SaaS ustiga **12 ta agentli Digital Organization** quriladi: **8 ta boshqaruv agenti** (CEO orkestrator; COO, CFO, CTO, CMO, HR, Academic Manager; mustaqil CAO audit) va **COO'ning 4 ta sub-agenti** (Schedule, Resource, Reception, Operations). §3 jadvalida COO o'zining 4 ta sub-agenti orqali ko'rsatilgan, shuning uchun jadvalda 11 ta qator bor. Har bir agent bitta login roli bilan ishlaydi va faqat o'z ishiga kerakli **GET** endpoint'larni o'qiydi. Har qanday yozish (`POST/PUT/PATCH/DELETE`), pul yoki shaxsiy ma'lumot bilan bog'liq amal faqat inson tasdig'i bilan bajariladi. Bu taqiq kod darajasidagi guardrail bilan majburlanadi.

## 1. Tekshiruv usuli va natijasi

| Daraja | Qanday tekshirildi | Natija |
|---|---|---|
| 1. Hujjatda bor | Swagger JSON (`/api-docs.json`) | ✅ 48/48 |
| 2. Jonli ishlaydi | Tokensiz `GET` (27.11, 20:03) | ✅ 45 tasi `401` (himoyalangan), 3 tasi `200` (ochiq) |
| 3. Rolga ruxsat (kod) | `MARS-backend` dagi `authenticate` + `requireRoles(...)` | ✅ 48/48 endpoint'ning ruxsat roli aniqlandi |
| 4. Rolga ruxsat (jonli token) | `check_roles.py` (faqat GET, token xotirada), 28.11 test akkauntlari: ceo, bm, finance, admin | ✅ agent o'z roli bilan: 44 ta `200`, 3 ta `400` (rol o'tdi, majburiy query parametr yetishmadi), 0 ta `403` (`/payroll` tuzatilgandan keyin). Academic Manager (`academic_manager`) uchun akkaunt yo'q, uning 5 ta yopiq endpoint'i jonli token bilan tekshirilmagan ⏳. To'liq matritsa: [RBAC-RESULTS.md](RBAC-RESULTS.md) |

- 2- va 3-daraja bir-biriga mos chiqdi: tokensiz `200` qaytargan 3 ta endpoint (`/api/health`, `/courses`, `/curriculum/modules`) kodda ham `authenticate` siz.
- **Topilgan nomuvofiqliklar va tuzatishlar** (kod bo'yicha):
  - `GET /branch-manager/inbox/requests`, `GET /branch-manager/inbox/expenses` → `requireRoles('ceo')`. COO (`bm`) dan **CEO** ga o'tkazildi.
  - `GET /payments/stats/monthly-revenue` (admin, ceo) va `GET /dashboard/debtors` (`finance` roli yo'q) → CFO'dan **CEO** ga.
  - `GET /mentor-rates` (ceo, finance) → HR'dan **CFO** ga. `GET /mentors/stats` (admin, ceo) → HR'da `GET /mentors` (bm) bilan almashtirildi.
  - `GET /attendance/stats`, `GET /homework` (`academic_manager` roli yo'q) → Academic'dan **CAO** ga (admin).
- **Jonli token topgan xato** (kod tahlili noto'g'ri edi): `GET /payroll` → bm `403`, finance `403`, admin `200`, ceo `400` (ruxsat bor, parametr kerak). Kodda `/payroll` ikki marta e'lon qilingan, statik tahlil ikkinchisini o'qigan. HR'dan **CEO** ga o'tkazildi.
- `400` qaytgan 2 ta endpoint (`/branch-manager/rooms/availability` bm uchun, `/cash/balance` finance uchun) rolni rad etmaydi: so'rovga majburiy query parametr kerak. Agent ularni parametr bilan chaqiradi.

## 2. Ierarxiya (AI Employee → AI Department → Digital Organization → AI Management → Self-Improving)

```mermaid
flowchart TD
    H[Inson: Mirobid / rahbariyat] -->|tasdiq| CEO
    CEO[CEO agent - orkestrator] --> COO
    CEO --> CFO[CFO agent]
    CEO --> CTO[CTO agent]
    CEO --> CMO[CMO agent]
    CEO --> HR[HR agent]
    CEO --> ACM[Academic Manager agent]
    ACM -. tavsiya .-> COO
    ACM -. signal .-> HR
    CAO -. audit .-> ACM
    COO[COO agent] --> SCH[Schedule]
    COO --> RES[Resource]
    COO --> REC[Reception]
    COO --> OPS[Operations]
    CAO[CAO agent - mustaqil audit] -. tekshiradi .-> CEO
    CAO -. tekshiradi .-> COO
    CAO -. tekshiradi .-> CFO
    SI[Self-Improving sikli] -. taklif .-> H
```

## 3. Agentlar, rollar va endpoint'lar (faqat GET)

| Agent | Vazifasi | Login (rol) | Endpoint'lar | Kod ruxsati |
|---|---|---|---|---|
| **CEO** | Orkestrator, umumiy KPI, tasdiqlar navbati | `POST /ceo/login` (ceo) | `/reports-v2/ceo`, `/stats/overview`, `/stats/trends/monthly`, `/ceo/stats`, `/branch-manager/inbox/requests`, `/branch-manager/inbox/expenses`, `/payments/stats/monthly-revenue`, `/dashboard/debtors`, `/payroll` | ✅ ceo token: 8 × `200`, `/payroll` `400` (parametr kerak) |
| **COO / Schedule** | Jadval va xona to'qnashuvlari | `POST /bm/login` (bm) | `/branch-manager/schedule/conflicts`, `/branch-manager/rooms/availability` | ✅ bm |
| **COO / Resource** | Mentor va guruh yuklamasi | `POST /bm/login` (bm) | `/mentors`, `/groups`, `/groups/stats/overview`, `/dashboard/groups/incomplete` | ✅ bm |
| **COO / Reception** | So'rov, muammo, reception vazifalari | `POST /bm/login` (bm) | `/branch-manager/requests`, `/branch-manager/issues`, `/branch-manager/reception/tasks` | ✅ bm |
| **COO / Operations** | Filial KPI, ogohlantirishlar | `POST /bm/login` (bm) | `/branch-manager/overview`, `/branch-manager/alerts`, `/branch-manager/activity`, `/branch-manager/finance/discount-requests` | ✅ bm |
| **CFO** | Tushum, xarajat, kassa, mentor stavkalari | `POST /finance/login` (finance) | `/finance/overview`, `/payments/stats/overview`, `/expenses`, `/cash/balance`, `/reports-v2/finance`, `/mentor-rates` | ✅ finance |
| **CTO** | Tizim salomatligi, audit jurnali, ma'lumot sxemasi | `POST /admins/login` (admin) | `/api/health` (ochiq), `/meta/entities`, `/audit` | ✅ admin |
| **CMO** | Lead voronkasi, referral, SMS, so'rovnoma | `POST /admins/login` (admin) | `/leads`, `/leads/stats/funnel`, `/referrals`, `/sms/history`, `/surveys` | ✅ admin* |
| **HR** | Xodimlar va yollash so'rovlari (oylik CEO'da) | `POST /bm/login` (bm) | `/branch-manager/employees`, `/branch-manager/employees/hiring-requests`, `/mentors` | ✅ bm token: 3 × `200` |
| **Academic Manager** | Ta'lim sifati: test natijalari, rivojlanish, mentor so'rovlari, o'quv dasturi (batafsil §3.1) | `POST /role-auth/login` (`academic_manager`) | `/role-panels/academic-manager/overview`, `/mentor-requests`, `/quizzes/analytics`, `/students/report/stats`, `/dashboard/groups/enrollment`, `/courses` (ochiq), `/courses/{id}/curriculum` (ochiq), `/curriculum/modules` (ochiq) | ✅ kod: academic_manager. ⏳ jonli token: akkaunt yo'q |
| **CAO** | Mustaqil audit: hisobotni manba bilan solishtirish | `POST /admins/login` (admin) | `/stats/attendance`, `/stats/homework`, `/attendance/stats`, `/homework`, `/students/report/stats`, `/quizzes/analytics` | ✅ admin |

### 3.1. Academic Manager (taklif, 28.11)
**Nega kerak:** MARS'ning asosiy faoliyati ta'lim, lekin 7 ta C-level agentning hech biri ta'lim **sifati** uchun javob bermaydi. Backend buni qo'llab-quvvatlaydi: alohida `academic_manager` roli, modeli, `POST /role-auth/login` va maxsus panel (`/role-panels/academic-manager/overview`) bor.

**Vazifalar takrorlanmaydi:**
| Agent | Nimaga javob beradi | Academic Manager'dan farqi |
|---|---|---|
| COO | Dars **qanday tashkil etilgani**: jadval, xona, yuklama | Academic Manager dars **natijasini** ko'radi |
| HR | Mentorni yollash va xodim sifatida rivojlantirish | Academic Manager mentorning **pedagogik samarasini** baholaydi |
| CFO | Mentor maoshi | Moliyaga tegmaydi |
| CTO | Platformaning texnik ishlashi | Texnikaga tegmaydi |
| CAO | **Mustaqil audit** | `/quizzes/analytics` va `/students/report/stats` ni ikkalasi o'qiydi: Academic Manager tavsiya berish uchun, CAO esa uning hisobotini manba bilan solishtirish uchun. CAO Academic Manager'ning ishini tekshiradi, uning o'rnini bosmaydi |

**Taklif qilingan, lekin `academic_manager` ga yopiq endpoint'lar** (kod: `LMS-JAMOL/MARS-backend` `main`):
| Endpoint | Swagger | Tokensiz | Kodda ruxsat berilgan rollar |
|---|---|---|---|
| `GET /attendance/stats` | ✅ | 401 | admin, bm, ceo, mentor, tutor |
| `GET /progress/group/{groupId}` | ✅ | 401 | admin, ceo, mentor, bm, tutor |
| `GET /homework/group/{groupId}` | ✅ | 401 | admin, mentor, ceo, tutor |

⚠️ Davomat, rivojlanish va uy vazifasi Academic Manager'ning asosiy vazifalari. Ularni ochish uchun backend'da shu 3 ta route'ning `requireRoles(...)` ro'yxatiga `'academic_manager'` (faqat o'qish) qo'shilishi kerak. Bu o'zgarish kutilmoqda. Ungacha agent bu ma'lumotni **A2A orqali CAO'dan ham so'ramaydi**, chunki bu RBAC'ni aylanib o'tish bo'ladi.

**Arxitektura:**
- **Identity:** `agent_id: mars-aios-academic`, egasi: jamoa a'zosi (Mirobid), `role: academic_manager`, har bir so'rovda `trace_id`.
- **ABAC:** `branchId` (o'z filiali), `groupId`, `courseId`. O'quvchi ma'lumoti faqat agregat ko'rinishida beriladi: ism yoki ID, telefonsiz.
- **State:** baho, davomat yoki o'quv dasturiga o'zgartirish faqat `waiting_approval` orqali, vakolatli inson tasdig'i bilan.
- **Memory:** tasdiqlangan akademik tavsiyalar va o'tgan oylardagi muammoli guruhlar saqlanadi. Shaxsiy ma'lumot saqlanmaydi.
- **A2A:** Academic Manager → COO (mentor yoki guruh bo'yicha tavsiya), → HR (pedagogik signal), → CEO (oylik sifat hisoboti). CAO → Academic Manager (hisobot tekshiruvi).
- **Self-improvement:** tavsiya natijasi keyingi oy ko'rsatkichi bilan solishtiriladi va logga yoziladi. Qoidani faqat inson yangilaydi.

\* CMO uchun `call_center` roli kamroq ruxsatli bo'lardi (`/leads`, `/sms/history` ga ochiq), lekin unga login endpoint topilmadi va `/referrals`, `/surveys` ga ruxsati yo'q. Shuning uchun hozircha `admin`. Bu ortiqcha ruxsat, keyingi qadamda torayishi kerak.

## 4. RBAC: rol → ruxsat
- Har bir agent **bitta rol** bilan kiradi, endpoint allowlist esa MCP serverda qat'iy yoziladi (`resource → path`). Agent URL'ni o'zi tanlay olmaydi.
- Backend ham `requireRoles(...)` bilan tekshiradi: agent allowlist'i xato bo'lsa ham, boshqa rol endpoint'i `403` qaytaradi. Ikki qavat himoya: MCP allowlist + backend RBAC.
- Minimal ruxsat: rejada faqat GET. Yozish ruxsati hech bir agentga berilmaydi.

## 5. ABAC: atribut bo'yicha
| Atribut | Qoida | Misol |
|---|---|---|
| `branchId` | BM/COO faqat o'z filiali | COO boshqa filial so'rovini ochmaydi |
| `groupId` | Mentor va Academic Manager faqat o'z guruhlari | guruh davomati faqat biriktirilgan mentorga |
| `ownerId` | Shaxsiy ma'lumot faqat egasiga yoki vakolatli xodimga | o'quvchi telefoni hisobotga chiqmaydi |
| vaqt | Tasdiq so'rovi muddati, ish vaqti | `waiting_approval` 24 soatda `expired` |
| ma'lumot turi | Pul, shaxsiy ma'lumot → inson tasdig'i | chegirma faqat ko'rsatiladi, tasdiqlanmaydi |

## 6. Identity
Har bir agentning "pasporti":
```json
{ "agent_id": "mars-aios-coo", "owner": "Mirobid", "role": "bm",
  "login": "POST /bm/login", "allowlist": ["schedule_conflicts", "..."], "trace_id": "t-2026-11-28-0001" }
```
- Token faqat MCP jarayoni xotirasida turadi, faylga va xotiraga yozilmaydi.
- Har bir so'rov va hisobotda `agent_id`, `owner`, `trace_id` va manba endpoint yoziladi (audit izi).

## 7. State (vazifa holati)
```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> running: agent oldi
    running --> waiting_approval: yozish / pul / shaxsiy ma'lumot
    waiting_approval --> running: inson tasdiqladi
    waiting_approval --> failed: rad etildi yoki muddati o'tdi
    running --> done: natija tekshirildi
    running --> failed: API xatosi (401/403/5xx)
    failed --> pending: qayta urinish (max 2)
    done --> [*]
```

## 8. Memory
| Tur | Nima | Qayerda | Muddat |
|---|---|---|---|
| Sessiya | Joriy suhbat, oraliq natijalar | Kontekst oynasi | Sessiya yopilguncha |
| Doimiy | Kechagi ochiq muammolar, qarorlar, tasdiqlangan qoidalar | Fayl / DB (Hermes memory) | Doimiy, inson tasdig'i bilan yoziladi |
| Saqlanmaydi | Parol, JWT, telefon, to'lov tafsiloti | — | — |

Kontekst oynasini tejash uchun har bir agentga faqat o'z tool'lari beriladi.

## 9. A2A (agentlararo aloqa)
Xabar formati:
```json
{ "from": "coo", "to": "ceo", "task": "daily_report", "payload": {"branchId": "...", "p1": 2},
  "status": "done", "trace_id": "t-2026-11-28-0001", "source": ["GET /branch-manager/alerts"] }
```
```mermaid
sequenceDiagram
    participant CEO
    participant COO
    participant CFO
    participant CAO
    CEO->>COO: task: daily_report (branchId, sana)
    COO->>COO: Schedule + Reception + Operations natijalari
    COO-->>CEO: daily_report (P1/P2/P3, manbalar)
    COO->>CFO: chegirma so'rovi topildi (faqat ma'lumot)
    CFO-->>CEO: moliyaviy xulosa
    CAO->>CEO: hisobotni manba bilan solishtirish natijasi
```
**Qoida:** A2A orqali ruxsatni chetlab o'tish mumkin emas. COO CFO'dan o'z roliga ochiq bo'lmagan ma'lumotni so'ramaydi, CFO faqat o'z ruxsatidagi xulosani beradi.

## 10. Biznes jarayoni misoli: yangi guruh ochish (darsdagi misol)
```mermaid
flowchart LR
    L[CMO: lead'lar yig'ildi<br/>GET /leads/stats/funnel] --> A[Academic Manager: guruh yetarlimi<br/>GET /dashboard/groups/enrollment]
    A --> R[COO/Resource: mos mentor va xona<br/>GET /mentors, GET /branch-manager/rooms/availability]
    R --> H{Inson tasdig'i:<br/>akademik menejer}
    H -->|ha| G[Guruh ochiladi: odam bajaradi]
    H -->|yo'q| X[failed + sabab]
```
Mentor sifat mezonlari bo'yicha tanlanadi: intizom, dars o'tish va bilim. Agent faqat tavsiya beradi, guruhni odam ochadi.

## 11. Qoidalar (Rules) va inson tasdig'i
| Amal | Agent nima qiladi | Kim tasdiqlaydi |
|---|---|---|
| Ma'lumot o'qish (GET, allowlist ichida) | O'zi bajaradi | — |
| Jadval, xona, guruh, mentor o'zgarishi | Faqat taklif | Filial menejeri |
| Chegirma, to'lov, xarajat, oylik | Faqat navbatni ko'rsatadi | CEO yoki moliya mas'uli |
| Shaxsiy ma'lumotni ko'rsatish | Minimal (ism yoki ID) | Vakolatli xodim |
| Xodimni yollash yoki bo'shatish | Faqat so'rovlar ro'yxati | Rahbariyat + HR |
| Ruxsat va rollarni o'zgartirish | Hech qachon | Loyiha egasi |

**Guardrail (kodda):** MCP serverda faqat `GET`, qat'iy `resource → path` allowlist, `record_id` regex bilan tekshiriladi, parolsiz login rad etiladi. Promptdagi "qilma" qoidasini model buzishi mumkin, kod esa ruxsat bermaydi.

## 12. Self-Improvement va Observability
```mermaid
flowchart LR
    E[Xato / noto'g'ri javob] --> Log[Log: trace_id, endpoint, status, qoida]
    Log --> O[CEO orkestrator tahlili]
    O --> P[Qoida yangilash taklifi]
    P --> H{Inson tasdig'i}
    H -->|ha| U[Yangi qoida versiyasi]
    H -->|yo'q| Log
    U --> CAO[CAO keyingi hisobotda tekshiradi]
```
- **Observability:** har bir qadam `trace_id` bilan logga yoziladi: qaysi agent, qaysi endpoint, qaysi status kodi, qaysi qoida ishladi.
- **Cheklov:** Self-Improving agent o'z ruxsatlarini yoki allowlist'ini **o'zi kengaytira olmaydi**. Har qanday o'zgarish inson tasdig'i bilan bo'ladi.

## 13. MCP va Skill'lar
- Har bir agent alohida Hermes profili va alohida `mars-aios` MCP jarayoniga ega. MCP serverda 3 ta tool bor: `mars_agent_profile`, `mars_agent_login`, `mars_agent_read`.
- Mavjud va tekshirilgan namuna: COO profili (`LMS-JAMOL/mirobid-hermes-docker`, `seed/profiles/mars-aios-coo`). `hermes mcp test` orqali ulandi va 3 ta tool topildi. Ruxsatsiz resurs bloklanadi.
- Skill: har bir profilda o'z rolining ish zanjiri (masalan `/mars-aios-coo`).

## 14. Baholash mezonlari bo'yicha moslik
| Mezon | Qayerda |
|---|---|
| Agentlar ro'yxati | §2, §3 |
| Vazifalar va bog'liqlik | §3, §9, §10 |
| MCP va Skill'lar | §13 |
| Qoidalar va chegaralar | §11 |
| Rollar va xavfsizlik | §4, §5, §6, §11 |
| Arxitektura chizmasi | §2, §7, §9, §10, §12 (Mermaid) |
| RBAC, ABAC, Identity, State, Memory, A2A | §4–§9 |

## 15. Cheklovlar (ochiq aytilgan)
- Rol ruxsatlari **kod bo'yicha** tekshirildi (`MARS-backend` `main`). Jonli API'da har bir rol tokeni bilan tekshiruv test akkauntlari kelgach `check_roles.py` bilan qilinadi.
- Render'dagi deploy versiyasi kod bilan 100% bir xilligi isbotlanmagan, lekin 48 ta endpoint'ning jonli javoblari kod bilan mos keldi.
- CMO uchun `admin` roli ortiqcha keng. `call_center` roli uchun login endpoint topilmadi.
- Hozir faqat COO profili Hermes'da haqiqatan qurilgan. Qolgan agentlar loyiha darajasida.

## Ilovalar
- `check_roles.py`: jonli rol tekshiruvi (faqat GET, token xotirada).
- `API-va-agentlar-rejasi-Mirobid.md`: 27.11 da topshirilgan 1-qism.
