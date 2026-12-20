package ru.mirea.cyberclub.pricing;

/** Пакет игрового времени: hours часов за фиксированную цену. */
public record TariffPackage(String name, int hours, long price, boolean nightOnly) {
    public TariffPackage {
        if (hours <= 0 || price <= 0) throw new IllegalArgumentException("Некорректный пакет " + name);
    }
}
