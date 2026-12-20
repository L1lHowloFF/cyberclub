package ru.mirea.cyberclub.exception;

/** На балансе гостя недостаточно средств. */
public class InsufficientFundsException extends ClubException {
    private static final long serialVersionUID = 1L;

    public InsufficientFundsException(String message) { super(message); }
}
