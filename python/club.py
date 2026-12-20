"""Процедурная реализация алгоритмов ИС «Киберклуб».

Модуль содержит функции без собственных классов предметной области:
данные передаются в виде кортежей, словарей и списков, а состояние
хранится в базе данных SQLite (db/schema.sql).

Алгоритмы:
  А1 has_conflict / find_free_seats  — проверка пересечения брони, поиск свободных мест;
  А2 calc_session_cost               — расчёт стоимости сеанса по тарифным окнам;
  А3 best_payment_plan               — оптимальная комбинация пакетов (динамическое программирование);
  А4 find_adjacent_seats             — поиск k соседних свободных мест для команды.
"""
from __future__ import annotations

import bisect
import math
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCHEMA = ROOT / "db" / "schema.sql"
SEED = ROOT / "db" / "seed.sql"

ADULT_AGE = 18
CURFEW_START, CURFEW_END = 22, 6        # ночное время для несовершеннолетних
MIN_AGE = 7                             # минимальный возраст гостя


# --------------------------------------------------------------------------
# А1. Проверка пересечения бронирований и поиск свободных мест
# --------------------------------------------------------------------------
def intervals_overlap(a_start, a_end, b_start, b_end) -> bool:
    """Полуинтервалы [a_start; a_end) и [b_start; b_end) пересекаются."""
    return a_start < b_end and b_start < a_end


def has_conflict(bookings: list[tuple], start, end) -> bool:
    """Проверить, пересекается ли интервал [start; end) с бронями места.

    bookings — список непересекающихся интервалов (start, end),
    отсортированный по началу. Сложность O(log n).
    """
    if not end > start:
        raise ValueError("Окончание брони должно быть позже начала")
    # первая бронь, начинающаяся не раньше end (двоичный поиск по началу)
    i = bisect.bisect_left(bookings, end, key=lambda b: b[0])
    # пересечься может только предыдущая бронь: все более ранние заканчиваются ещё раньше
    return i > 0 and bookings[i - 1][1] > start


def has_conflict_linear(bookings: list[tuple], start, end) -> bool:
    """Наивный вариант А1 для сравнения: полный перебор, O(n)."""
    return any(intervals_overlap(b[0], b[1], start, end) for b in bookings)


def find_free_seats(seats: list[dict], bookings_by_seat: dict, start, end,
                    zone: str | None = None) -> list[dict]:
    """Вернуть исправные места (заданной зоны), свободные на [start; end).

    Сложность O(S · log B), S — число мест, B — максимум броней на место.
    """
    result = []
    for seat in seats:
        if seat["status"] != "active" or (zone and seat["zone"] != zone):
            continue
        if not has_conflict(bookings_by_seat.get(seat["seat_id"], []), start, end):
            result.append(seat)
    return result


# --------------------------------------------------------------------------
# А2. Расчёт стоимости сеанса по тарифным окнам
# --------------------------------------------------------------------------
def window_for_hour(windows: list[tuple], hour: int) -> tuple:
    """Найти тарифное окно (start_hour, end_hour, price), содержащее час."""
    for w in windows:
        if w[0] <= hour < w[1]:
            return w
    raise ValueError(f"Тарифная сетка не покрывает час {hour}")


def calc_session_cost(start: datetime, end: datetime, windows: list[tuple]) -> int:
    """Стоимость сеанса [start; end) в рублях с поминутной тарификацией.

    Интервал делится на отрезки по границам тарифных окон; стоимость отрезка
    равна minutes · price / 60. Итог округляется вверх до рубля.
    Сложность O(k · w), k — число пересечённых границ окон, w — число окон.
    """
    if end <= start:
        raise ValueError("Окончание сеанса должно быть позже начала")
    total = 0.0
    t = start
    while t < end:
        _, w_end, price = window_for_hour(windows, t.hour)
        boundary = t.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(hours=w_end)
        seg_end = min(end, boundary)
        minutes = (seg_end - t).total_seconds() / 60
        total += minutes * price / 60
        t = seg_end
    return math.ceil(round(total, 6))


# --------------------------------------------------------------------------
# А3. Оптимальная комбинация пакетов (динамическое программирование)
# --------------------------------------------------------------------------
def best_payment_plan(hours: int, hourly_price: int,
                      packages: list[tuple[str, int, int]]) -> tuple[int, list[str]]:
    """Минимальная стоимость покрытия не менее hours часов.

    packages — список (название, часов, цена); почасовая оплата — пакет на 1 час.
    dp[t] = min(dp[max(0, t - h_i)] + p_i). Сложность O(H · m), память O(H).
    """
    if hours < 0:
        raise ValueError("Число часов не может быть отрицательным")
    options = [("Почасовая оплата", 1, hourly_price)] + list(packages)
    dp = [0] + [math.inf] * hours
    choice = [-1] * (hours + 1)
    for t in range(1, hours + 1):
        for j, (_, h, p) in enumerate(options):
            cand = dp[max(0, t - h)] + p
            if cand < dp[t]:
                dp[t], choice[t] = cand, j
    plan, t = [], hours
    while t > 0:
        name, h, _ = options[choice[t]]
        plan.append(name)
        t = max(0, t - h)
    return int(dp[hours]), plan


# --------------------------------------------------------------------------
# А4. Поиск k соседних свободных мест в ряду (для команды)
# --------------------------------------------------------------------------
def find_adjacent_seats(row: list[tuple[int, int, bool]], k: int) -> list[int] | None:
    """Найти первый блок из k подряд стоящих свободных мест.

    row — список (seat_id, position, is_free). Однопроходный алгоритм
    «скользящего окна» после сортировки по позиции: O(n log n), если ряд
    не отсортирован, и O(n) для отсортированного ряда.
    """
    if k <= 0:
        raise ValueError("k должно быть положительным")
    row = sorted(row, key=lambda s: s[1])
    block: list[int] = []
    prev_pos = None
    for seat_id, pos, free in row:
        if free and (prev_pos is not None and pos == prev_pos + 1 and block):
            block.append(seat_id)
        elif free:
            block = [seat_id]
        else:
            block = []
        prev_pos = pos
        if len(block) == k:
            return block
    return None


# --------------------------------------------------------------------------
# Правила допуска гостя
# --------------------------------------------------------------------------
def age_on(birth: date, day: date) -> int:
    """Полных лет на дату day."""
    return day.year - birth.year - ((day.month, day.day) < (birth.month, birth.day))


def check_access(birth: date, start: datetime, end: datetime) -> tuple[bool, str]:
    """Проверить, можно ли допустить гостя на интервал [start; end)."""
    age = age_on(birth, start.date())
    if age < MIN_AGE:
        return False, f"Гостю {age} лет: минимальный возраст {MIN_AGE}"
    if age >= ADULT_AGE:
        return True, "Допуск разрешён"
    t = start
    while t < end:
        if t.hour >= CURFEW_START or t.hour < CURFEW_END:
            return False, "Несовершеннолетний гость не допускается в ночное время без родителей"
        t += timedelta(minutes=30)
    return True, "Допуск разрешён (несовершеннолетний, дневное время)"


# --------------------------------------------------------------------------
# Работа с базой данных
# --------------------------------------------------------------------------
def connect(path: str | Path = ":memory:", seed: bool = True) -> sqlite3.Connection:
    """Открыть БД, создать схему и при необходимости заполнить тестовыми данными."""
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA.read_text(encoding="utf-8"))
    if seed and conn.execute("SELECT COUNT(*) FROM zone").fetchone()[0] == 0:
        conn.executescript(SEED.read_text(encoding="utf-8"))
    return conn


def fmt(t: datetime) -> str:
    """Дата-время в строку формата БД."""
    return t.strftime("%Y-%m-%d %H:%M:%S")


def parse(s: str) -> datetime:
    """Строка формата БД в дату-время."""
    return datetime.strptime(s, "%Y-%m-%d %H:%M:%S")


def load_windows(conn, zone_id: int) -> list[tuple]:
    """Тарифные окна зоны, упорядоченные по началу."""
    rows = conn.execute("SELECT start_hour, end_hour, price_per_hour FROM tariff_window "
                        "WHERE zone_id = ? ORDER BY start_hour", (zone_id,)).fetchall()
    return [tuple(r) for r in rows]


NIGHT_PACKAGE_HOURS = (22, 2)           # ночной пакет можно начать с 22:00 до 02:00


def is_night_start(start: datetime) -> bool:
    """Начинается ли сеанс в интервал продажи ночного пакета."""
    return start.hour >= NIGHT_PACKAGE_HOURS[0] or start.hour < NIGHT_PACKAGE_HOURS[1]


def load_packages(conn, zone_id: int, start: datetime | None = None) -> list[tuple]:
    """Пакеты зоны, применимые к сеансу с началом start (ночные — только ночью)."""
    rows = conn.execute("SELECT name, hours, price, night_only FROM package WHERE zone_id = ?",
                        (zone_id,)).fetchall()
    night = start is not None and is_night_start(start)
    return [(r["name"], r["hours"], r["price"]) for r in rows if not r["night_only"] or night]


def seat_bookings(conn, seat_id: int) -> list[tuple]:
    """Активные брони места, отсортированные по началу."""
    rows = conn.execute("SELECT start_at, end_at FROM booking WHERE seat_id = ? "
                        "AND status = 'active' ORDER BY start_at", (seat_id,)).fetchall()
    return [(parse(a), parse(b)) for a, b in rows]


def create_booking(conn, client_id: int, seat_id: int, start: datetime, end: datetime) -> int:
    """Оформить бронь после проверки допуска и пересечений (А1)."""
    client = conn.execute("SELECT birth_date FROM client WHERE client_id = ?",
                          (client_id,)).fetchone()
    if client is None:
        raise LookupError("Гость не найден")
    ok, reason = check_access(date.fromisoformat(client["birth_date"]), start, end)
    if not ok:
        raise PermissionError(reason)
    seat = conn.execute("SELECT status FROM seat WHERE seat_id = ?", (seat_id,)).fetchone()
    if seat is None or seat["status"] != "active":
        raise LookupError("Место недоступно")
    if has_conflict(seat_bookings(conn, seat_id), start, end):
        raise ValueError("Место уже забронировано на это время")
    cur = conn.execute("INSERT INTO booking (client_id, seat_id, start_at, end_at) "
                       "VALUES (?, ?, ?, ?)", (client_id, seat_id, fmt(start), fmt(end)))
    conn.commit()
    return cur.lastrowid


def top_up(conn, client_id: int, amount: int, method: str = "card") -> int:
    """Пополнить баланс гостя и зарегистрировать платёж."""
    if amount <= 0:
        raise ValueError("Сумма пополнения должна быть положительной")
    conn.execute("UPDATE client SET balance = balance + ? WHERE client_id = ?", (amount, client_id))
    conn.execute("INSERT INTO payment (client_id, amount, kind, method) VALUES (?, ?, 'top_up', ?)",
                 (client_id, amount, method))
    conn.commit()
    return conn.execute("SELECT balance FROM client WHERE client_id = ?",
                        (client_id,)).fetchone()[0]


def start_session(conn, client_id: int, seat_id: int, started: datetime, *,
                  booking_id: int | None = None, employee_id: int | None = 1) -> int:
    """Открыть сеанс на месте, если оно свободно и баланс положителен."""
    busy = conn.execute("SELECT 1 FROM game_session WHERE seat_id = ? AND status = 'open'",
                        (seat_id,)).fetchone()
    if busy:
        raise ValueError("На месте уже идёт сеанс")
    balance = conn.execute("SELECT balance FROM client WHERE client_id = ?",
                           (client_id,)).fetchone()[0]
    if balance <= 0:
        raise ValueError("Недостаточно средств на балансе")
    cur = conn.execute("INSERT INTO game_session (client_id, seat_id, booking_id, employee_id, "
                       "started_at) VALUES (?, ?, ?, ?, ?)",
                       (client_id, seat_id, booking_id, employee_id, fmt(started)))
    if booking_id:
        conn.execute("UPDATE booking SET status = 'used' WHERE booking_id = ?", (booking_id,))
    conn.commit()
    return cur.lastrowid


def finish_session(conn, session_id: int, finished: datetime) -> int:
    """Закрыть сеанс: рассчитать стоимость (А2) и списать её с баланса."""
    s = conn.execute("SELECT gs.client_id, gs.started_at, gs.status, st.zone_id "
                     "FROM game_session gs JOIN seat st ON st.seat_id = gs.seat_id "
                     "WHERE gs.session_id = ?", (session_id,)).fetchone()
    if s is None or s["status"] != "open":
        raise ValueError("Открытый сеанс не найден")
    cost = calc_session_cost(parse(s["started_at"]), finished, load_windows(conn, s["zone_id"]))
    balance = conn.execute("SELECT balance FROM client WHERE client_id = ?",
                           (s["client_id"],)).fetchone()[0]
    charged = min(cost, balance)               # остаток долга фиксирует администратор
    conn.execute("UPDATE game_session SET finished_at = ?, cost = ?, status = 'closed' "
                 "WHERE session_id = ?", (fmt(finished), cost, session_id))
    conn.execute("UPDATE client SET balance = balance - ? WHERE client_id = ?",
                 (charged, s["client_id"]))
    if charged > 0:
        conn.execute("INSERT INTO payment (client_id, session_id, amount, kind, method) "
                     "VALUES (?, ?, ?, 'charge', 'balance')", (s["client_id"], session_id, charged))
    conn.commit()
    return cost


def demo() -> None:
    """Демонстрационный сценарий обслуживания гостей."""
    conn = connect()
    day = datetime(2026, 12, 18)
    print("Тарифы Standard:", load_windows(conn, 1))
    b = create_booking(conn, 1, 1, day.replace(hour=16), day.replace(hour=19))
    print("Бронь №", b, "оформлена на S-01 16:00–19:00")
    try:
        create_booking(conn, 2, 1, day.replace(hour=18), day.replace(hour=20))
    except ValueError as e:
        print("Отказ:", e)
    try:
        create_booking(conn, 3, 2, day.replace(hour=21), day.replace(hour=23))
    except PermissionError as e:
        print("Отказ:", e)
    sid = start_session(conn, 1, 1, day.replace(hour=16), booking_id=b)
    cost = finish_session(conn, sid, day.replace(hour=19, minute=30))
    print("Сеанс", sid, "закрыт, стоимость", cost, "руб.")
    print("План оплаты 7 ч (Standard, начало 17:00):",
          best_payment_plan(7, 170, load_packages(conn, 1, day.replace(hour=17))))
    print("План оплаты 7 ч (Standard, начало 23:00):",
          best_payment_plan(7, 90, load_packages(conn, 1, day.replace(hour=23))))
    row = [(1, 1, True), (2, 2, False), (3, 3, True), (4, 4, True), (5, 5, True), (6, 6, True)]
    print("3 места рядом:", find_adjacent_seats(row, 3))
    for r in conn.execute("SELECT * FROM v_seat_load"):
        print(dict(r))


if __name__ == "__main__":
    demo()
