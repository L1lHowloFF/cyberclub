"""Модульные и интеграционные тесты процедурной реализации (unittest)."""
import unittest
from datetime import date, datetime

import club

D = datetime(2026, 12, 18)
STD = [(0, 10, 90), (10, 17, 120), (17, 24, 170)]
PKG = [("Пакет 3 часа", 3, 390), ("Пакет 5 часов", 5, 600)]


def h(hour, minute=0, day=D):
    return day.replace(hour=hour, minute=minute)


class TestConflict(unittest.TestCase):          # А1
    def setUp(self):
        self.b = [(h(10), h(12)), (h(14), h(16)), (h(18), h(20))]

    def test_t01_free_gap(self):
        self.assertFalse(club.has_conflict(self.b, h(12), h(14)))

    def test_t02_overlap_middle(self):
        self.assertTrue(club.has_conflict(self.b, h(15), h(17)))

    def test_t03_touching_borders_allowed(self):
        self.assertFalse(club.has_conflict(self.b, h(16), h(18)))

    def test_t04_cover_whole(self):
        self.assertTrue(club.has_conflict(self.b, h(9), h(21)))

    def test_t05_empty_schedule(self):
        self.assertFalse(club.has_conflict([], h(9), h(10)))

    def test_t06_invalid_interval(self):
        with self.assertRaises(ValueError):
            club.has_conflict(self.b, h(12), h(11))

    def test_t07_matches_linear(self):
        for s in range(8, 22):
            for e in range(s + 1, 23):
                self.assertEqual(club.has_conflict(self.b, h(s), h(e)),
                                 club.has_conflict_linear(self.b, h(s), h(e)), (s, e))

    def test_t08_free_seats_zone_and_repair(self):
        seats = [{"seat_id": 1, "zone": "Standard", "status": "active"},
                 {"seat_id": 2, "zone": "Standard", "status": "repair"},
                 {"seat_id": 3, "zone": "VIP", "status": "active"},
                 {"seat_id": 4, "zone": "Standard", "status": "active"}]
        free = club.find_free_seats(seats, {1: self.b}, h(15), h(16), zone="Standard")
        self.assertEqual([s["seat_id"] for s in free], [4])


class TestCost(unittest.TestCase):              # А2
    def test_t09_single_window(self):
        self.assertEqual(club.calc_session_cost(h(11), h(13), STD), 240)

    def test_t10_cross_window(self):
        self.assertEqual(club.calc_session_cost(h(16), h(19, 30), STD), 545)

    def test_t11_cross_midnight(self):
        end = datetime(2026, 12, 19, 2, 0)
        self.assertEqual(club.calc_session_cost(h(22), end, STD), 2 * 170 + 2 * 90)

    def test_t12_minutes_round_up(self):
        self.assertEqual(club.calc_session_cost(h(11), h(11, 7), STD), 14)

    def test_t13_bad_grid(self):
        with self.assertRaises(ValueError):
            club.calc_session_cost(h(11), h(12), [(0, 10, 90)])

    def test_t14_zero_length(self):
        with self.assertRaises(ValueError):
            club.calc_session_cost(h(11), h(11), STD)


class TestPlan(unittest.TestCase):              # А3
    def test_t15_zero_hours(self):
        self.assertEqual(club.best_payment_plan(0, 170, PKG), (0, []))

    def test_t16_package_better(self):
        cost, plan = club.best_payment_plan(5, 170, PKG)
        self.assertEqual((cost, plan), (600, ["Пакет 5 часов"]))

    def test_t17_mixed(self):
        self.assertEqual(club.best_payment_plan(7, 170, PKG)[0], 940)

    def test_t18_overbuy_is_cheaper(self):
        # 4 часа: 390 + 170 = 560 < 600, но пакет 5 ч за 600 не выгоднее — берём 560
        self.assertEqual(club.best_payment_plan(4, 170, PKG)[0], 560)
        # если час дорогой, выгоднее купить пакет 5 ч на 4 часа игры
        self.assertEqual(club.best_payment_plan(4, 250, PKG)[0], 600)

    def test_t19_brute_force(self):
        import itertools
        opts = [1, 3, 5]
        price = {1: 170, 3: 390, 5: 600}
        for hours in range(1, 13):
            best = min(sum(price[x] for x in combo)
                       for n in range(1, hours + 1)
                       for combo in itertools.combinations_with_replacement(opts, n)
                       if sum(combo) >= hours)
            self.assertEqual(club.best_payment_plan(hours, 170, PKG)[0], best, hours)


class TestAdjacent(unittest.TestCase):          # А4
    def test_t20_found(self):
        row = [(1, 1, True), (2, 2, False), (3, 3, True), (4, 4, True), (5, 5, True)]
        self.assertEqual(club.find_adjacent_seats(row, 3), [3, 4, 5])

    def test_t21_gap_in_positions(self):
        row = [(1, 1, True), (2, 2, True), (3, 4, True)]
        self.assertIsNone(club.find_adjacent_seats(row, 3))

    def test_t22_unsorted_input(self):
        row = [(5, 5, True), (3, 3, True), (4, 4, True)]
        self.assertEqual(club.find_adjacent_seats(row, 3), [3, 4, 5])

    def test_t23_not_enough(self):
        self.assertIsNone(club.find_adjacent_seats([(1, 1, True)], 2))


class TestAccess(unittest.TestCase):
    def test_t24_adult_night(self):
        self.assertTrue(club.check_access(date(2004, 5, 12), h(23), h(23, 59))[0])

    def test_t25_minor_night(self):
        self.assertFalse(club.check_access(date(2010, 2, 20), h(21), h(23))[0])

    def test_t26_minor_day(self):
        self.assertTrue(club.check_access(date(2010, 2, 20), h(12), h(15))[0])

    def test_t27_birthday_today(self):
        self.assertEqual(club.age_on(date(2008, 12, 18), date(2026, 12, 18)), 18)


class TestDatabase(unittest.TestCase):          # интеграционные
    def setUp(self):
        self.conn = club.connect()

    def tearDown(self):
        self.conn.close()

    def test_t28_full_visit(self):
        b = club.create_booking(self.conn, 1, 1, h(16), h(19))
        sid = club.start_session(self.conn, 1, 1, h(16), booking_id=b)
        self.assertEqual(club.finish_session(self.conn, sid, h(19, 30)), 545)
        bal = self.conn.execute("SELECT balance FROM client WHERE client_id = 1").fetchone()[0]
        self.assertEqual(bal, 1500 - 545)

    def test_t29_double_booking(self):
        club.create_booking(self.conn, 1, 1, h(16), h(19))
        with self.assertRaises(ValueError):
            club.create_booking(self.conn, 2, 1, h(18), h(20))

    def test_t30_zero_balance(self):
        with self.assertRaises(ValueError):
            club.start_session(self.conn, 4, 2, h(12))

    def test_t31_fk_constraint(self):
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("INSERT INTO booking (client_id, seat_id, start_at, end_at) "
                              "VALUES (999, 1, '2026-12-18 10:00:00', '2026-12-18 11:00:00')")

    def test_t32_check_constraint(self):
        import sqlite3
        with self.assertRaises(sqlite3.IntegrityError):
            self.conn.execute("UPDATE client SET balance = -1 WHERE client_id = 1")

    def test_t33_night_package_filter(self):
        names = [p[0] for p in club.load_packages(self.conn, 1, h(17))]
        self.assertNotIn("Ночной пакет", names)
        names = [p[0] for p in club.load_packages(self.conn, 1, h(23))]
        self.assertIn("Ночной пакет", names)

    def test_t34_seat_busy(self):
        club.start_session(self.conn, 1, 3, h(12))
        with self.assertRaises(ValueError):
            club.start_session(self.conn, 5, 3, h(12, 30))


if __name__ == "__main__":
    unittest.main(verbosity=2)
