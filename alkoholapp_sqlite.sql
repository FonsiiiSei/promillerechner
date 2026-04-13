PRAGMA foreign_keys = OFF;
BEGIN TRANSACTION;

DROP TABLE IF EXISTS drinks_list;
DROP TABLE IF EXISTS profil;
DROP TABLE IF EXISTS users;

CREATE TABLE drinks_list (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    alkohol REAL NOT NULL,
    fuelmenge REAL NOT NULL
);

INSERT INTO drinks_list (id, name, alkohol, fuelmenge) VALUES
(4, 'Helles Bier', 5.6, 500),
(5, 'Chardonet Sekt', 8.9, 125),
(6, 'Vodi Bull', 8.0, 300),
(7, 'Aperol', 9.8, 250),
(8, 'Weißwein', 11.2, 200),
(9, 'Radler', 3.5, 500),
(10, 'Stroh 50', 50.0, 20),
(11, 'Jägermeister', 25.0, 125),
(12, 'Mojito', 18.6, 300),
(14, 'Whiskey', 10.0, 20),
(15, 'cuba Libre', 8.0, 300),
(16, 'Aperitiv', 8.6, 180),
(17, 'Pfeffi', 20.0, 20),
(18, 'klopfer', 18.0, 125),
(19, 'Aperol', 7.9, 150);

CREATE TABLE profil (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    vorname TEXT NOT NULL,
    nachname TEXT NOT NULL,
    useralter INTEGER NOT NULL,
    geschlecht TEXT NOT NULL,
    gewicht REAL NOT NULL
);

INSERT INTO profil (user_id, vorname, nachname, useralter, geschlecht, gewicht) VALUES
(1, 'Jonas', 'Seidl', 22, 'm', 71),
(2, 'Markus', 'Bauer', 55, 'm', 81),
(3, 'Lina', 'Grün', 32, 'w', 66),
(4, 'Simon', 'Peters', 22, 'm', 88),
(5, 'Sandra', 'Bauschner', 65, 'w', 78);

CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL
);

DELETE FROM sqlite_sequence WHERE name IN ('drinks_list', 'profil', 'users');
INSERT INTO sqlite_sequence (name, seq) VALUES ('drinks_list', 19);
INSERT INTO sqlite_sequence (name, seq) VALUES ('profil', 5);
INSERT INTO sqlite_sequence (name, seq) VALUES ('users', 0);

COMMIT;
PRAGMA foreign_keys = ON;
