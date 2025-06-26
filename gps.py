from flask import Flask, jsonify
from flask_socketio import SocketIO, emit
from flask_cors import CORS
from datetime import datetime
import psycopg2.extras
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
CORS(app)
socketio = SocketIO(app, cors_allowed_origins='*')

# Example database connection
def getcursor():
    conn = psycopg2.connect(
        host="183.182.125.245",
        database="odg_test",
        user="postgres",
        password="od@2022",
        port="5432"
    )
    return conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor), conn

@app.route('/api/gps/realtime')
def realtime_gps():
    cur, conn = getcursor()
    cur.execute("""
        SELECT imei, MAX(gps_time) as gps_time, 
            (array_agg(lat ORDER BY gps_time DESC))[1] as lat,
            (array_agg(lng ORDER BY gps_time DESC))[1] as lng
        FROM odg_vansale_gps
        GROUP BY imei
    """)
    rows = cur.fetchall()
    result = []
    for row in rows:
        imei = row['imei']
        cur.execute("""
            SELECT lat, lng FROM odg_vansale_gps
            WHERE imei = %s ORDER BY gps_time DESC LIMIT 10
        """, (imei,))
        history = cur.fetchall()
        result.append({
            'imei': imei,
            'name': f'Driver {imei[-4:]}',
            'gps_time': row['gps_time'].isoformat(),
            'lat': row['lat'],
            'lng': row['lng'],
            'route': history
        })
    cur.close()
    conn.close()
    return jsonify(result)

# ✅ Emit to frontend every 5s
def emit_realtime_gps():
    while True:
        try:
            cur, conn = getcursor()
            cur.execute("""
                SELECT imei, MAX(gps_time) as gps_time, 
                    (array_agg(lat ORDER BY gps_time DESC))[1] as lat,
                    (array_agg(lng ORDER BY gps_time DESC))[1] as lng
                FROM odg_vansale_gps
                GROUP BY imei
            """)
            rows = cur.fetchall()
            for row in rows:
                imei = row['imei']
                cur.execute("""
                    SELECT lat, lng FROM odg_vansale_gps
                    WHERE imei = %s ORDER BY gps_time DESC LIMIT 10
                """, (imei,))
                history = cur.fetchall()

                socketio.emit('gps_update', {
                    'imei': imei,
                    'name': f'Driver {imei[-4:]}',
                    'gps_time': row['gps_time'].isoformat(),
                    'lat': row['lat'],
                    'lng': row['lng'],
                    'route': history
                })

            cur.close()
            conn.close()
        except Exception as e:
            print('Error emitting GPS:', e)
        time.sleep(5)

# Start background emit thread
@socketio.on('connect')
def handle_connect():
    print('Client connected ✅')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected ❌')

if __name__ == '__main__':
    import threading
    threading.Thread(target=emit_realtime_gps).start()
    socketio.run(app, host='0.0.0.0', port=5001)
