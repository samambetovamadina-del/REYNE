import sqlite3

DB_NAME = "reyne.db"

connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()

try:
    cursor.execute("PRAGMA foreign_keys = OFF")

    cursor.execute("""
        CREATE TABLE appointments_new (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            client_name VARCHAR(100) NOT NULL,
            phone VARCHAR(20) NOT NULL,
            service_id INTEGER,
            service_name VARCHAR(150),
            appointment_date DATETIME NOT NULL,
            comment TEXT,
            status VARCHAR(30),
            created_at DATETIME,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(service_id) REFERENCES services(id) ON DELETE SET NULL
        )
    """)

    cursor.execute("""
        INSERT INTO appointments_new (
            id, user_id, client_name, phone,
            service_id, service_name,
            appointment_date, comment, status, created_at
        )
        SELECT
            a.id,
            a.user_id,
            a.client_name,
            a.phone,
            a.service_id,
            s.name,
            a.appointment_date,
            a.comment,
            a.status,
            a.created_at
        FROM appointments a
        LEFT JOIN services s ON a.service_id = s.id
    """)

    cursor.execute("DROP TABLE appointments")
    cursor.execute("ALTER TABLE appointments_new RENAME TO appointments")

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS ix_appointments_id
        ON appointments(id)
    """)

    connection.commit()
    print("Миграция успешно выполнена!")

except Exception as error:
    connection.rollback()
    print("Ошибка миграции:", error)

finally:
    cursor.execute("PRAGMA foreign_keys = ON")
    connection.close()