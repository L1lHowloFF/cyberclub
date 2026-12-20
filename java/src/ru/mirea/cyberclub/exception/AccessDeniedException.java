package ru.mirea.cyberclub.exception;

/** Гость не может быть допущен (возраст, ночное время). */
public class AccessDeniedException extends ClubException {
    private static final long serialVersionUID = 1L;

    public AccessDeniedException(String message) { super(message); }
}
