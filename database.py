"""
Modul database untuk aplikasi tabungan
Menggunakan SQLite untuk penyimpanan data dengan connection pooling
"""

import sqlite3
import os
import threading
from datetime import datetime
from contextlib import contextmanager

class Database:
    def __init__(self, db_name="savings.db"):
        self.db_name = db_name
        self._local = threading.local()
        self.init_db()

    @contextmanager
    def get_connection(self):
        """Mendapatkan koneksi database dengan context manager"""
        if not hasattr(self._local, 'connection'):
            self._local.connection = sqlite3.connect(
                self.db_name,
                check_same_thread=False
            )
            self._local.connection.row_factory = sqlite3.Row

        try:
            yield self._local.connection
            self._local.connection.commit()
        except Exception as e:
            self._local.connection.rollback()
            raise e

    def get_cursor(self):
        """Mendapatkan cursor dari koneksi"""
        with self.get_connection() as conn:
            return conn.cursor()

    def init_db(self):
        """Menginisialisasi database dan tabel jika belum ada"""
        if not os.path.exists(self.db_name):
            print(f"Membuat database baru: {self.db_name}")

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Tabel untuk menyimpan data tabungan
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS savings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    target_amount REAL DEFAULT 0,
                    current_amount REAL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabel untuk menyimpan riwayat transaksi
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    savings_id INTEGER,
                    type TEXT NOT NULL CHECK(type IN ('debit', 'credit')),
                    amount REAL NOT NULL,
                    description TEXT,
                    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (savings_id) REFERENCES savings (id)
                )
            ''')

            # Indeks untuk mempercepat query
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_savings_id ON transactions(savings_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions(transaction_date)')

    def add_savings(self, name, target_amount=0):
        """Menambahkan tabungan baru"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO savings (name, target_amount) VALUES (?, ?)",
                (name, target_amount)
            )
            return cursor.lastrowid

    def get_all_savings(self):
        """Mendapatkan semua data tabungan"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM savings ORDER BY created_at DESC")
            return cursor.fetchall()

    def get_savings_by_id(self, savings_id):
        """Mendapatkan tabungan berdasarkan ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM savings WHERE id = ?", (savings_id,))
            return cursor.fetchone()

    def update_savings(self, savings_id, name=None, target_amount=None, current_amount=None):
        """Memperbarui data tabungan"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            updates = []
            params = []

            if name is not None:
                updates.append("name = ?")
                params.append(name)

            if target_amount is not None:
                updates.append("target_amount = ?")
                params.append(target_amount)

            if current_amount is not None:
                updates.append("current_amount = ?")
                params.append(current_amount)

            if updates:
                params.append(savings_id)
                query = f"UPDATE savings SET {', '.join(updates)} WHERE id = ?"
                cursor.execute(query, params)
                return cursor.rowcount
            return 0

    def delete_savings(self, savings_id):
        """Menghapus tabungan dan semua transaksinya"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Hapus transaksi terkait terlebih dahulu
            cursor.execute("DELETE FROM transactions WHERE savings_id = ?", (savings_id,))

            # Hapus tabungan
            cursor.execute("DELETE FROM savings WHERE id = ?", (savings_id,))

            return cursor.rowcount

    def add_transaction(self, savings_id, transaction_type, amount, description=""):
        """Menambahkan transaksi (kredit/debit)"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            try:
                # Mulai transaksi
                conn.execute("BEGIN TRANSACTION")

                # Tambahkan transaksi
                cursor.execute(
                    """INSERT INTO transactions 
                       (savings_id, type, amount, description) 
                       VALUES (?, ?, ?, ?)""",
                    (savings_id, transaction_type, amount, description)
                )
                transaction_id = cursor.lastrowid

                # Update jumlah tabungan saat ini
                if transaction_type == 'credit':
                    cursor.execute(
                        """UPDATE savings 
                           SET current_amount = current_amount + ? 
                           WHERE id = ?""",
                        (amount, savings_id)
                    )
                else:  # debit
                    cursor.execute(
                        """UPDATE savings 
                           SET current_amount = current_amount - ? 
                           WHERE id = ?""",
                        (amount, savings_id)
                    )

                # Commit transaksi
                conn.commit()
                return transaction_id

            except Exception as e:
                conn.rollback()
                raise e

    def get_transactions_by_savings(self, savings_id):
        """Mendapatkan semua transaksi untuk tabungan tertentu"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT * FROM transactions 
                   WHERE savings_id = ? 
                   ORDER BY transaction_date DESC""",
                (savings_id,)
            )
            return cursor.fetchall()

    def get_all_transactions(self):
        """Mendapatkan semua transaksi dari semua tabungan"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT t.*, s.name as savings_name 
                   FROM transactions t
                   LEFT JOIN savings s ON t.savings_id = s.id
                   ORDER BY t.transaction_date DESC"""
            )
            return cursor.fetchall()

    def get_summary(self):
        """Mendapatkan ringkasan total tabungan"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Total tabungan saat ini
            cursor.execute("SELECT COALESCE(SUM(current_amount), 0) FROM savings")
            total_current = cursor.fetchone()[0]

            # Total target tabungan
            cursor.execute("SELECT COALESCE(SUM(target_amount), 0) FROM savings")
            total_target = cursor.fetchone()[0]

            # Jumlah tabungan
            cursor.execute("SELECT COUNT(*) FROM savings")
            count = cursor.fetchone()[0]

            return {
                'total_current': total_current,
                'total_target': total_target,
                'count': count
            }

    def close_connection(self):
        """Menutup koneksi database"""
        if hasattr(self._local, 'connection'):
            self._local.connection.close()
            delattr(self._local, 'connection')