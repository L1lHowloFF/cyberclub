package ru.mirea.cyberclub.service;

import ru.mirea.cyberclub.model.Client;
import ru.mirea.cyberclub.model.TimeSlot;

/** Правило допуска гостя в клуб на заданный интервал. */
public interface AccessPolicy {
    /** @return null, если допуск разрешён, иначе причина отказа */
    String denyReason(Client client, TimeSlot slot);
}
