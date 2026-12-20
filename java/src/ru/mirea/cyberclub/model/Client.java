package ru.mirea.cyberclub.model;

import java.time.LocalDate;
import java.time.Period;
import java.util.Objects;
import ru.mirea.cyberclub.exception.InsufficientFundsException;

/** Гость клуба с личным балансом. Инкапсулирует правила изменения баланса. */
public class Client implements Identifiable {
    private final long id;
    private final String nickname;
    private final LocalDate birthDate;
    private long balance;

    public Client(long id, String nickname, LocalDate birthDate, long balance) {
        if (balance < 0) throw new IllegalArgumentException("Баланс не может быть отрицательным");
        this.id = id;
        this.nickname = Objects.requireNonNull(nickname);
        this.birthDate = Objects.requireNonNull(birthDate);
        this.balance = balance;
    }

    @Override public long id() { return id; }
    public String nickname() { return nickname; }
    public LocalDate birthDate() { return birthDate; }
    public long balance() { return balance; }

    public int ageOn(LocalDate day) { return Period.between(birthDate, day).getYears(); }

    public void topUp(long amount) {
        if (amount <= 0) throw new IllegalArgumentException("Сумма пополнения должна быть положительной");
        balance += amount;
    }

    /** Списать сумму; при нехватке средств — исключение, баланс не меняется. */
    public void charge(long amount) {
        if (amount < 0) throw new IllegalArgumentException("Сумма списания отрицательна");
        if (amount > balance)
            throw new InsufficientFundsException("Недостаточно средств: нужно " + amount + ", на балансе " + balance);
        balance -= amount;
    }

    @Override public String toString() { return nickname + " (баланс " + balance + " руб.)"; }
}
