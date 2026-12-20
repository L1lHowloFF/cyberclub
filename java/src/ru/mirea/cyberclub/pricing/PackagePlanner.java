package ru.mirea.cyberclub.pricing;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/** Алгоритм А3: минимальная стоимость покрытия H часов (динамическое программирование). */
public class PackagePlanner {
    private final long hourlyPrice;
    private final List<TariffPackage> packages;

    public PackagePlanner(long hourlyPrice, List<TariffPackage> packages) {
        if (hourlyPrice <= 0) throw new IllegalArgumentException("Цена часа должна быть > 0");
        this.hourlyPrice = hourlyPrice;
        this.packages = List.copyOf(packages);
    }

    public PaymentPlan plan(int hours, boolean nightStart) {
        if (hours < 0) throw new IllegalArgumentException("Число часов отрицательно");
        List<TariffPackage> options = new ArrayList<>();
        options.add(new TariffPackage("Почасовая оплата", 1, hourlyPrice, false));
        for (TariffPackage p : packages) if (!p.nightOnly() || nightStart) options.add(p);

        long[] dp = new long[hours + 1];
        int[] choice = new int[hours + 1];
        for (int t = 1; t <= hours; t++) {
            dp[t] = Long.MAX_VALUE;
            for (int j = 0; j < options.size(); j++) {
                TariffPackage o = options.get(j);
                long cand = dp[Math.max(0, t - o.hours())] + o.price();
                if (cand < dp[t]) { dp[t] = cand; choice[t] = j; }
            }
        }
        List<String> items = new ArrayList<>();
        for (int t = hours; t > 0; t = Math.max(0, t - options.get(choice[t]).hours()))
            items.add(options.get(choice[t]).name());
        return new PaymentPlan(dp[hours], Collections.unmodifiableList(items));
    }
}
