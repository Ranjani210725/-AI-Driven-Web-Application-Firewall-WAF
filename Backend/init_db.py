import sqlite3

db_path = "Backend/waf.db"  # Adjust path if needed
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS attacks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT,
    request TEXT,
    attack_type TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    confid REAL
)
''')

conn.commit()
conn.close()
print("✅ Database initialized with 'attacks' table.")
