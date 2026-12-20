package ru.mirea.cyberclub.pricing;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.Comparator;
import java.util.List;
import ru.mirea.cyberclub.model.TimeSlot;

/** Алгоритм А2: поминутная тарификация по тарифным окнам суток. */
public class TimeWindowPricing implements PricingStrategy {
    private final List<TariffWindow> windows;

    public TimeWindowPricing(List<TariffWindow> windows) {
        this.windows = windows.stream().sorted(Comparator.comparingInt(TariffWindow::startHour)).toList();
        int covered = 0;
        for (TariffWindow w : this.windows) {
            if (w.startHour() != covered) throw new IllegalArgumentException("Сетка не покрывает час " + covered);
            covered = w.endHour();
        }
        if (covered != 24) throw new IllegalArgumentException("Сетка не покрывает сутки целиком");
    }

    private TariffWindow windowFor(int hour) {
        for (TariffWindow w : windows) if (w.contains(hour)) return w;
        throw new IllegalStateException("Нет окна для часа " + hour);
    }

    /** Сумма по отрезкам; копейки накапливаются в «рубле-минутах», чтобы не терять точность. */
    @Override
    public long cost(TimeSlot slot) {
        long rubMinutes = 0;                           // сумма minutes * price
        LocalDateTime t = slot.start();
        while (t.isBefore(slot.end())) {
            TariffWindow w = windowFor(t.getHour());
            LocalDateTime boundary = t.toLocalDate().atStartOfDay().plusHours(w.endHour());
            LocalDateTime segEnd = boundary.isBefore(slot.end()) ? boundary : slot.end();
            long seconds = Duration.between(t, segEnd).getSeconds();
            rubMinutes += seconds * w.pricePerHour();  // рубль·секунды
            t = segEnd;
        }
        return (rubMinutes + 3599) / 3600;             // округление вверх до рубля
    }
}
