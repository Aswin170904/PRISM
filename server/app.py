from flask import Flask, request, render_template
import sqlite3
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE_DIR, "database.db")


# ================= DATABASE =================

def connect_db():
    return sqlite3.connect(DB, check_same_thread=False)


def create_tables():

    con = connect_db()
    cur = con.cursor()

    cur.execute("""CREATE TABLE IF NOT EXISTS key_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, window TEXT, key TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS mouse_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, x INTEGER, y INTEGER,
    button TEXT, window TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS device_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, device_name TEXT, event TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS sound_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, app TEXT, status TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS screen_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, app TEXT, event TEXT)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS network_logs(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, app TEXT, remote_ip TEXT, port INTEGER)""")

    cur.execute("""CREATE TABLE IF NOT EXISTS alerts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id TEXT,
    time TEXT, message TEXT)""")

    con.commit()
    con.close()


create_tables()

# ================= ROUTES =================

@app.route("/keylog", methods=["POST"])
def keylog():
    data = request.json
    con = connect_db()
    con.execute("INSERT INTO key_logs(client_id,time,window,key) VALUES(?,?,?,?)",
                (data["client_id"], data["time"], data["window"], data["key"]))
    con.commit()
    con.close()
    return "OK"


@app.route("/mouselog", methods=["POST"])
def mouselog():
    data = request.json
    con = connect_db()
    con.execute("INSERT INTO mouse_logs(client_id,time,x,y,button,window) VALUES(?,?,?,?,?,?)",
                (data["client_id"], data["time"], data["x"], data["y"], data["button"], data["window"]))
    con.commit()
    con.close()
    return "OK"


@app.route("/devicelog", methods=["POST"])
def devicelog():
    data = request.json
    con = connect_db()
    con.execute("INSERT INTO device_logs(client_id,time,device_name,event) VALUES(?,?,?,?)",
                (data["client_id"], data["time"], data["device_name"], data["event"]))
    con.commit()
    con.close()
    return "OK"


@app.route("/soundlog", methods=["POST"])
def soundlog():
    data = request.json
    con = connect_db()
    con.execute("INSERT INTO sound_logs(client_id,time,app,status) VALUES(?,?,?,?)",
                (data["client_id"], data["time"], data["app"], data["status"]))
    con.commit()
    con.close()
    return "OK"


@app.route("/screenlog", methods=["POST"])
def screenlog():
    data = request.json
    con = connect_db()

    con.execute("INSERT INTO screen_logs(client_id,time,app,event) VALUES(?,?,?,?)",
                (data["client_id"], data["time"], data["app"], data["event"]))

    alert = f"{data['client_id']} → Screen capture: {data['app']}"
    con.execute("INSERT INTO alerts(client_id,time,message) VALUES(?,?,?)",
                (data["client_id"], data["time"], alert))

    con.commit()
    con.close()
    return "OK"


@app.route("/networklog", methods=["POST"])
def networklog():
    data = request.json
    con = connect_db()
    con.execute("INSERT INTO network_logs(client_id,time,app,remote_ip,port) VALUES(?,?,?,?,?)",
                (data["client_id"], data["time"], data["app"], data["remote_ip"], data["port"]))
    con.commit()
    con.close()
    return "OK"


# ================= DASHBOARD =================

@app.route("/")
def dashboard():

    con = connect_db()

    clients = con.execute("SELECT DISTINCT client_id FROM key_logs").fetchall()

    # LIVE DATA
    key_live = con.execute("SELECT time,window,key FROM key_logs ORDER BY id DESC LIMIT 20").fetchall()[::-1]
    mouse_live = con.execute("SELECT time,window,x,y,button FROM mouse_logs ORDER BY id DESC LIMIT 20").fetchall()[::-1]

    # OTHER LOGS
    devices = con.execute("SELECT * FROM device_logs ORDER BY id DESC LIMIT 10").fetchall()
    sounds = con.execute("SELECT * FROM sound_logs ORDER BY id DESC LIMIT 10").fetchall()
    networks = con.execute("SELECT * FROM network_logs ORDER BY id DESC LIMIT 10").fetchall()
    screens = con.execute("SELECT * FROM screen_logs ORDER BY id DESC LIMIT 10").fetchall()
    alerts = con.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 10").fetchall()

    # GRAPHS
    click_data = con.execute("SELECT window,COUNT(*) FROM mouse_logs GROUP BY window").fetchall()
    time_data = con.execute("SELECT window,COUNT(*)*2 FROM key_logs GROUP BY window").fetchall()

    con.close()

    return render_template(
        "dashboard.html",
        clients=clients,
        key_live=key_live,
        mouse_live=mouse_live,
        devices=devices,
        sounds=sounds,
        networks=networks,
        screens=screens,
        alerts=alerts,
        click_data=click_data,
        time_data=time_data
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
