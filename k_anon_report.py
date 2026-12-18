#!/usr/bin/env python3
"""Ажил 5в: k-anonymity тайлан — ерөнхийлөлтийн өмнө ба дараа.
Хэрэглээ: python3 k_anon_report.py staff.csv units.csv"""
import sys
from collections import Counter

from check_staff import k_anonymity, load


def k1_rows(rows, key):
    cnt = Counter(key(r) for _, r in rows)
    return [n for n, r in rows if cnt[key(r)] == 1]


if __name__ == "__main__":
    rows = load(sys.argv[1])
    utype = {r["unit_id"]: r["type"] for _, r in load(sys.argv[2])}
    k = k_anonymity(rows)
    print(f"(unit_id, job_title, education) k=1 мөр: {len(k)}")
    print("Мөрүүд:", ", ".join(map(str, k)))
    g1 = k1_rows(rows, lambda r: (utype.get(r["unit_id"]), r["job_title"], r["education"]))
    print(f"(unit type academic/admin, job_title, education) k=1 мөр: {len(g1)} — {g1}")
    g2 = k1_rows(rows, lambda r: (r["unit_id"], r["education"]))
    print(f"(unit_id, education) — job_title хассан, k=1 мөр: {len(g2)} — {g2}")
