package ru.mirea.cyberclub.model;

/** Место общего зала. */
public class StandardSeat extends Seat {
    public StandardSeat(long id, String number, int row, int position) { super(id, number, row, position); }
    @Override public ZoneType zone() { return ZoneType.STANDARD; }
    @Override public String hardware() { return "RTX 4060 / i5-13400F / 32 ГБ, 165 Гц"; }
}
