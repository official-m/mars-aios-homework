# MARS LMS: rol ruxsatlari tekshiruvi
Sana: 2026-11-28 14:00 · Backend: https://mars-backend-uvh8.onrender.com · Faqat GET, faqat status kodlari.
200 = ruxsat bor · 403 = rol ruxsati yo'q · 401 = token qabul qilinmadi · 404 = topilmadi · 0 = tarmoq xatosi

| Agent | Endpoint | ceo | bm | finance | admin |
|---|---|---|---|---|---|
| CEO | `GET /reports-v2/ceo` | 200 | 403 | 403 | 403 |
| CEO | `GET /stats/overview` | 200 | 403 | 403 | 200 |
| CEO | `GET /stats/trends/monthly` | 200 | 403 | 403 | 200 |
| CEO | `GET /ceo/stats` | 200 | 403 | 403 | 403 |
| CEO | `GET /branch-manager/inbox/requests` | 200 | 403 | 403 | 403 |
| CEO | `GET /branch-manager/inbox/expenses` | 200 | 403 | 403 | 403 |
| CEO | `GET /payments/stats/monthly-revenue` | 200 | 403 | 403 | 200 |
| CEO | `GET /dashboard/debtors` | 200 | 200 | 403 | 200 |
| COO/Schedule | `GET /branch-manager/schedule/conflicts` | 403 | 200 | 403 | 403 |
| COO/Schedule | `GET /branch-manager/rooms/availability` | 403 | 400 | 403 | 403 |
| COO/Resource | `GET /mentors` | 200 | 200 | 403 | 200 |
| COO/Resource | `GET /groups` | 200 | 200 | 200 | 200 |
| COO/Resource | `GET /groups/stats/overview` | 200 | 200 | 403 | 200 |
| COO/Resource | `GET /dashboard/groups/incomplete` | 200 | 200 | 403 | 200 |
| COO/Reception | `GET /branch-manager/requests` | 403 | 200 | 403 | 403 |
| COO/Reception | `GET /branch-manager/issues` | 403 | 200 | 403 | 403 |
| COO/Reception | `GET /branch-manager/reception/tasks` | 403 | 200 | 403 | 403 |
| COO/Operations | `GET /branch-manager/overview` | 403 | 200 | 403 | 403 |
| COO/Operations | `GET /branch-manager/alerts` | 403 | 200 | 403 | 403 |
| COO/Operations | `GET /branch-manager/activity` | 403 | 200 | 403 | 403 |
| COO/Operations | `GET /branch-manager/finance/discount-requests` | 403 | 200 | 403 | 403 |
| CFO | `GET /finance/overview` | 200 | 403 | 200 | 403 |
| CFO | `GET /payments/stats/overview` | 200 | 200 | 200 | 200 |
| CFO | `GET /expenses` | 200 | 403 | 200 | 200 |
| CFO | `GET /cash/balance` | 400 | 403 | 400 | 200 |
| CFO | `GET /reports-v2/finance` | 200 | 403 | 200 | 403 |
| CFO | `GET /mentor-rates` | 200 | 403 | 200 | 403 |
| CTO | `GET /api/health` | 200 | 200 | 200 | 200 |
| CTO | `GET /meta/entities` | 200 | 403 | 403 | 200 |
| CTO | `GET /audit` | 200 | 403 | 403 | 200 |
| CMO | `GET /leads` | 200 | 200 | 403 | 200 |
| CMO | `GET /leads/stats/funnel` | 200 | 200 | 403 | 200 |
| CMO | `GET /referrals` | 200 | 403 | 403 | 200 |
| CMO | `GET /sms/history` | 200 | 200 | 403 | 200 |
| CMO | `GET /surveys` | 200 | 403 | 403 | 200 |
| HR | `GET /branch-manager/employees` | 403 | 200 | 403 | 403 |
| HR | `GET /branch-manager/employees/hiring-requests` | 403 | 200 | 403 | 403 |
| HR | `GET /payroll` | 400 | 403 | 403 | 200 |
| HR | `GET /mentors` | 200 | 200 | 403 | 200 |
| Academic | `GET /courses` | 200 | 200 | 200 | 200 |
| Academic | `GET /curriculum/modules` | 200 | 200 | 200 | 200 |
| Academic | `GET /dashboard/groups/enrollment` | 200 | 200 | 403 | 200 |
| Academic | `GET /quizzes/analytics` | 200 | 403 | 403 | 200 |
| Academic | `GET /students/report/stats` | 200 | 200 | 403 | 200 |
| CAO | `GET /stats/attendance` | 200 | 403 | 403 | 200 |
| CAO | `GET /stats/homework` | 200 | 403 | 403 | 200 |
| CAO | `GET /attendance/stats` | 200 | 200 | 403 | 200 |
| CAO | `GET /homework` | 200 | 403 | 403 | 200 |
| CAO | `GET /students/report/stats` | 200 | 200 | 403 | 200 |
| CAO | `GET /quizzes/analytics` | 200 | 403 | 403 | 200 |
