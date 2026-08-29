import sqlite3


DB_NAME = "ransomware_logs.db"


# =============================================================
# Create database
# =============================================================

def init_db():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            time TEXT,

            score INTEGER,

            level TEXT,

            reason TEXT

        )
    """)

    connection.commit()
    connection.close()


# =============================================================
# Save alert
# =============================================================

def save_alert(time, score, level, reason):

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO alerts
        (
            time,
            score,
            level,
            reason
        )
        VALUES (?, ?, ?, ?)
    """, (
        time,
        score,
        level,
        reason
    ))

    connection.commit()
    connection.close()


# =============================================================
# Get previous alerts
# =============================================================

def get_alerts():

    connection = sqlite3.connect(DB_NAME)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            time,
            score,
            level,
            reason
        FROM alerts
        ORDER BY id DESC
        LIMIT 50
    """)

    data = cursor.fetchall()

    connection.close()

    return data