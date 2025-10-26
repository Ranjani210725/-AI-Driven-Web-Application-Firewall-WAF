import sqlite3

conn = sqlite3.connect("Backend/waf.db")
cursor = conn.cursor()

cursor.execute("""
INSERT INTO attacks (ip, attack_type, request, timestamp)
VALUES ('192.168.1.100', 'SQL Injection', "id=1' OR '1'='1", '2025-10-26 15:32:00')
""")

conn.commit()
conn.close()
print("✅ Test attack inserted.")
