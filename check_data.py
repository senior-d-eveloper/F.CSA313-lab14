#!/usr/bin/env python3
"""
Ажил 4: users.csv-ийн чанарын шалгалт.

Хэрэглээ:  python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо=20]

Шалгалтууд (мөрийн дугаар: толгой = 1, эхний өгөгдөл = 2):
  - баганын толгой (name,email,age,country,role)
  - мөрийн тоо (хүлээгдэх тоотой тулгана)
  - хоосон талбар (хоосон эсвэл зөвхөн зай)
  - и-мэйлийн формат
  - и-мэйлийн давхардал (том/жижиг үсэг ялгахгүй)
  - насны муж 0 < age < 120 (бүхэл тоо)
  - зохиомол домэйн: RFC 2606-ийн нөөцлөгдсөн example.com/.org/.net-ээс өөр домэйн
    бодит байгууллагынх байж болзошгүй (PII/бодит хаяг руу илгээх эрсдэл)
Асуудал олдвол exit code 1.
"""
import csv
import re
import sys
from collections import defaultdict

COLUMNS = ["name", "email", "age", "country", "role"]
RESERVED_DOMAINS = {"example.com", "example.org", "example.net"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$")


def check(path, expected_rows=20):
    problems = []
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header != COLUMNS:
            problems.append(f"Мөр 1: толгой буруу {header} (хүлээгдэх {COLUMNS})")
        rows = [(n, r) for n, r in enumerate(reader, start=2)]

    print(f"Өгөгдлийн мөрийн тоо: {len(rows)}")
    if len(rows) != expected_rows:
        problems.append(f"Мөрийн тоо {len(rows)} — хүлээгдэх {expected_rows}")

    emails = defaultdict(list)
    for n, r in rows:
        if len(r) != len(COLUMNS):
            problems.append(f"Мөр {n}: баганын тоо {len(r)} (хүлээгдэх {len(COLUMNS)})")
            continue
        rec = dict(zip(COLUMNS, r))
        for col in COLUMNS:
            if rec[col].strip() == "":
                problems.append(f"Мөр {n}: {col} хоосон")
        email = rec["email"].strip()
        if email:
            if not EMAIL_RE.match(email):
                problems.append(f"Мөр {n}: email={rec['email']!r} — формат буруу")
            elif email.lower().split("@")[1] not in RESERVED_DOMAINS:
                problems.append(f"Мөр {n}: email={email} — нөөцлөгдсөн (example.*) домэйн биш")
            emails[email.lower()].append(n)
        age = rec["age"].strip()
        if age:
            if not re.fullmatch(r"-?\d+", age):
                problems.append(f"Мөр {n}: age={age!r} — тоо биш")
            elif not 0 < int(age) < 120:
                problems.append(f"Мөр {n}: age={age} — мужаас гадуур")

    for email, lines in emails.items():
        if len(lines) > 1:
            problems.append(f"Мөр {', '.join(map(str, lines))}: {email} давхардсан")

    for p in problems:
        print("  " + p)
    print(f"Нийт асуудал: {len(problems)}" if problems else "Асуудал олдсонгүй — цэвэр.")
    return problems


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit("Хэрэглээ: python3 check_data.py users.csv [хүлээгдэх_мөрийн_тоо]")
    exp = int(sys.argv[2]) if len(sys.argv) == 3 else 20
    sys.exit(1 if check(sys.argv[1], exp) else 0)
