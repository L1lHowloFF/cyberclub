package ru.mirea.cyberclub;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import ru.mirea.cyberclub.exception.*;
import ru.mirea.cyberclub.model.*;
import ru.mirea.cyberclub.pricing.*;
import ru.mirea.cyberclub.service.*;

/** Набор тестов без внешних зависимостей (аналог JUnit на чистой Java). */
public class ClubTests {
    interface Check { void run() throws Exception; }
    private static int passed, failed;
    private static final List<String> failures = new ArrayList<>();

    static void test(String name, Check c) {
        try { c.run(); passed++; System.out.println("  OK    " + name); }
        catch (Throwable e) { failed++; failures.add(name + ": " + e); System.out.println("  FAIL  " + name + " — " + e); }
    }
    static void eq(Object exp, Object act) { if (!exp.equals(act)) throw new AssertionError("ожидалось " + exp + ", получено " + act); }
    static void yes(boolean v) { if (!v) throw new AssertionError("ожидалось true"); }
    static <T extends Throwable> void throwsEx(Class<T> type, Check c) {
        try { c.run(); } catch (Throwable e) { if (type.isInstance(e)) return; throw new AssertionError("ожидалось " + type.getSimpleName() + ", получено " + e); }
        throw new AssertionError("исключение " + type.getSimpleName() + " не возникло");
    }

    static final LocalDateTime D = LocalDateTime.of(2026, 12, 18, 0, 0);
    static TimeSlot slot(int h1, int m1, int h2, int m2) { return new TimeSlot(D.withHour(h1).withMinute(m1), D.withHour(h2).withMinute(m2)); }
    static TimeSlot slot(int h1, int h2) { return slot(h1, 0, h2, 0); }
    static final List<TariffWindow> STD = List.of(new TariffWindow("Ночь", 0, 10, 90),
            new TariffWindow("День", 10, 17, 120), new TariffWindow("Вечер", 17, 24, 170));

    public static void main(String[] args) {
        Client adult = new Client(1, "art3m", LocalDate.of(2004, 5, 12), 1500);
        Client minor = new Client(3, "k1r", LocalDate.of(2010, 2, 20), 300);
        Seat s1 = new StandardSeat(1, "S-01", 1, 1);

        System.out.println("А1. Бронирование");
        test("J01 свободный промежуток", () -> {
            BookingService bs = new BookingService(new CurfewAccessPolicy());
            bs.book(adult, s1, slot(10, 12)); bs.book(adult, s1, slot(14, 16));
            eq(false, bs.hasConflict(s1, slot(12, 14)));
        });
        test("J02 пересечение отклоняется", () -> {
            BookingService bs = new BookingService(new CurfewAccessPolicy());
            bs.book(adult, s1, slot(14, 16));
            throwsEx(BookingConflictException.class, () -> bs.book(adult, s1, slot(15, 17)));
        });
        test("J03 касание границ допустимо", () -> {
            BookingService bs = new BookingService(new CurfewAccessPolicy());
            bs.book(adult, s1, slot(14, 16));
            bs.book(adult, s1, slot(16, 18));
        });
        test("J04 место в ремонте", () -> {
            Seat s = new StandardSeat(9, "S-09", 2, 3); s.setStatus(SeatStatus.REPAIR);
            throwsEx(BookingConflictException.class, () -> new BookingService(new CurfewAccessPolicy()).book(adult, s, slot(10, 11)));
        });
        test("J05 отмена освобождает время", () -> {
            BookingService bs = new BookingService(new CurfewAccessPolicy());
            Booking b = bs.book(adult, s1, slot(14, 16));
            yes(bs.cancel(b)); eq(false, bs.hasConflict(s1, slot(14, 16)));
        });
        test("J06 некорректный интервал", () -> throwsEx(IllegalArgumentException.class, () -> slot(12, 11)));
        test("J07 несовершеннолетний ночью", () ->
            throwsEx(AccessDeniedException.class, () -> new BookingService(new CurfewAccessPolicy()).book(minor, s1, slot(21, 23))));
        test("J08 несовершеннолетний днём", () -> new BookingService(new CurfewAccessPolicy()).book(minor, s1, slot(12, 15)));

        System.out.println("А2. Тарификация");
        TimeWindowPricing p = new TimeWindowPricing(STD);
        test("J09 одно окно", () -> eq(240L, p.cost(slot(11, 13))));
        test("J10 через границу окон", () -> eq(545L, p.cost(slot(16, 0, 19, 30))));
        test("J11 через полночь", () -> eq(520L, p.cost(new TimeSlot(D.withHour(22), D.plusDays(1).withHour(2)))));
        test("J12 округление вверх", () -> eq(14L, p.cost(slot(11, 0, 11, 7))));
        test("J13 неполная сетка", () -> throwsEx(IllegalArgumentException.class,
                () -> new TimeWindowPricing(List.of(new TariffWindow("Ночь", 0, 10, 90)))));

        System.out.println("А3. Пакеты");
        PackagePlanner pl = new PackagePlanner(170, List.of(new TariffPackage("Пакет 3 часа", 3, 390, false),
                new TariffPackage("Пакет 5 часов", 5, 600, false), new TariffPackage("Ночной пакет", 8, 650, true)));
        test("J14 ноль часов", () -> eq(0L, pl.plan(0, false).total()));
        test("J15 пакет 5 часов", () -> eq(List.of("Пакет 5 часов"), pl.plan(5, false).items()));
        test("J16 7 часов вечером", () -> eq(940L, pl.plan(7, false).total()));
        test("J17 ночной пакет только ночью", () -> { eq(650L, pl.plan(8, true).total()); eq(990L, pl.plan(8, false).total()); });

        System.out.println("А4. Соседние места");
        List<Seat> row = new ArrayList<>();
        for (int i = 1; i <= 5; i++) row.add(new StandardSeat(i, "S-0" + i, 1, i));
        test("J18 блок найден", () -> eq(List.of(row.get(2), row.get(3), row.get(4)),
                SeatFinder.adjacent(row, Set.of(row.get(0), row.get(2), row.get(3), row.get(4)), 3).orElseThrow()));
        test("J19 блока нет", () -> yes(SeatFinder.adjacent(row, Set.of(row.get(0), row.get(2), row.get(4)), 2).isEmpty()));

        System.out.println("Сеансы и баланс");
        SessionService ss = new SessionService(Map.of(ZoneType.STANDARD, p));
        test("J20 полный визит", () -> {
            Client c = new Client(7, "evv", LocalDate.of(2003, 1, 15), 2500);
            GameSession g = ss.open(c, s1, D.withHour(16));
            eq(545L, ss.close(g, D.withHour(19).withMinute(30))); eq(1955L, c.balance());
        });
        test("J21 нулевой баланс", () -> throwsEx(InsufficientFundsException.class,
                () -> ss.open(new Client(8, "gleb", LocalDate.of(2001, 8, 30), 0), s1, D.withHour(12))));
        test("J22 место занято сеансом", () -> {
            Seat s2 = new StandardSeat(2, "S-02", 1, 2);
            ss.open(new Client(9, "a", LocalDate.of(2000, 1, 1), 100), s2, D.withHour(12));
            throwsEx(BookingConflictException.class, () -> ss.open(new Client(10, "b", LocalDate.of(2000, 1, 1), 100), s2, D.withHour(13)));
        });
        test("J23 повторное закрытие", () -> {
            Seat s3 = new StandardSeat(3, "S-03", 1, 3);
            GameSession g = ss.open(new Client(11, "c", LocalDate.of(2000, 1, 1), 1000), s3, D.withHour(12));
            ss.close(g, D.withHour(13));
            throwsEx(IllegalStateException.class, () -> ss.close(g, D.withHour(14)));
        });
        test("J24 списание сверх баланса", () -> throwsEx(InsufficientFundsException.class,
                () -> new Client(12, "d", LocalDate.of(2000, 1, 1), 10).charge(11)));

        System.out.printf("%nИтого: пройдено %d, не пройдено %d%n", passed, failed);
        if (failed > 0) { failures.forEach(System.out::println); System.exit(1); }
    }
}
