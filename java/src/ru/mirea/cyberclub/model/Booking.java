package ru.mirea.cyberclub.model;

/** Бронь места гостем на интервал времени. */
public record Booking(long id, Client client, Seat seat, TimeSlot slot) implements Identifiable {}
