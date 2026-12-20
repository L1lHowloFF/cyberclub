package ru.mirea.cyberclub.model;

import java.time.LocalDateTime;
import java.util.Objects;

/** Полуинтервал времени [start; end). Неизменяемый объект-значение. */
public record TimeSlot(LocalDateTime start, LocalDateTime end) {
    public TimeSlot {
        Objects.requireNonNull(start);
        Objects.requireNonNull(end);
        if (!end.isAfter(start)) throw new IllegalArgumentException("Окончание должно быть позже начала");
    }

    public boolean overlaps(TimeSlot other) {
        return start.isBefore(other.end) && other.start.isBefore(end);
    }
}
