package ru.mirea.cyberclub.model;

/** Место командной комнаты (буткемпа). */
public class BootcampSeat extends Seat {
    public BootcampSeat(long id, String number, int row, int position) { super(id, number, row, position); }
    @Override public ZoneType zone() { return ZoneType.BOOTCAMP; }
    @Override public String hardware() { return "RTX 4070 Ti / i7-14700F / 32 ГБ, 240 Гц"; }
}
