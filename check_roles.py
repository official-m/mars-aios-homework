"""MARS LMS: rol ruxsatlarini tekshirish (faqat GET, faqat status kodlari).

Ishga tushirish:  python check_roles.py
- Har bir rol uchun login (telefon yoki email) va parol so'raladi. Parol ekranda ko'rinmaydi.
- Bo'sh qoldirilgan rol o'tkazib yuboriladi.
- Token faqat shu jarayon xotirasida turadi: faylga ham, ekranga ham chiqmaydi.
- Natija: check_roles_natija.md (faqat status kodlari, shaxsiy ma'lumotsiz).
"""

from __future__ import annotations

import getpass
import json
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

BASE = "https://mars-backend-uvh8.onrender.com"
TIMEOUT = 90

ROLES = {  # rol -> login endpoint
    "ceo": "/ceo/login",
    "bm": "/bm/login",
    "finance": "/finance/login",
    "admin": "/admins/login",
    "academic_manager": "/role-auth/login",
}
ROLE_FIELD = {"/role-auth/login"}  # bu login body'da {"role": ...} ham talab qiladi

PLAN = {  # agent -> rejadagi GET endpoint'lar
    "CEO": ["/reports-v2/ceo", "/stats/overview", "/stats/trends/monthly", "/ceo/stats",
            "/branch-manager/inbox/requests", "/branch-manager/inbox/expenses",
            "/payments/stats/monthly-revenue", "/dashboard/debtors", "/payroll"],
    "COO/Schedule": ["/branch-manager/schedule/conflicts", "/branch-manager/rooms/availability"],
    "COO/Resource": ["/mentors", "/groups", "/groups/stats/overview", "/dashboard/groups/incomplete"],
    "COO/Reception": ["/branch-manager/requests", "/branch-manager/issues", "/branch-manager/reception/tasks"],
    "COO/Operations": ["/branch-manager/overview", "/branch-manager/alerts", "/branch-manager/activity",
                       "/branch-manager/finance/discount-requests"],
    "CFO": ["/finance/overview", "/payments/stats/overview", "/expenses", "/cash/balance",
            "/reports-v2/finance", "/mentor-rates"],
    "CTO": ["/api/health", "/meta/entities", "/audit"],
    "CMO": ["/leads", "/leads/stats/funnel", "/referrals", "/sms/history", "/surveys"],
    "HR": ["/branch-manager/employees", "/branch-manager/employees/hiring-requests", "/mentors"],
    "Academic Manager": ["/role-panels/academic-manager/overview", "/mentor-requests", "/quizzes/analytics",
                         "/students/report/stats", "/dashboard/groups/enrollment", "/courses",
                         "/curriculum/modules"],
    "CAO": ["/stats/attendance", "/stats/homework", "/attendance/stats", "/homework",
            "/students/report/stats", "/quizzes/analytics"],
}


def request(method: str, path: str, body: dict | None = None, token: str | None = None) -> tuple[int, dict]:
    headers = {"Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            raw = r.read()
            code = r.status
    except urllib.error.HTTPError as e:
        raw, code = e.read(), e.code
    except Exception:  # tarmoq xatosi
        return 0, {}
    try:
        return code, json.loads(raw or b"{}")
    except ValueError:
        return code, {}


def find_token(payload: object) -> str | None:
    if isinstance(payload, dict):
        for key in ("token", "accessToken", "access_token"):
            if isinstance(payload.get(key), str) and payload[key]:
                return payload[key]
        for value in payload.values():
            found = find_token(value)
            if found:
                return found
    return None


def login(role: str, path: str) -> str | None:
    ident = input(f"\n[{role}] telefon yoki email (bo'sh = o'tkazib yuborish): ").strip()
    if not ident:
        return None
    password = getpass.getpass(f"[{role}] parol (ko'rinmaydi): ")
    fields = ["email"] if "@" in ident else ["phone", "email"]
    for field in fields:
        body = {field: ident, "password": password}
        if path in ROLE_FIELD:
            body["role"] = role
        code, payload = request("POST", path, body)
        token = find_token(payload)
        if token:
            print(f"[{role}] login OK ({path}, {field})")
            return token
    print(f"[{role}] login muvaffaqiyatsiz (oxirgi status {code}). Bu rol o'tkazib yuboriladi.")
    return None


def main() -> None:
    print("MARS LMS rol ruxsatlari tekshiruvi. Render uxlab yotgan bo'lsa, birinchi so'rov ~1 daqiqa oladi.")
    tokens = {role: login(role, path) for role, path in ROLES.items()}
    active = [r for r, t in tokens.items() if t]
    if not active:
        print("Hech bir rol bilan login bo'lmadi. Tugatildi.")
        return
    rows = []
    for agent, paths in PLAN.items():
        for path in paths:
            codes = {}
            for role in active:
                codes[role], _ = request("GET", path, token=tokens[role])
            rows.append((agent, path, codes))
            print(f"{agent:15} GET {path:45} " + "  ".join(f"{r}={c}" for r, c in codes.items()))
    tokens.clear()

    out = Path(__file__).with_name("check_roles_natija.md")
    lines = [
        "# MARS LMS: rol ruxsatlari tekshiruvi",
        f"Sana: {datetime.now():%Y-%m-%d %H:%M} · Backend: {BASE} · Faqat GET, faqat status kodlari.",
        "200 = ruxsat bor · 403 = rol ruxsati yo'q · 401 = token qabul qilinmadi · 404 = topilmadi · 0 = tarmoq xatosi",
        "",
        "| Agent | Endpoint | " + " | ".join(active) + " |",
        "|---|---|" + "---|" * len(active),
    ]
    for agent, path, codes in rows:
        lines.append(f"| {agent} | `GET {path}` | " + " | ".join(str(codes[r]) for r in active) + " |")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nNatija saqlandi: {out}")


if __name__ == "__main__":
    main()
