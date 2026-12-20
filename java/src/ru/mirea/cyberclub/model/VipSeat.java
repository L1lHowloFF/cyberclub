package ru.mirea.cyberclub.model;

/** Место VIP-зала: более мощный ПК и премиальная периферия. */
public class VipSeat extends Seat {
    public VipSeat(long id, String number, int row, int position) { super(id, number, row, position); }
    @Override public ZoneType zone() { return ZoneType.VIP; }
    @Override public String hardware() { return "RTX 4080 / i7-14700F / 32 ГБ, 240 Гц"; }
}
