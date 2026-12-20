"""Экспериментальная оценка вычислительной сложности алгоритмов А1–А4."""
import json
import random
import timeit
from datetime import datetime, timedelta

import club

random.seed(42)
BASE = datetime(2026, 1, 1)


def bookings(n):
    return [(BASE + timedelta(hours=2 * i), BASE + timedelta(hours=2 * i + 1)) for i in range(n)]


def run():
    res = {"A1_bisect": [], "A1_linear": [], "A2": [], "A3": [], "A4": []}
    for n in (1_000, 5_000, 10_000, 50_000, 100_000):
        b = bookings(n)
        s, e = BASE + timedelta(hours=2 * n - 1), BASE + timedelta(hours=2 * n)  # худший случай
        t1 = min(timeit.repeat(lambda: club.has_conflict(b, s, e), number=200, repeat=3)) / 200
        t2 = min(timeit.repeat(lambda: club.has_conflict_linear(b, s, e), number=5, repeat=3)) / 5
        res["A1_bisect"].append((n, t1 * 1e6))
        res["A1_linear"].append((n, t2 * 1e6))
        row = [(i, i + 1, random.random() > 0.1) for i in range(n)]
        t4 = min(timeit.repeat(lambda: club.find_adjacent_seats(row, n + 1), number=3, repeat=3)) / 3
        res["A4"].append((n, t4 * 1e6))
    std = [(0, 10, 90), (10, 17, 120), (17, 24, 170)]
    for days in (1, 5, 10, 50, 100):
        t3 = min(timeit.repeat(lambda: club.calc_session_cost(BASE, BASE + timedelta(days=days), std),
                               number=20, repeat=3)) / 20
        res["A2"].append((days * 3, t3 * 1e6))           # число пересечённых окон k
    pkg = [("3", 3, 390), ("5", 5, 600), ("8", 8, 650)]
    for hours in (100, 500, 1_000, 5_000, 10_000):
        t5 = min(timeit.repeat(lambda: club.best_payment_plan(hours, 170, pkg), number=3, repeat=3)) / 3
        res["A3"].append((hours, t5 * 1e6))
    return res


if __name__ == "__main__":
    r = run()
    with open("bench.json", "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=1)
    for k, v in r.items():
        print(k, [(n, round(t, 2)) for n, t in v])
