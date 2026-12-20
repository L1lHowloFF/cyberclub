package ru.mirea.cyberclub.pricing;

import java.util.List;

/** Результат алгоритма А3: стоимость и выбранные позиции. */
public record PaymentPlan(long total, List<String> items) {}
