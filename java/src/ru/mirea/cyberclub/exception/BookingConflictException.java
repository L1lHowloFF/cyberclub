package ru.mirea.cyberclub.exception;

/** Место уже занято бронью на запрошенный интервал. */
public class BookingConflictException extends ClubException {
    private static final long serialVersionUID = 1L;

    public BookingConflictException(String message) { super(message); }
}
