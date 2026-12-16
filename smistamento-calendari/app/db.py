import os
import sqlite3
from flask import g

DB_PATH = os.environ.get("DB_PATH", os.path.join(os.path.dirname(__file__), "data", "smistamento.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS utenti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    nome TEXT NOT NULL,
    telefono TEXT,
    password_hash TEXT NOT NULL,
    ruolo TEXT NOT NULL DEFAULT 'delegato',        -- admin | delegato
    stato TEXT NOT NULL DEFAULT 'in_attesa',       -- in_attesa | attivo | disattivato
    reparto_richiesto TEXT,
    creato_il TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS utenti_reparti (
    utente_id INTEGER NOT NULL REFERENCES utenti(id) ON DELETE CASCADE,
    sede TEXT NOT NULL,
    PRIMARY KEY (utente_id, sede)
);
CREATE TABLE IF NOT EXISTS iscritti (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    matricola TEXT UNIQUE NOT NULL,
    numero INTEGER,
    cognome TEXT, nome TEXT, qualifica TEXT, sede TEXT,
    sindacato TEXT, trattenuta REAL,
    attivo INTEGER NOT NULL DEFAULT 1,
    elenco TEXT,
    aggiornato_il TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE INDEX IF NOT EXISTS ix_iscritti_sede ON iscritti(sede);
CREATE TABLE IF NOT EXISTS consegne (
    matricola TEXT PRIMARY KEY,
    consegnato_il TEXT NOT NULL DEFAULT (datetime('now','localtime')),
    consegnato_da INTEGER REFERENCES utenti(id),
    nota TEXT
);
CREATE TABLE IF NOT EXISTS importazioni (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    titolo TEXT, file TEXT, righe INTEGER, nuovi INTEGER, usciti INTEGER,
    utente_id INTEGER REFERENCES utenti(id),
    creato_il TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
CREATE TABLE IF NOT EXISTS registro (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    utente_id INTEGER, azione TEXT, dettaglio TEXT,
    creato_il TEXT NOT NULL DEFAULT (datetime('now','localtime'))
);
"""


def connect():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    con.execute("PRAGMA journal_mode = WAL")
    return con


def get_db():
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    con = connect()
    con.executescript(SCHEMA)
    con.commit()
    con.close()


def log(utente_id, azione, dettaglio=""):
    db = get_db()
    db.execute("INSERT INTO registro (utente_id, azione, dettaglio) VALUES (?,?,?)",
               (utente_id, azione, dettaglio))
