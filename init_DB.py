import sqlite3

conn = sqlite3.connect("alkoholapp.db")

with open("alkoholapp_sqlite.sql", "r", encoding="utf-8") as f:
    conn.executescript(f.read())

conn.close()

print("DB erstellt")