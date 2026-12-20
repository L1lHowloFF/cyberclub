"""BPMN-модель, ER-модели, UML-диаграмма классов и графики для отчёта."""
import json

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from draw import (canvas, save, text, line, b_task, b_event, b_gateway, b_data, entity, LW)

IMG = "img/"


# ---------------------------------------------------------------------------
# BPMN 2.0: «Обслуживание гостя компьютерного клуба»
# ---------------------------------------------------------------------------
def bpmn():
    W, H = 31.6, 10.0
    fig, ax = canvas(W, H, 0.7)
    lanes = [("Гость", 6.5, 9.7), ("Администратор", 3.5, 6.5), ("ИС клуба", 0.0, 3.5)]
    ax.add_patch(Rectangle((0, 0), W, 9.7, fc="none", ec="black", lw=1.6))
    ax.plot([0.6, 0.6], [0, 9.7], color="black", lw=1.2)
    text(ax, 0.3, 4.85, "Компьютерный клуб «CyberArena»", 11, rotation=90, fontweight="bold")
    for name, y0, y1 in lanes:
        ax.add_patch(Rectangle((0.6, y0), W - 0.6, y1 - y0, fc="none", ec="black", lw=1.0))
        ax.plot([1.2, 1.2], [y0, y1], color="black", lw=1.0)
        text(ax, 0.9, (y0 + y1) / 2, name, 10.5, rotation=90)
    G, A, S = 8.1, 5.0, 2.3

    b_event(ax, 2.1, G, "start", "Гость\nпришёл")
    b_task(ax, 3.9, G, "Выбрать зону,\nвремя и место")
    b_task(ax, 6.6, A, "Проверить документ\nи возраст гостя")
    b_gateway(ax, 8.6, A, "Допуск?")
    b_event(ax, 8.6, 4.05, "end")
    text(ax, 7.4, 4.05, "Отказ в\nобслуживании", 9.5)
    b_task(ax, 11.2, S, "Найти свободные\nместа (А1, А4)", system=True)
    b_data(ax, 11.2, 0.95, "Брони")
    b_gateway(ax, 13.6, S, None)
    text(ax, 13.6, S - 0.75, "Место есть?", 9.5)
    b_task(ax, 13.6, G, "Выбрать другое\nвремя или зону")
    b_task(ax, 15.9, A, "Оформить бронь\nи посадку гостя")
    b_task(ax, 18.1, G, "Пополнить баланс\n(наличные, карта,\nСБП)", h=1.1)
    b_task(ax, 20.3, S, "Открыть сеанс,\nзапустить учёт\nвремени", system=True, h=1.1)
    b_data(ax, 21.8, 0.95, "Сеанс")
    b_task(ax, 22.5, G, "Играть")
    b_gateway(ax, 24.5, G, None)
    text(ax, 24.5, G - 0.75, "Продлить?", 9.5)
    b_task(ax, 26.6, S, "Рассчитать стоимость\n(А2, А3), списать\nс баланса", system=True, h=1.1)
    b_data(ax, 28.1, 0.95, "Платёж")
    b_task(ax, 28.8, A, "Подготовить место\nк следующему\nгостю", h=1.1)
    b_event(ax, 30.8, A, "end", "Гость\nобслужен")

    line(ax, [(2.38, G), (2.7, G)])
    line(ax, [(5.1, G), (6.6, G), (6.6, A + 0.5)])
    line(ax, [(7.8, A), (8.2, A)])
    line(ax, [(8.6, A - 0.4), (8.6, 4.33)], label="нет", lpos=(8.95, 4.7))
    line(ax, [(9.0, A), (9.5, A), (9.5, S), (10.0, S)], label="да", lpos=(9.35, A + 0.25))
    line(ax, [(12.4, S), (13.2, S)])
    line(ax, [(13.6, S + 0.4), (13.6, G - 0.5)], label="нет", lpos=(13.95, 3.0))
    line(ax, [(12.4, G), (11.2, G), (11.2, S + 0.5)])
    line(ax, [(14.0, S), (15.9, S), (15.9, A - 0.5)], label="да", lpos=(14.5, S + 0.25))
    line(ax, [(17.1, A), (18.1, A), (18.1, G - 0.55)])
    line(ax, [(19.3, G), (20.3, G), (20.3, S + 0.55)])
    line(ax, [(21.5, S), (22.5, S), (22.5, G - 0.5)])
    line(ax, [(23.7, G), (24.1, G)])
    line(ax, [(24.5, G + 0.4), (24.5, 9.35), (18.1, 9.35), (18.1, G + 0.55)], label="да",
         lpos=(24.85, 8.85))
    line(ax, [(24.9, G), (26.6, G), (26.6, S + 0.55)], label="нет", lpos=(25.4, G + 0.25))
    line(ax, [(27.8, S), (28.8, S), (28.8, A - 0.55)])
    line(ax, [(30.0, A), (30.52, A)])
    for x0, x1 in ((11.2, 11.2), (21.0, 21.8), (27.3, 28.1)):
        line(ax, [(x0, S - 0.5 if x0 == 11.2 else S - 0.55), (x1, 1.28)], arrow=False, dashed=True,
             lw=0.9)
    ax.set_ylim(-0.1, 9.8)
    save(fig, IMG + "bpmn.png", dpi=220)


# ---------------------------------------------------------------------------
# ER-модели (логическая и физическая)
# ---------------------------------------------------------------------------
C = [0.3, 5.5, 10.7, 15.9, 21.1]
EW = 4.4


def rel(ax, pts, a="1", b="М", fs=9.5):
    line(ax, pts, arrow=False, lw=1.0)
    (x0, y0), (x1, y1) = pts[0], pts[1]
    (x2, y2), (x3, y3) = pts[-2], pts[-1]

    def off(xa, ya, xb, yb):
        if abs(xa - xb) > abs(ya - yb):
            return (xa + (0.2 if xb > xa else -0.2), ya + 0.18)
        return (xa + 0.18, ya + (0.2 if yb > ya else -0.2))
    text(ax, *off(x0, y0, x1, y1), a, fs, fontweight="bold")
    text(ax, *off(x3, y3, x2, y2), b, fs, fontweight="bold")


LOGICAL = {
    "Зона": (0, 17.0, ["# Код зоны", "Название", "Описание"]),
    "Игровое место": (1, 17.0, ["# Код места", "* Код зоны (FK)", "Номер места", "Ряд", "Позиция",
                                "Конфигурация ПК", "Состояние"]),
    "Бронирование": (2, 17.0, ["# Код брони", "* Код гостя (FK)", "* Код места (FK)", "Начало",
                               "Окончание", "Статус", "Дата создания"]),
    "Гость": (3, 17.0, ["# Код гостя", "Фамилия", "Имя", "Никнейм", "Телефон", "Дата рождения",
                        "Баланс", "Согласие на обработку ПД", "Дата регистрации"]),
    "Команда": (4, 17.0, ["# Код команды", "Название", "* Код капитана (FK)"]),
    "Тарифное окно": (0, 11.3, ["# Код окна", "* Код зоны (FK)", "Название", "Час начала",
                                "Час окончания", "Цена за час"]),
    "Игровой сеанс": (1, 11.3, ["# Код сеанса", "* Код гостя (FK)", "* Код места (FK)",
                                "Код брони (FK)", "Код сотрудника (FK)", "Начало", "Окончание",
                                "Стоимость", "Статус"]),
    "Платёж": (2, 11.3, ["# Код платежа", "* Код гостя (FK)", "Код сеанса (FK)", "Сумма",
                         "Вид операции", "Способ оплаты", "Дата и время"]),
    "Состав команды": (3, 11.3, ["# * Код команды (FK)", "# * Код гостя (FK)"]),
    "Участие в турнире": (4, 11.3, ["# * Код турнира (FK)", "# * Код команды (FK)", "Посев"]),
    "Пакет времени": (0, 6.4, ["# Код пакета", "* Код зоны (FK)", "Название", "Часов", "Цена",
                               "Только ночью"]),
    "Сотрудник": (1, 6.4, ["# Код сотрудника", "ФИО", "Должность"]),
    "Турнир": (4, 6.4, ["# Код турнира", "Название", "Дисциплина", "Дата начала",
                        "Размер команды", "Взнос", "Призовой фонд", "Статус"]),
}

PHYSICAL = {
    "zone": (0, 17.0, ["PK zone_id INTEGER", "name TEXT UQ NN", "description TEXT"]),
    "seat": (1, 17.0, ["PK seat_id INTEGER", "FK zone_id INTEGER NN", "seat_number TEXT UQ",
                       "row_no INTEGER CHK>0", "position INTEGER CHK>0", "hardware TEXT NN",
                       "status TEXT CHK"]),
    "booking": (2, 17.0, ["PK booking_id INTEGER", "FK client_id INTEGER NN",
                          "FK seat_id INTEGER NN", "start_at TEXT NN", "end_at TEXT CHK>start",
                          "status TEXT CHK", "created_at TEXT"]),
    "client": (3, 17.0, ["PK client_id INTEGER", "last_name TEXT NN", "first_name TEXT NN",
                         "nickname TEXT UQ", "phone TEXT UQ CHK", "birth_date TEXT NN",
                         "balance INTEGER CHK>=0", "pd_consent INTEGER CHK", "registered_at TEXT"]),
    "team": (4, 17.0, ["PK team_id INTEGER", "name TEXT UQ NN", "FK captain_id INTEGER NN"]),
    "tariff_window": (0, 11.3, ["PK window_id INTEGER", "FK zone_id INTEGER NN", "name TEXT NN",
                                "start_hour INTEGER CHK", "end_hour INTEGER CHK",
                                "price_per_hour INTEGER CHK"]),
    "game_session": (1, 11.3, ["PK session_id INTEGER", "FK client_id INTEGER NN",
                               "FK seat_id INTEGER NN", "FK booking_id INTEGER",
                               "FK employee_id INTEGER", "started_at TEXT NN", "finished_at TEXT",
                               "cost INTEGER CHK>=0", "status TEXT CHK"]),
    "payment": (2, 11.3, ["PK payment_id INTEGER", "FK client_id INTEGER NN",
                          "FK session_id INTEGER", "amount INTEGER CHK>0", "kind TEXT CHK",
                          "method TEXT CHK", "paid_at TEXT"]),
    "team_member": (3, 11.3, ["PK,FK team_id INTEGER", "PK,FK client_id INTEGER"]),
    "tournament_entry": (4, 11.3, ["PK,FK tournament_id INTEGER", "PK,FK team_id INTEGER",
                                   "seed INTEGER CHK>0"]),
    "package": (0, 6.4, ["PK package_id INTEGER", "FK zone_id INTEGER NN", "name TEXT NN",
                         "hours INTEGER CHK>0", "price INTEGER CHK>0", "night_only INTEGER CHK"]),
    "employee": (1, 6.4, ["PK employee_id INTEGER", "full_name TEXT NN", "position TEXT CHK"]),
    "tournament": (4, 6.4, ["PK tournament_id INTEGER", "title TEXT NN", "game TEXT NN",
                            "starts_at TEXT NN", "team_size INTEGER CHK", "entry_fee INTEGER CHK",
                            "prize_pool INTEGER CHK", "status TEXT CHK"]),
}


def er(model, fname, legend):
    fig, ax = canvas(25.8, 17.6, 0.62)
    box = {}
    for name, (c, top, rows) in model.items():
        pk = sum(1 for r in rows if r.startswith("#") or r.startswith("PK"))
        h = entity(ax, C[c], top, name, rows, w=EW, sep_after=pk if pk < len(rows) else None, fs=9.5)
        box[name] = (C[c], top, top - h)
    k = list(model)
    # k: 0 Зона 1 Место 2 Бронь 3 Гость 4 Команда 5 Окно 6 Сеанс 7 Платёж 8 Состав 9 Участие
    #    10 Пакет 11 Сотрудник 12 Турнир
    b = [box[n] for n in k]
    rel(ax, [(C[0] + EW, 16.2), (C[1], 16.2)])
    rel(ax, [(C[1] + EW, 16.2), (C[2], 16.2)])
    rel(ax, [(C[3], 16.2), (C[2] + EW, 16.2)])
    rel(ax, [(C[3] + EW, 15.5), (C[4], 15.5)], "1", "М")
    rel(ax, [(2.5, b[0][2]), (2.5, 11.3)])
    rel(ax, [(C[0], 16.5), (0.05, 16.5), (0.05, 5.6), (C[0], 5.6)])
    rel(ax, [(7.2, b[1][2]), (7.2, 11.3)])
    rel(ax, [(7.7, 6.4), (7.7, b[6][2])], "1", "М")
    rel(ax, [(11.6, b[2][2]), (11.6, 12.4), (10.3, 12.4), (10.3, 10.0), (C[1] + EW, 10.0)], "1", "0..1")
    rel(ax, [(16.6, b[3][2]), (16.6, 12.85), (8.8, 12.85), (8.8, 11.3)])
    rel(ax, [(17.2, b[3][2]), (17.2, 12.1), (14.0, 12.1), (14.0, 11.3)])
    rel(ax, [(C[1] + EW, 8.6), (C[2], 8.6)])
    rel(ax, [(18.4, b[3][2]), (18.4, 11.3)])
    rel(ax, [(22.0, b[4][2]), (22.0, 12.4), (19.8, 12.4), (19.8, 11.3)])
    rel(ax, [(24.0, b[4][2]), (24.0, 11.3)])
    rel(ax, [(23.2, 6.4), (23.2, b[9][2])], "1", "М")
    text(ax, 12.9, 4.6, legend, 10, ha="center", va="top",
         bbox=dict(fc="white", ec="black", lw=0.8, pad=6))
    ax.set_ylim(1.2, 17.3)
    save(fig, IMG + fname, dpi=200)


# ---------------------------------------------------------------------------
# UML-диаграмма классов (Java-реализация)
# ---------------------------------------------------------------------------
def uml():
    fig, ax = canvas(27.8, 19.5, 0.55)
    W = 5.0
    fs = 9.2

    def cls(x, top, name, attrs, ops, stereo=None, w=W, italic=False):
        rows = ([f"«{stereo}»"] if stereo else []) + []
        title = (f"«{stereo}»\n" if stereo else "") + name
        h_title = 0.75 if stereo else 0.42
        h = h_title + 0.33 * (len(attrs) + len(ops)) + 0.25
        ax.add_patch(Rectangle((x, top - h), w, h, fc="white", ec="black", lw=LW, zorder=3))
        ax.add_patch(Rectangle((x, top - h_title), w, h_title, fc="#dde7f3", ec="black", lw=LW,
                               zorder=3))
        text(ax, x + w / 2, top - h_title / 2, title, fs + 0.5, fontweight="bold",
             fontstyle="italic" if italic else "normal")
        y = top - h_title - 0.05
        for a in attrs:
            y -= 0.33
            text(ax, x + 0.1, y + 0.12, a, fs, ha="left")
        ya = y - 0.08
        ax.plot([x, x + w], [ya, ya], color="black", lw=0.8, zorder=4)
        y = ya
        for o in ops:
            y -= 0.33
            text(ax, x + 0.1, y + 0.12, o, fs, ha="left")
        _ = rows
        return (x, top, top - h, w)

    def inherit(p_from, p_to, dashed=False):
        ax.annotate("", xy=p_to, xytext=p_from,
                    arrowprops=dict(arrowstyle="-|>,head_length=0.9,head_width=0.45", fc="white",
                                    ec="black", lw=1.0, ls="--" if dashed else "-"), zorder=2)

    def assoc(pts, label=None, lpos=None, dashed=False):
        line(ax, pts, arrow=True, dashed=dashed, lw=0.9, head=0.1, label=label, lpos=lpos, fs=8.5)

    client = cls(0.3, 19.2, "Client", ["- id: long", "- nickname: String", "- birthDate: LocalDate",
                                        "- balance: long"],
                 ["+ ageOn(day): int", "+ topUp(amount): void", "+ charge(amount): void"])
    seat = cls(6.4, 19.2, "Seat", ["- id: long", "- number: String", "- row, position: int",
                                    "- status: SeatStatus"],
               ["+ isOperational(): boolean", "+ zone(): ZoneType {abstract}",
                "+ hardware(): String {abstract}"], stereo="abstract", italic=True)
    zone = cls(12.4, 19.2, "ZoneType", ["STANDARD", "VIP", "BOOTCAMP"], ["+ title(): String"],
               stereo="enumeration", w=3.6)
    slot = cls(16.6, 19.2, "TimeSlot", ["start: LocalDateTime", "end: LocalDateTime"],
               ["+ overlaps(other): boolean"], stereo="record", w=4.4)
    ident = cls(21.8, 19.2, "Identifiable", [], ["+ id(): long"], stereo="interface", w=4.6)
    std = cls(4.0, 13.6, "StandardSeat", [], ["+ zone(), hardware()"], w=3.6)
    vip = cls(7.9, 13.6, "VipSeat", [], ["+ zone(), hardware()"], w=3.4)
    camp = cls(11.6, 13.6, "BootcampSeat", [], ["+ zone(), hardware()"], w=3.6)
    booking = cls(16.6, 15.8, "Booking", ["id: long", "client: Client", "seat: Seat",
                                          "slot: TimeSlot"], [], stereo="record", w=4.4)
    sess = cls(21.8, 16.6, "GameSession", ["- client: Client", "- seat: Seat",
                                            "- startedAt, finishedAt", "- cost: long"],
               ["+ isOpen(): boolean", "+ close(at, cost): void"], w=4.6)
    strat = cls(0.3, 10.6, "PricingStrategy", [], ["+ cost(slot: TimeSlot): long"],
                stereo="interface", w=5.2)
    twp = cls(0.3, 7.6, "TimeWindowPricing", ["- windows: List<TariffWindow>"],
              ["+ cost(slot): long", "- windowFor(hour): TariffWindow"], w=5.2)
    tw = cls(0.3, 4.2, "TariffWindow", ["name, startHour, endHour", "pricePerHour: long"],
             ["+ contains(hour): boolean"], stereo="record", w=5.2)
    planner = cls(6.3, 10.6, "PackagePlanner", ["- hourlyPrice: long",
                                                "- packages: List<TariffPackage>"],
                  ["+ plan(hours, nightStart): PaymentPlan"], w=5.6)
    pkg = cls(6.3, 7.2, "TariffPackage", ["name, hours, price", "nightOnly: boolean"], [],
              stereo="record", w=5.6)
    policy = cls(12.6, 10.6, "AccessPolicy", [], ["+ denyReason(client, slot): String"],
                 stereo="interface", w=5.6)
    curfew = cls(12.6, 7.6, "CurfewAccessPolicy", ["+ ADULT_AGE = 18", "+ CURFEW_START = 22"],
                 ["+ denyReason(client, slot): String"], w=5.6)
    bsvc = cls(18.9, 11.4, "BookingService", ["- bySeat: Map<Long, TreeMap>",
                                              "- policy: AccessPolicy"],
               ["+ hasConflict(seat, slot): boolean", "+ book(client, seat, slot): Booking",
                "+ cancel(b): boolean", "+ freeSeats(seats, slot, zone)"], w=7.8)
    ssvc = cls(18.9, 7.4, "SessionService", ["- pricing: Map<ZoneType, PricingStrategy>",
                                             "- openBySeat: Map<Long, GameSession>"],
               ["+ open(client, seat, at): GameSession", "+ close(s, at): long"], w=7.8)
    finder = cls(12.6, 4.2, "SeatFinder", [], ["+ adjacent(row, free, k) {static}"],
                 stereo="utility", w=5.6)
    exc = cls(18.9, 3.6, "ClubException", [], [], w=7.8)
    text(ax, 22.8, 1.55, "BookingConflictException,  AccessDeniedException,\n"
         "InsufficientFundsException  (наследники ClubException)", 8.8,
         bbox=dict(fc="white", ec="black", lw=0.8, pad=3))
    inherit((22.8, 1.95), (22.8, exc[2]))

    for c_ in (std, vip, camp):
        inherit((c_[0] + c_[3] / 2, c_[1]), (8.9, seat[2]))
    inherit((twp[0] + 2.6, twp[1]), (2.9, strat[2]), dashed=True)
    inherit((curfew[0] + 2.8, curfew[1]), (15.4, policy[2]), dashed=True)
    inherit((ident[0] + 2.3, 15.0), (24.1, ident[2]), dashed=True)  # GameSession → Identifiable
    assoc([(seat[0] + seat[3], 17.6), (zone[0], 17.6)], "zone()", (11.6, 17.85), dashed=True)
    assoc([(16.6, 14.5), (seat[0] + seat[3] - 0.3, 14.5), (seat[0] + seat[3] - 0.3, seat[2])],
          "seat", (15.9, 14.75))
    assoc([(booking[0] + 2.2, booking[1]), (booking[0] + 2.2, slot[2])], "slot", (19.2, 16.05))
    assoc([(16.6, 15.2), (2.6, 15.2), (2.6, client[2])], "client", (5.0, 15.45))
    assoc([(twp[0] + 2.6, twp[2]), (twp[0] + 2.6, tw[1])], "1..*", (3.3, 4.4))
    assoc([(planner[0] + 2.8, planner[2]), (planner[0] + 2.8, pkg[1])], "0..*", (9.5, 7.4))
    assoc([(bsvc[0], 10.2), (policy[0] + policy[3], 10.2)], "policy", (18.45, 9.85))
    assoc([(bsvc[0] + 3.9, bsvc[2]), (bsvc[0] + 3.9, 7.65)], "", None, dashed=True)
    text(ax, 23.5, 8.05, "«use»", 8.5)
    assoc([(ssvc[0], 5.4), (18.4, 5.4), (18.4, 4.7), (5.9, 4.7), (5.9, 9.6),
           (strat[0] + strat[3], 9.6)], "pricing", (9.0, 4.95))
    assoc([(bsvc[0] + 6.2, bsvc[1]), (bsvc[0] + 6.2, sess[2])], "", None, dashed=True)
    text(ax, 24.4, 12.4, "«use»", 8.5)
    assoc([(ssvc[0] + ssvc[3], 6.5), (27.2, 6.5), (27.2, 14.2), (sess[0] + sess[3], 14.2)],
          "«create»", (27.2, 12.4))
    ax.set_ylim(0.6, 19.4)
    save(fig, IMG + "uml.png", dpi=200)


# ---------------------------------------------------------------------------
# Графики
# ---------------------------------------------------------------------------
def market():
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    years = ["2023", "2024", "2025"]
    vals = [2012, 3165, 4695]
    bars = ax.bar(years, vals, color="#3a6ea5", width=0.55)
    for b_, v in zip(bars, vals):
        ax.text(b_.get_x() + b_.get_width() / 2, v + 80, f"{v:,}".replace(",", " "), ha="center",
                fontsize=11)
    ax.set_ylabel("Число компьютерных клубов")
    ax.set_ylim(0, 5400)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    save(fig, IMG + "market.png", dpi=200)


def bench():
    with open("../python/bench.json", encoding="utf-8") as f:
        r = json.load(f)
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.4))
    a, b = zip(*r["A1_bisect"]), zip(*r["A1_linear"])
    (n1, t1), (n2, t2) = a, b
    axs[0].loglog(n1, t1, "o-", label="А1: двоичный поиск, O(log n)")
    axs[0].loglog(n2, t2, "s--", label="перебор, O(n)")
    axs[0].set_xlabel("n — броней у места")
    axs[0].set_ylabel("время, мкс")
    axs[0].legend(fontsize=8.5)
    for ax_, key, xl, lab in ((axs[1], "A2", "k — пересечённых тарифных окон", "А2, O(k)"),
                              (axs[2], "A3", "H — часов (при m = 4)", "А3, O(H·m)")):
        n, t = zip(*r[key])
        ax_.plot(n, t, "o-", label=lab)
        ax_.set_xlabel(xl)
        ax_.set_ylabel("время, мкс")
        ax_.legend(fontsize=8.5)
    for ax_ in axs:
        ax_.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, IMG + "bench.png", dpi=200)


if __name__ == "__main__":
    bpmn()
    er(LOGICAL, "er_logical.png",
       "Обозначения: # — первичный ключ, * — обязательный внешний ключ (FK),\n"
       "1 — «один», М — «много», 0..1 — «не более одного».")
    er(PHYSICAL, "er_physical.png",
       "PK — первичный ключ, FK — внешний ключ, UQ — уникальность, NN — NOT NULL,\n"
       "CHK — ограничение CHECK. СУБД SQLite 3; даты хранятся в TEXT (ISO 8601).")
    uml()
    market()
    bench()
    print("ok")
