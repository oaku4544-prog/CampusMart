import sqlite3
import hashlib
import secrets
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "campusmart.db"

def koneksi():
    return sqlite3.connect(DB_PATH)

def buat_tabel():
    conn = koneksi()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            created_at TEXT
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            kategori TEXT NOT NULL,
            harga INTEGER NOT NULL,
            kondisi TEXT NOT NULL,
            deskripsi TEXT,
            penjual TEXT NOT NULL,
            whatsapp TEXT NOT NULL,
            status TEXT DEFAULT 'Tersedia',
            foto TEXT,
            created_at TEXT,
            user_id INTEGER REFERENCES users(id)
        )
    """)
    cursor.execute("PRAGMA table_info(produk)")
    cols = [row[1] for row in cursor.fetchall()]
    for col, typ in {"foto":"TEXT","created_at":"TEXT","user_id":"INTEGER"}.items():
        if col not in cols:
            cursor.execute(f"ALTER TABLE produk ADD COLUMN {col} {typ}")
    conn.commit()
    conn.close()

def buat_akun(nama, email, password):
    conn = koneksi()
    cursor = conn.cursor()
    salt = secrets.token_hex(16)
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 200000).hex()
    waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        cursor.execute("""INSERT INTO users (nama,email,password_hash,password_salt,created_at)
                          VALUES (?,?,?,?,?)""",
                       (nama.strip(), email.lower().strip(), hashed, salt, waktu))
        conn.commit()
        result = (cursor.lastrowid, nama.strip(), email.lower().strip())
        conn.close()
        return True, result
    except sqlite3.IntegrityError:
        conn.close()
        return False, "Email sudah terdaftar."

def verifikasi_login(email, password):
    conn = koneksi()
    cursor = conn.cursor()
    cursor.execute("""SELECT id,nama,email,password_hash,password_salt FROM users WHERE email=?""",
                   (email.lower().strip(),))
    akun = cursor.fetchone()
    conn.close()
    if akun is None:
        return None
    hashed = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(akun[4]), 200000).hex()
    return (akun[0], akun[1], akun[2]) if secrets.compare_digest(hashed, akun[3]) else None

def pindahkan_produk_lama(user_id):
    # Produk lama tanpa pemilik yang tercatat tidak otomatis diklaim akun yang login.
    return 0
