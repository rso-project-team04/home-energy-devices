-- Schema and seed data for the restaurants service.
--
-- Each microservice owns its own database. This file runs automatically from
-- /docker-entrypoint-initdb.d on the in-cluster Postgres' first start, against
-- the database named by POSTGRES_DB. For a managed database (prod) run it once
-- against this service's database:
--     psql "<restaurants connection string>" -f init.sql

CREATE TABLE rooms (
    id   SERIAL PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE devices (
    id   SERIAL PRIMARY KEY,
    external_id NUMERIC NOT NULL,
    name TEXT NOT NULL,
    room INTEGER NULL,
    power_rating NUMERIC(10,2) NOT NULL,
    power_draw NUMERIC(10,2) NOT NULL,
    is_on BOOLEAN NOT NULL,
    online BOOLEAN NOT NULL
);

CREATE TABLE outbox (
    id UUID PRIMARY KEY,
    subject VARCHAR(255) NOT NULL,
    payload JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    published_at TIMESTAMPTZ NULL,
    attempts INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX idx_outbox_unpublished
ON outbox (created_at)
WHERE published_at IS NULL;

INSERT INTO rooms (id, name) VALUES
    (9, 'Living Room'),
    (10, 'Kitchen'),
    (11, 'Bedroom 1');
INSERT INTO devices (id, external_id, name, room, power_rating, power_draw, is_on, online) VALUES
    (1,10,'Living Room Light 1',9,5.0,0.0,False,True),
    (2,20,'Heater',9,2000.0,0.0,False,True),
    (3,30,'AC',9,1500.0,0.0,False,True),
    (4,40,'Kitchen Light 1',10,5.0,0.0,False,True),
    (5,50,'Kitchen Light 1',10,5.0,0.0,False,True),
    (6,60,'Heater',10,2000.0,0.0,False,True),
    (7,70,'Refrigerator',10,1000.0,1000.0,True,True),
    (8,80,'Bedroom Light 1',11,5.0,0.0,False,True);

-- CREATE TABLE restaurants (
--     id   SERIAL PRIMARY KEY,
--     name TEXT NOT NULL
-- );
-- CREATE TABLE menu_items (
--     restaurant_id INTEGER NOT NULL REFERENCES restaurants(id),
--     id            INTEGER NOT NULL,
--     name          TEXT    NOT NULL,
--     price         NUMERIC(6, 2) NOT NULL,
--     PRIMARY KEY (restaurant_id, id)
-- );
-- INSERT INTO restaurants (id, name) VALUES
--     (1, 'Pizza Corner'),
--     (2, 'Burger Shed'),
--     (3, 'Noodle Bar');
-- INSERT INTO menu_items (restaurant_id, id, name, price) VALUES
--     (1, 1, 'Margherita', 8.5),
--     (1, 2, 'Prosciutto e funghi', 10.0),
--     (2, 1, 'Cheeseburger', 9.0),
--     (2, 2, 'Veggie burger', 8.5),
--     (3, 1, 'Pad thai', 11.0),
--     (3, 2, 'Ramen', 12.5);

