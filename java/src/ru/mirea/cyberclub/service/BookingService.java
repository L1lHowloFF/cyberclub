package ru.mirea.cyberclub.service;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import ru.mirea.cyberclub.exception.AccessDeniedException;
import ru.mirea.cyberclub.exception.BookingConflictException;
import ru.mirea.cyberclub.model.Booking;
import ru.mirea.cyberclub.model.Client;
import ru.mirea.cyberclub.model.Seat;
import ru.mirea.cyberclub.model.TimeSlot;
import ru.mirea.cyberclub.model.ZoneType;

/**
 * Алгоритм А1. Брони каждого места хранятся в сбалансированном дереве (TreeMap,
 * красно-чёрное дерево), упорядоченном по началу. Проверка пересечения — O(log n).
 */
public class BookingService {
    private final Map<Long, TreeMap<LocalDateTime, Booking>> bySeat = new HashMap<>();
    private final AccessPolicy policy;
    private long nextId = 1;

    public BookingService(AccessPolicy policy) { this.policy = policy; }

    public boolean hasConflict(Seat seat, TimeSlot slot) {
        TreeMap<LocalDateTime, Booking> tree = bySeat.get(seat.id());
        if (tree == null) return false;
        // ближайшая бронь, начинающаяся строго раньше конца нового интервала
        Map.Entry<LocalDateTime, Booking> prev = tree.lowerEntry(slot.end());
        return prev != null && prev.getValue().slot().end().isAfter(slot.start());
    }

    public Booking book(Client client, Seat seat, TimeSlot slot) {
        String reason = policy.denyReason(client, slot);
        if (reason != null) throw new AccessDeniedException(reason);
        if (!seat.isOperational()) throw new BookingConflictException("Место " + seat.number() + " недоступно");
        if (hasConflict(seat, slot))
            throw new BookingConflictException("Место " + seat.number() + " уже забронировано на это время");
        Booking b = new Booking(nextId++, client, seat, slot);
        bySeat.computeIfAbsent(seat.id(), k -> new TreeMap<>()).put(slot.start(), b);
        return b;
    }

    public boolean cancel(Booking b) {
        TreeMap<LocalDateTime, Booking> tree = bySeat.get(b.seat().id());
        return tree != null && tree.remove(b.slot().start(), b);
    }

    /** Свободные исправные места зоны (zone == null — любая зона). O(S · log B). */
    public List<Seat> freeSeats(List<? extends Seat> seats, TimeSlot slot, ZoneType zone) {
        List<Seat> result = new ArrayList<>();
        for (Seat s : seats)
            if (s.isOperational() && (zone == null || s.zone() == zone) && !hasConflict(s, slot))
                result.add(s);
        return result;
    }
}
