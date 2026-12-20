-- Физическая модель данных ИС «Киберклуб»
-- СУБД: SQLite 3 (включается проверка внешних ключей: PRAGMA foreign_keys = ON)

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS zone (
    zone_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL UNIQUE,
    description  TEXT
);

CREATE TABLE IF NOT EXISTS seat (
    seat_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id      INTEGER NOT NULL REFERENCES zone(zone_id) ON DELETE RESTRICT,
    seat_number  TEXT    NOT NULL UNIQUE,
    row_no       INTEGER NOT NULL CHECK (row_no > 0),
    position     INTEGER NOT NULL CHECK (position > 0),
    hardware     TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'active'
                 CHECK (status IN ('active', 'repair', 'disabled')),
    UNIQUE (zone_id, row_no, position)
);

CREATE TABLE IF NOT EXISTS tariff_window (
    window_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id       INTEGER NOT NULL REFERENCES zone(zone_id) ON DELETE CASCADE,
    name          TEXT    NOT NULL,
    start_hour    INTEGER NOT NULL CHECK (start_hour BETWEEN 0 AND 23),
    end_hour      INTEGER NOT NULL CHECK (end_hour BETWEEN 1 AND 24),
    price_per_hour INTEGER NOT NULL CHECK (price_per_hour > 0),
    CHECK (end_hour > start_hour)
);

CREATE TABLE IF NOT EXISTS package (
    package_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    zone_id      INTEGER NOT NULL REFERENCES zone(zone_id) ON DELETE CASCADE,
    name         TEXT    NOT NULL,
    hours        INTEGER NOT NULL CHECK (hours > 0),
    price        INTEGER NOT NULL CHECK (price > 0),
    night_only   INTEGER NOT NULL DEFAULT 0 CHECK (night_only IN (0, 1))
);

CREATE TABLE IF NOT EXISTS client (
    client_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    last_name    TEXT    NOT NULL,
    first_name   TEXT    NOT NULL,
    nickname     TEXT    NOT NULL UNIQUE,
    phone        TEXT    NOT NULL UNIQUE CHECK (length(phone) BETWEEN 10 AND 16),
    birth_date   TEXT    NOT NULL,             -- ISO 8601, YYYY-MM-DD
    balance      INTEGER NOT NULL DEFAULT 0 CHECK (balance >= 0),
    pd_consent   INTEGER NOT NULL DEFAULT 0 CHECK (pd_consent IN (0, 1)),
    registered_at TEXT   NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS employee (
    employee_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name    TEXT    NOT NULL,
    position     TEXT    NOT NULL CHECK (position IN ('admin', 'manager', 'technician'))
);

CREATE TABLE IF NOT EXISTS booking (
    booking_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id    INTEGER NOT NULL REFERENCES client(client_id) ON DELETE RESTRICT,
    seat_id      INTEGER NOT NULL REFERENCES seat(seat_id) ON DELETE RESTRICT,
    start_at     TEXT    NOT NULL,
    end_at       TEXT    NOT NULL,
    status       TEXT    NOT NULL DEFAULT 'active'
                 CHECK (status IN ('active', 'used', 'cancelled', 'expired')),
    created_at   TEXT    NOT NULL DEFAULT (datetime('now')),
    CHECK (end_at > start_at)
);

CREATE TABLE IF NOT EXISTS game_session (
    session_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id    INTEGER NOT NULL REFERENCES client(client_id) ON DELETE RESTRICT,
    seat_id      INTEGER NOT NULL REFERENCES seat(seat_id) ON DELETE RESTRICT,
    booking_id   INTEGER REFERENCES booking(booking_id) ON DELETE SET NULL,
    employee_id  INTEGER REFERENCES employee(employee_id) ON DELETE SET NULL,
    started_at   TEXT    NOT NULL,
    finished_at  TEXT,
    cost         INTEGER CHECK (cost IS NULL OR cost >= 0),
    status       TEXT    NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    CHECK (finished_at IS NULL OR finished_at > started_at)
);

CREATE TABLE IF NOT EXISTS payment (
    payment_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id    INTEGER NOT NULL REFERENCES client(client_id) ON DELETE RESTRICT,
    session_id   INTEGER REFERENCES game_session(session_id) ON DELETE SET NULL,
    amount       INTEGER NOT NULL CHECK (amount > 0),
    kind         TEXT    NOT NULL CHECK (kind IN ('top_up', 'charge', 'refund')),
    method       TEXT    NOT NULL CHECK (method IN ('cash', 'card', 'sbp', 'balance')),
    paid_at      TEXT    NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS tournament (
    tournament_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    game         TEXT    NOT NULL,
    starts_at    TEXT    NOT NULL,
    team_size    INTEGER NOT NULL CHECK (team_size BETWEEN 1 AND 6),
    entry_fee    INTEGER NOT NULL DEFAULT 0 CHECK (entry_fee >= 0),
    prize_pool   INTEGER NOT NULL DEFAULT 0 CHECK (prize_pool >= 0),
    status       TEXT    NOT NULL DEFAULT 'registration'
                 CHECK (status IN ('registration', 'running', 'finished', 'cancelled'))
);

CREATE TABLE IF NOT EXISTS team (
    team_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name         TEXT    NOT NULL UNIQUE,
    captain_id   INTEGER NOT NULL REFERENCES client(client_id) ON DELETE RESTRICT
);

CREATE TABLE IF NOT EXISTS team_member (
    team_id      INTEGER NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
    client_id    INTEGER NOT NULL REFERENCES client(client_id) ON DELETE CASCADE,
    PRIMARY KEY (team_id, client_id)
);

CREATE TABLE IF NOT EXISTS tournament_entry (
    tournament_id INTEGER NOT NULL REFERENCES tournament(tournament_id) ON DELETE CASCADE,
    team_id      INTEGER NOT NULL REFERENCES team(team_id) ON DELETE CASCADE,
    seed         INTEGER CHECK (seed IS NULL OR seed > 0),
    PRIMARY KEY (tournament_id, team_id)
);

-- Индексы под частые запросы: поиск пересечений брони по месту и открытых сеансов
CREATE INDEX IF NOT EXISTS ix_booking_seat_time ON booking(seat_id, start_at, end_at);
CREATE INDEX IF NOT EXISTS ix_session_seat_status ON game_session(seat_id, status);
CREATE INDEX IF NOT EXISTS ix_payment_client ON payment(client_id, paid_at);

-- Представление «загрузка мест за сутки»
CREATE VIEW IF NOT EXISTS v_seat_load AS
SELECT s.seat_number,
       z.name AS zone,
       date(gs.started_at) AS day,
       ROUND(SUM((julianday(gs.finished_at) - julianday(gs.started_at)) * 24), 2) AS hours_used,
       SUM(gs.cost) AS revenue
FROM game_session gs
JOIN seat s ON s.seat_id = gs.seat_id
JOIN zone z ON z.zone_id = s.zone_id
WHERE gs.status = 'closed'
GROUP BY s.seat_number, z.name, date(gs.started_at);
