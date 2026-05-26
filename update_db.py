import sqlite3

DB_NAME = "traffic_logs.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

# Add 'class' column if it doesn't exist
try:
    cursor.execute("ALTER TABLE traffic ADD COLUMN class TEXT")
    print("[DB] 'class' column added successfully")
except sqlite3.OperationalError as e:
    print("[DB] Error or column already exists:", e)

conn.commit()
conn.close()
