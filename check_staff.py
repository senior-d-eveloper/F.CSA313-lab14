#!/usr/bin/env python3
"""
Лаб 14, Ажил 5: өгөгдлийн чанарын дүрэмд суурилсан шалгалт.

Ажиллуулах:  python3 check_staff.py staff.csv units.csv
Спецификаци: DATA_DICTIONARY.md

Функц бүр [(мөрийн_дугаар, шалтгаан), ...] жагсаалт буцаана.
Шалтгаан нь богино дүрмийн код байна (жишээ: "U1" эсвэл "U1 яг ижил мөр").
Нэг мөр нэг хэмжүүрт хэд хэдэн шалтгаантай байж болно. ДҮГНЭЛТ хэсэгт мөрийг
нэг л удаа тоолно.

Зөвхөн Python стандарт сан хэрэглэхэд хангалттай (csv, re, datetime, collections).
"""
import csv
import re
import sys
from collections import Counter
from datetime import date

AS_OF = date(2026, 9, 1)


def load(path):
    """CSV-г [(мөрийн_дугаар, dict), ...] болгоно. Толгой = 1-р мөр."""
    with open(path, encoding="utf-8", newline="") as f:
        return [(n, r) for n, r in enumerate(csv.DictReader(f), start=2)]


# ------------------------------------------------------------------ Туслах
REQUIRED = ["staff_id", "lastname", "firstname", "unit_id", "unit_name",
            "job_title", "education", "email", "hire_date", "updated_at"]
OPTIONAL = ["ext_phone", "room"]
JOB_TITLES = {"Профессор", "Дэд профессор", "Ахлах багш", "Багш", "Туслах багш",
              "Мэргэжилтэн", "Ахлах мэргэжилтэн", "Нягтлан бодогч", "Номын санч",
              "Инженер", "Менежер"}
EDUCATION = {"Бакалавр", "Магистр", "Доктор"}
STALE_BEFORE = date(2024, 9, 1)          # AS_OF-оос 2 жилийн өмнө

# Толь: хоосон, зөвхөн зай, '-', '0', 'мэдээлэл байхгүй' = орлуулагч (утгагүй) утга.
# "байхгүй"-г латин 'v'-ээр ('байхгvй') буруу бичсэн хувилбарыг ч таньна.
PLACEHOLDERS = {"", "-", "0", "мэдээлэл байхгүй"}

CYR = "А-Яа-яЁёӨөҮү"
NAME_RE = re.compile(rf"^[{CYR}]+(?:[- ][{CYR}]+)*$")
STAFF_ID_RE = re.compile(r"^S\d{5}$")
EMAIL_RE = re.compile(r"^[^@\s,;]+@[^@\s,;]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\d{4}$")
ROOM_RE = re.compile(r"^\d{3}[а-яёөү]?$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def is_placeholder(value):
    v = (value or "").strip().lower().replace("v", "ү")
    return v in PLACEHOLDERS


def parse_date(value):
    """YYYY-MM-DD бол date, үгүй бол None (формат буруу эсвэл байхгүй огноо)."""
    if not DATE_RE.match(value):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


# ------------------------------------------------------------------ Uniqueness
def check_uniqueness(rows):
    """U1: бүх талбараараа өмнөх мөртэй ижил (доод мөр).
    U2: нэг staff_id өөр овог/нэртэй хүнд олгогдсон (доод мөр)."""
    found = []
    seen = set()
    first_owner = {}                      # staff_id -> (овог, нэр) анх гарсан
    for n, r in rows:
        key = tuple(r.values())
        if key in seen:
            found.append((n, "U1 яг ижил мөр"))
            seen.add(key)
            continue                      # яг хуулбар — U2-д давхар тоолохгүй
        seen.add(key)
        sid = r["staff_id"]
        person = (r["lastname"].strip(), r["firstname"].strip())
        if sid in first_owner and first_owner[sid] != person:
            found.append((n, f"U2 {sid} өөр хүнд давхар олгогдсон"))
        first_owner.setdefault(sid, person)
    return found


# ------------------------------------------------------------------ Completeness
def check_completeness(rows):
    """C1: заавал талбар хоосон/орлуулагч. C2: заавал биш талбарт орлуулагч утга
    ('-', '0', 'мэдээлэл байхгүй', зөвхөн зай). Жинхэнэ хоосон заавал биш талбар — зөрчил биш."""
    found = []
    for n, r in rows:
        for f in REQUIRED:
            if is_placeholder(r[f]):
                found.append((n, f"C1 {f} хоосон/орлуулагч {r[f]!r}"))
        for f in OPTIONAL:
            if r[f] != "" and is_placeholder(r[f]):
                found.append((n, f"C2 {f} орлуулагч утга {r[f]!r}"))
    return found


# ------------------------------------------------------------------ Validity
def check_validity(rows):
    """Утга байгаа (орлуулагч биш) үед л формат шалгана.
    V1 staff_id, V2 email формат, V3 нэг нүдэнд олон email, V4 ext_phone,
    V5 room, V6 огнооны формат/байхгүй огноо, V7 hire_date as-of-оос хойш."""
    found = []
    for n, r in rows:
        def present(f):
            return not is_placeholder(r[f])

        if present("staff_id") and not STAFF_ID_RE.match(r["staff_id"]):
            found.append((n, f"V1 staff_id {r['staff_id']!r}"))
        if present("email"):
            e = r["email"].strip()
            if e.count("@") > 1 and re.search(r"[;,\s]", e):
                found.append((n, f"V3 нэг нүдэнд олон email {r['email']!r}"))
            elif not EMAIL_RE.match(e):
                found.append((n, f"V2 email формат {r['email']!r}"))
        if r["ext_phone"] != "" and present("ext_phone") and not PHONE_RE.match(r["ext_phone"]):
            found.append((n, f"V4 ext_phone {r['ext_phone']!r}"))
        if r["room"] != "" and present("room") and not ROOM_RE.match(r["room"]):
            found.append((n, f"V5 room {r['room']!r}"))
        for f in ("hire_date", "updated_at"):
            if present(f) and parse_date(r[f]) is None:
                found.append((n, f"V6 {f} огноо буруу {r[f]!r}"))
        hd = parse_date(r["hire_date"])
        if hd is not None and hd > AS_OF:
            found.append((n, f"V7 hire_date {r['hire_date']} > as-of {AS_OF}"))
    return found


# ------------------------------------------------------------------ Consistency
def check_consistency(rows):
    """CS1 овог/нэрэнд кирилл бус тэмдэгт (латин үсэг г.м), CS2 илүү зай,
    CS3 education хяналттай жагсаалтаас гадуур, CS4 job_title жагсаалтаас гадуур."""
    found = []
    for n, r in rows:
        for f in ("lastname", "firstname"):
            v = r[f]
            if is_placeholder(v):
                continue
            if not NAME_RE.match(v.strip()):
                bad = sorted({c for c in v.strip() if not re.match(rf"[{CYR}\- ]", c)})
                found.append((n, f"CS1 {f} кирилл бус тэмдэгт {v!r} {bad}"))
            if v != v.strip() or "  " in v:
                found.append((n, f"CS2 {f} илүү зай {v!r}"))
        if not is_placeholder(r["education"]) and r["education"] not in EDUCATION:
            found.append((n, f"CS3 education {r['education']!r}"))
        if not is_placeholder(r["job_title"]) and r["job_title"] not in JOB_TITLES:
            found.append((n, f"CS4 job_title {r['job_title']!r}"))
    return found


# ------------------------------------------------------------------ Accuracy
def check_accuracy(rows, units):
    """A1 unit_id лавлахад байхгүй, A2 unit_name лавлахын нэртэй яг таарахгүй."""
    found = []
    for n, r in rows:
        uid = r["unit_id"]
        if is_placeholder(uid):
            continue
        if uid not in units:
            found.append((n, f"A1 unit_id {uid!r} лавлахад байхгүй"))
        elif not is_placeholder(r["unit_name"]) and r["unit_name"] != units[uid]:
            found.append((n, f"A2 {uid}: {r['unit_name']!r} != {units[uid]!r}"))
    return found


# ------------------------------------------------------------------ Timeliness
def check_timeliness(rows):
    """T1 updated_at < 2024-09-01 (2 жилээс илүү шинэчлэгдээгүй). Формат буруу огноо — V6."""
    found = []
    for n, r in rows:
        d = parse_date(r["updated_at"])
        if d is not None and d < STALE_BEFORE:
            found.append((n, f"T1 updated_at {r['updated_at']} хуучирсан"))
    return found


# ------------------------------------------------------------------ De-identification
def k_anonymity(rows, qi=("unit_id", "job_title", "education")):
    """Хагас таниулагч (qi) хослол нь ГАНЦХАН мөрт таарч буй (k=1) мөрийн дугаарууд."""
    counts = Counter(tuple(r[q] for q in qi) for _, r in rows)
    return [n for n, r in rows if counts[tuple(r[q] for q in qi)] == 1]


# ======================================================== өөрчлөх шаардлагагүй
DIMENSIONS = [
    ("Uniqueness", check_uniqueness), ("Completeness", check_completeness),
    ("Validity", check_validity), ("Consistency", check_consistency),
    ("Accuracy", check_accuracy), ("Timeliness", check_timeliness),
]


def run(staff_path, units_path):
    rows = load(staff_path)
    units = {r["unit_id"]: r["unit_name"] for _, r in load(units_path)}
    total, summary = len(rows), {}
    for dim, fn in DIMENSIONS:
        found = fn(rows, units) if dim == "Accuracy" else fn(rows)
        print(f"\n== {dim} ==")
        for n, why in found:
            print(f"  Мөр {n}: {why}")
        summary[dim] = len({n for n, _ in found})
    print(f"\nДҮГНЭЛТ (нийт {total} мөр)")
    print(f"{'Хэмжүүр':<14}{'Зөрчилтэй мөр':>15}{'Оноо':>9}")
    for dim, _ in DIMENSIONS:
        b = summary[dim]
        print(f"{dim:<14}{b:>15}{100 * (total - b) / total:>8.1f}%")
    print(f"\nk-anonymity (unit_id, job_title, education): ганц таарах (k=1) мөр — {len(k_anonymity(rows))}")
    return summary


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Хэрэглээ: python3 check_staff.py staff.csv units.csv")
    run(sys.argv[1], sys.argv[2])
