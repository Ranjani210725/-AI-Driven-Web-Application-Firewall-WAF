import sqlite3
conn = sqlite3.connect("Backend/waf.db")
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM attacks")
print("Attack count:", cursor.fetchone()[0])
conn.close()
