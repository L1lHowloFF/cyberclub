package ru.mirea.cyberclub.service;

import java.time.LocalDateTime;
import ru.mirea.cyberclub.model.Client;
import ru.mirea.cyberclub.model.TimeSlot;

/** Возрастные ограничения и ночное время для несовершеннолетних. */
public class CurfewAccessPolicy implements AccessPolicy {
    public static final int ADULT_AGE = 18, MIN_AGE = 7, CURFEW_START = 22, CURFEW_END = 6;

    @Override
    public String denyReason(Client client, TimeSlot slot) {
        int age = client.ageOn(slot.start().toLocalDate());
        if (age < MIN_AGE) return "Гостю " + age + " лет: минимальный возраст " + MIN_AGE;
        if (age >= ADULT_AGE) return null;
        for (LocalDateTime t = slot.start(); t.isBefore(slot.end()); t = t.plusMinutes(30))
            if (t.getHour() >= CURFEW_START || t.getHour() < CURFEW_END)
                return "Несовершеннолетний гость не допускается в ночное время без родителей";
        return null;
    }
}
