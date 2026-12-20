package ru.mirea.cyberclub.pricing;

import ru.mirea.cyberclub.model.TimeSlot;

/** Стратегия расчёта стоимости игрового времени (паттерн «Стратегия»). */
public interface PricingStrategy {
    long cost(TimeSlot slot);
}
