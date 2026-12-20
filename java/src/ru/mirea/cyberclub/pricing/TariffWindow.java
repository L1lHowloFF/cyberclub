package ru.mirea.cyberclub.pricing;

/** Тарифное окно [startHour; endHour) с ценой за час. */
public record TariffWindow(String name, int startHour, int endHour, long pricePerHour) {
    public TariffWindow {
        if (startHour < 0 || endHour > 24 || endHour <= startHour || pricePerHour <= 0)
            throw new IllegalArgumentException("Некорректное тарифное окно " + name);
    }
    public boolean contains(int hour) { return startHour <= hour && hour < endHour; }
}
