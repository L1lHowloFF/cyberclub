package ru.mirea.cyberclub.service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import ru.mirea.cyberclub.model.Seat;

/** Алгоритм А4: k соседних свободных мест одного ряда (скользящее окно). */
public final class SeatFinder {
    private SeatFinder() {}

    public static Optional<List<Seat>> adjacent(List<? extends Seat> row, Set<Seat> free, int k) {
        if (k <= 0) throw new IllegalArgumentException("k должно быть положительным");
        List<Seat> sorted = new ArrayList<>(row);
        sorted.sort(Comparator.comparingInt(Seat::position));
        List<Seat> block = new ArrayList<>();
        Seat prev = null;
        for (Seat s : sorted) {
            boolean isFree = free.contains(s);
            if (isFree && prev != null && !block.isEmpty() && s.position() == prev.position() + 1) block.add(s);
            else if (isFree) { block = new ArrayList<>(); block.add(s); }
            else block = new ArrayList<>();
            prev = s;
            if (block.size() == k) return Optional.of(List.copyOf(block));
        }
        return Optional.empty();
    }
}
