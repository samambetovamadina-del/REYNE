
import sqlite3

DATABASE = "reyne.db"

conn = sqlite3.connect(DATABASE)
conn.execute("PRAGMA foreign_keys = OFF")

try:
    columns = [
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(appointments)"
        ).fetchall()
    ]

    if "client_name" in columns and "phone" in columns:
        print("Миграция уже выполнена.")
    else:
        conn.execute("BEGIN")

        conn.execute("""
            CREATE TABLE appointments_new (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                client_name VARCHAR(100) NOT NULL,
                phone VARCHAR(20) NOT NULL,
                service_id INTEGER NOT NULL,
                appointment_date DATETIME NOT NULL,
                comment TEXT,
                status VARCHAR(30) DEFAULT 'pending',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id),
                FOREIGN KEY(service_id) REFERENCES services(id)
            )
        """)

        conn.execute("""
            INSERT INTO appointments_new (
                id,
                user_id,
                client_name,
                phone,
                service_id,
                appointment_date,
                comment,
                status,
                created_at
            )
            SELECT
                a.id,
                a.user_id,
                COALESCE(u.name, 'Существующий клиент'),
                '',
                a.service_id,
                a.appointment_date,
                a.comment,
                a.status,
                a.created_at
            FROM appointments a
            LEFT JOIN users u ON a.user_id = u.id
        """)

        conn.execute("DROP TABLE appointments")

        conn.execute("""
            ALTER TABLE appointments_new
            RENAME TO appointments
        """)

        conn.commit()

        print("Миграция успешно выполнена!")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
