package ru.mirea.cyberclub;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Map;
import java.util.Set;
import ru.mirea.cyberclub.exception.ClubException;
import ru.mirea.cyberclub.model.*;
import ru.mirea.cyberclub.pricing.*;
import ru.mirea.cyberclub.service.*;

/** Демонстрация объектно-ориентированной реализации ИС «Киберклуб». */
public class Main {
    public static void main(String[] args) {
        LocalDateTime d = LocalDateTime.of(2026, 12, 18, 0, 0);
        List<TariffWindow> std = List.of(new TariffWindow("Ночь", 0, 10, 90),
                new TariffWindow("День", 10, 17, 120), new TariffWindow("Вечер", 17, 24, 170));
        List<TariffWindow> vip = List.of(new TariffWindow("Ночь", 0, 10, 150),
                new TariffWindow("День", 10, 17, 200), new TariffWindow("Вечер", 17, 24, 280));
        List<TariffWindow> camp = List.of(new TariffWindow("Ночь", 0, 10, 130),
                new TariffWindow("День", 10, 17, 180), new TariffWindow("Вечер", 17, 24, 240));
        SessionService sessions = new SessionService(Map.of(
                ZoneType.STANDARD, new TimeWindowPricing(std),
                ZoneType.VIP, new TimeWindowPricing(vip),
                ZoneType.BOOTCAMP, new TimeWindowPricing(camp)));
        BookingService bookings = new BookingService(new CurfewAccessPolicy());

        List<Seat> seats = List.of(new StandardSeat(1, "S-01", 1, 1), new StandardSeat(2, "S-02", 1, 2),
                new StandardSeat(3, "S-03", 1, 3), new StandardSeat(4, "S-04", 1, 4),
                new StandardSeat(5, "S-05", 1, 5), new VipSeat(11, "V-01", 1, 1));
        Client artem = new Client(1, "art3m", LocalDate.of(2004, 5, 12), 1500);
        Client maria = new Client(2, "mashka", LocalDate.of(2006, 11, 3), 800);
        Client kirill = new Client(3, "k1r", LocalDate.of(2010, 2, 20), 300);

        Booking b = bookings.book(artem, seats.get(0), new TimeSlot(d.withHour(16), d.withHour(19)));
        System.out.println("Бронь №" + b.id() + ": " + b.seat() + " для " + artem.nickname());
        try { bookings.book(maria, seats.get(0), new TimeSlot(d.withHour(18), d.withHour(20))); }
        catch (ClubException e) { System.out.println("Отказ: " + e.getMessage()); }
        try { bookings.book(kirill, seats.get(1), new TimeSlot(d.withHour(21), d.withHour(23))); }
        catch (ClubException e) { System.out.println("Отказ: " + e.getMessage()); }

        GameSession s = sessions.open(artem, seats.get(0), d.withHour(16));
        long cost = sessions.close(s, d.withHour(19).withMinute(30));
        System.out.println("Сеанс №" + s.id() + " закрыт, стоимость " + cost + " руб.; " + artem);

        PackagePlanner planner = new PackagePlanner(170, List.of(
                new TariffPackage("Пакет 3 часа", 3, 390, false),
                new TariffPackage("Пакет 5 часов", 5, 600, false),
                new TariffPackage("Ночной пакет", 8, 650, true)));
        System.out.println("План на 7 ч (вечер): " + planner.plan(7, false));

        Set<Seat> free = Set.copyOf(bookings.freeSeats(seats.subList(0, 5),
                new TimeSlot(d.withHour(17), d.withHour(18)), ZoneType.STANDARD));
        System.out.println("Свободно в 17:00: " + free.size() + " мест(а)");
        System.out.println("3 места рядом: " + SeatFinder.adjacent(seats.subList(0, 5), free, 3).orElse(List.of()));
    }
}
