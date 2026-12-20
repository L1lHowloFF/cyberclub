package ru.mirea.cyberclub.model;

import java.util.Objects;

/** Абстрактное игровое место. Подклассы задают зону и состав оборудования. */
public abstract class Seat implements Identifiable {
    private final long id;
    private final String number;
    private final int row;
    private final int position;
    private SeatStatus status = SeatStatus.ACTIVE;

    protected Seat(long id, String number, int row, int position) {
        if (row <= 0 || position <= 0) throw new IllegalArgumentException("Ряд и позиция должны быть > 0");
        this.id = id;
        this.number = Objects.requireNonNull(number);
        this.row = row;
        this.position = position;
    }

    @Override public long id() { return id; }
    public String number() { return number; }
    public int row() { return row; }
    public int position() { return position; }
    public SeatStatus status() { return status; }
    public void setStatus(SeatStatus status) { this.status = Objects.requireNonNull(status); }
    public boolean isOperational() { return status == SeatStatus.ACTIVE; }

    /** Зона, к которой относится место. */
    public abstract ZoneType zone();

    /** Краткое описание оборудования. */
    public abstract String hardware();

    @Override public String toString() { return number + " [" + zone().title() + "]"; }
}
