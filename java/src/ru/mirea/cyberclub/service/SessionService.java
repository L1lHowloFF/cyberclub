package ru.mirea.cyberclub.service;

import java.time.LocalDateTime;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.Map;
import ru.mirea.cyberclub.exception.BookingConflictException;
import ru.mirea.cyberclub.exception.InsufficientFundsException;
import ru.mirea.cyberclub.model.Client;
import ru.mirea.cyberclub.model.GameSession;
import ru.mirea.cyberclub.model.Seat;
import ru.mirea.cyberclub.model.TimeSlot;
import ru.mirea.cyberclub.model.ZoneType;
import ru.mirea.cyberclub.pricing.PricingStrategy;

/** Открытие и закрытие игровых сеансов с расчётом стоимости по стратегии зоны. */
public class SessionService {
    private final Map<ZoneType, PricingStrategy> pricing = new EnumMap<>(ZoneType.class);
    private final Map<Long, GameSession> openBySeat = new HashMap<>();
    private long nextId = 1;

    public SessionService(Map<ZoneType, PricingStrategy> pricing) { this.pricing.putAll(pricing); }

    public GameSession open(Client client, Seat seat, LocalDateTime at) {
        if (openBySeat.containsKey(seat.id()))
            throw new BookingConflictException("На месте " + seat.number() + " уже идёт сеанс");
        if (client.balance() <= 0) throw new InsufficientFundsException("Недостаточно средств на балансе");
        GameSession s = new GameSession(nextId++, client, seat, at);
        openBySeat.put(seat.id(), s);
        return s;
    }

    /** Закрыть сеанс; при нехватке баланса списывается доступная часть, остаток — долг. */
    public long close(GameSession s, LocalDateTime at) {
        PricingStrategy strategy = pricing.get(s.seat().zone());
        long cost = strategy.cost(new TimeSlot(s.startedAt(), at));
        s.close(at, cost);
        openBySeat.remove(s.seat().id());
        s.client().charge(Math.min(cost, s.client().balance()));
        return cost;
    }
}
