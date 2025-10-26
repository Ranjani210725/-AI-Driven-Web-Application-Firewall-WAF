import sqlite3
def init_db():
    conn = sqlite3.connect("Dashboard/waf.db")
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS attacks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip TEXT NOT NULL,
        attack_type TEXT NOT NULL,
        request TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        status TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

init_db()  # Call this once when app starts

from flask import Flask, render_template, jsonify, Response
from flask import Flask, request, redirect, send_from_directory
import sqlite3
import pandas as pd
import datetime
import os
import json
import datetime

timestamp = datetime.datetime.now()


# Initialize Flask app
app = Flask(__name__)

def detect_attack_type(payload):
    # Simple rule-based detection
    if "<script>" in payload or "' OR 1=1" in payload:
        return "XSS or SQL Injection"
    return "none"

@app.route('/process', methods=['POST'])
def process_request():
    ip = request.form.get('ip')
    payload = request.form.get('payload')
    attack_type = detect_attack_type(payload)
    status = "allowed" if attack_type == "none" else "blocked"

    # Log to DB
    conn = sqlite3.connect("Dashboard/waf.db")
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO attacks (ip, attack_type, request, timestamp, status)
        VALUES (?, ?, ?, ?, ?)
    """, (ip, attack_type, payload, datetime.datetime.now(), status))
    conn.commit()
    conn.close()

    # Redirect based on status
    #if status == "allowed":
    #    return send_from_directory("Dashboard", "allowed.html")
    #else:
    #    return send_from_directory("Dashboard", "blocked.html")
    #print(f"Redirecting to: {status}")
    if status == "allowed":
       return render_template("allowed.html")
    else:
       return render_template("blocked.html")

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(BASE_DIR)
BACKEND_DIR = os.path.join(ROOT_DIR, 'backend')
DB_PATH = os.path.join(BACKEND_DIR, 'database', 'waf.db')
LOGS_DIR = os.path.join(ROOT_DIR, 'logs')

# Route: Backend status

@app.route('/')
def status():
    
    return render_template('index.html')


# Route: Dashboard
@app.route('/dashboard')
def dashboard():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row

        attacks = pd.read_sql('SELECT * FROM attacks ORDER BY timestamp DESC LIMIT 50', conn)

        thirty_days_ago = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
        stats_query = '''
            SELECT strftime('%Y-%m-%d', timestamp) as date, COUNT(*) as count
            FROM attacks
            WHERE timestamp >= ?
            GROUP BY date
            ORDER BY date
        '''
        stats = pd.read_sql(stats_query, conn, params=[thirty_days_ago])

        if not stats.empty:
            date_range = pd.date_range(start=stats['date'].min(), end=datetime.datetime.now().strftime('%Y-%m-%d'))
            date_range_df = pd.DataFrame({'date': date_range.strftime('%Y-%m-%d')})
            stats = pd.merge(date_range_df, stats, on='date', how='left').fillna(0)
        else:
            today = datetime.datetime.now()
            date_range = pd.date_range(start=today - datetime.timedelta(days=30), end=today)
            stats = pd.DataFrame({'date': date_range.strftime('%Y-%m-%d'), 'count': [0] * len(date_range)})

        attack_types = pd.read_sql('SELECT attack_type, COUNT(*) as count FROM attacks GROUP BY attack_type ORDER BY count DESC', conn)
        top_ips = pd.read_sql('SELECT ip, COUNT(*) as count FROM attacks GROUP BY ip ORDER BY count DESC LIMIT 5', conn)

        try:
            log_path = os.path.join(LOGS_DIR, 'attack.log')
            attack_logs = []
            if os.path.exists(log_path):
                with open(log_path, 'r', encoding='utf-8') as f:
                    attack_logs = f.readlines()[-50:]
        except Exception as e:
            attack_logs = []
            print(f"Error reading attack log: {e}")

        conn.close()

        return render_template('dashboard.html',
                               attacks=attacks.to_dict('records'),
                               dates=stats['date'].tolist(),
                               counts=stats['count'].astype(int).tolist(),
                               attack_types=attack_types.to_dict('records'),
                               top_ips=top_ips.to_dict('records'),
                               attack_logs=attack_logs[-20:])

    except Exception as e:
        print(f"Dashboard error: {e}")
        return f"Error loading dashboard data: {str(e)}", 500

# Helper: Convert bytes to string
def convert_bytes(obj):
    if isinstance(obj, bytes):
        return obj.decode('utf-8', errors='replace')
    raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
@app.route('/allowed')
def allowed():
    return render_template('allowed.html')
@app.route('/blocked')
def blocked():
    return render_template('blocked.html')
@app.route('/api/logs')
def get_logs():
    conn = sqlite3.connect("Backend/waf.db")
    cursor = conn.cursor()
    cursor.execute("SELECT timestamp, ip, attack_type, request FROM attacks ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()

    logs = [
        f"[{row[0]}] {row[1]} | {row[2]} | {row[3]}"
        for row in rows
    ]
    return jsonify({"logs": logs})

# API: Real-time updates
@app.route('/api/updates')
def get_updates():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row

        attacks = pd.read_sql('SELECT * FROM attacks ORDER BY timestamp DESC LIMIT 50', conn)

        thirty_days_ago = (datetime.datetime.now() - datetime.timedelta(days=30)).strftime('%Y-%m-%d')
        stats_query = '''
            SELECT strftime('%Y-%m-%d', timestamp) as date, COUNT(*) as count
            FROM attacks
            WHERE timestamp >= ?
            GROUP BY date
            ORDER BY date
        '''
        stats = pd.read_sql(stats_query, conn, params=[thirty_days_ago])

        if not stats.empty:
            date_range = pd.date_range(start=stats['date'].min(), end=datetime.datetime.now().strftime('%Y-%m-%d'))
            date_range_df = pd.DataFrame({'date': date_range.strftime('%Y-%m-%d')})
            stats = pd.merge(date_range_df, stats, on='date', how='left').fillna(0)
        else:
            today = datetime.datetime.now()
            date_range = pd.date_range(start=today - datetime.timedelta(days=30), end=today)
            stats = pd.DataFrame({'date': date_range.strftime('%Y-%m-%d'), 'count': [0] * len(date_range)})

        attack_types = pd.read_sql('SELECT attack_type, COUNT(*) as count FROM attacks GROUP BY attack_type', conn)
        unique_ips = pd.read_sql('SELECT COUNT(DISTINCT ip) as count FROM attacks', conn)

        conn.close()

        result = {
            'stats': {
                'dates': stats['date'].tolist(),
                'counts': stats['count'].astype(int).tolist(),
                'attack_count': len(attacks),
                'type_count': len(attack_types),
                'ip_count': int(unique_ips['count'].iloc[0]) if not unique_ips.empty else 0
            },
            #'attacks': attacks.applymap(lambda x: x.decode('utf-8', errors='replace') if isinstance(x, bytes) else x).to_dict('records')
            'attacks': attacks.apply(lambda col: col.map(lambda x: x.decode('utf-8', errors='replace') if isinstance(x, bytes) else x)).to_dict('records')

        }

        response = Response(json.dumps(result, default=convert_bytes), content_type='application/json')
        response.cache_control.no_cache = True
        response.cache_control.no_store = True
        response.cache_control.must_revalidate = True
        return response

    except Exception as e:
        print(f"Error fetching updates: {e}")
        return jsonify({"error": f"Failed to fetch updates: {str(e)}"}), 500





# Run the app
if __name__ == "__main__":
    app.run(host='localhost', port=5000, debug=True)
