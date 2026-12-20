package ru.mirea.cyberclub.model;

/** Тип игровой зоны клуба. */
public enum ZoneType {
    STANDARD("Standard"), VIP("VIP"), BOOTCAMP("Bootcamp");

    private final String title;
    ZoneType(String title) { this.title = title; }
    public String title() { return title; }
}
