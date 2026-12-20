package ru.mirea.cyberclub.exception;

/** Базовое исключение предметной области «Киберклуб». */
public class ClubException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ClubException(String message) { super(message); }
}
