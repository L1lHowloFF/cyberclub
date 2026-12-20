package ru.mirea.cyberclub.model;

import java.time.LocalDateTime;
import java.util.Objects;

/** Игровой сеанс: открывается при посадке гостя и закрывается с расчётом стоимости. */
public class GameSession implements Identifiable {
    private final long id;
    private final Client client;
    private final Seat seat;
    private final LocalDateTime startedAt;
    private LocalDateTime finishedAt;
    private long cost = -1;

    public GameSession(long id, Client client, Seat seat, LocalDateTime startedAt) {
        this.id = id;
        this.client = Objects.requireNonNull(client);
        this.seat = Objects.requireNonNull(seat);
        this.startedAt = Objects.requireNonNull(startedAt);
    }

    @Override public long id() { return id; }
    public Client client() { return client; }
    public Seat seat() { return seat; }
    public LocalDateTime startedAt() { return startedAt; }
    public boolean isOpen() { return finishedAt == null; }
    public long cost() { return cost; }

    /** Закрыть сеанс с зафиксированной стоимостью; повторное закрытие запрещено. */
    public void close(LocalDateTime at, long cost) {
        if (!isOpen()) throw new IllegalStateException("Сеанс уже закрыт");
        this.finishedAt = at;
        this.cost = cost;
    }
}
