import sqlite3
import numpy as np
from sklearn.ensemble import IsolationForest

DB = "database.db"

# -------------------------------
# GLOBAL ANOMALY (OLD)
# -------------------------------
def detect_anomalies():

    con = sqlite3.connect(DB)

    key_count = con.execute(
        "SELECT COUNT(*) FROM key_logs"
    ).fetchone()[0]

    mouse_count = con.execute(
        "SELECT COUNT(*) FROM mouse_logs"
    ).fetchone()[0]

    net_count = con.execute(
        "SELECT COUNT(*) FROM network_logs"
    ).fetchone()[0]

    con.close()

    data = np.array([[key_count, mouse_count, net_count]])

    model = IsolationForest(contamination=0.1)
    model.fit(data)

    pred = model.predict(data)

    return pred[0] == -1


# -------------------------------
# APP LEVEL BEHAVIOUR ANOMALY
# -------------------------------
def detect_behavior_anomaly():

    con = sqlite3.connect(DB)

    rows = con.execute("""
    SELECT 
        k.window,
        COUNT(k.key),
        (SELECT COUNT(*) FROM mouse_logs m WHERE m.window = k.window),
        (SELECT COUNT(*) FROM network_logs n WHERE n.app LIKE '%' || k.window || '%')
    FROM key_logs k
    GROUP BY k.window
    """).fetchall()

    con.close()

    if len(rows) < 2:
        return []

    data = []
    apps = []

    for r in rows:
        apps.append(r[0])
        data.append([r[1], r[2], r[3]])

    data = np.array(data)

    model = IsolationForest(contamination=0.2)
    preds = model.fit_predict(data)

    anomalies = []

    for i, p in enumerate(preds):
        if p == -1:
            anomalies.append(apps[i])

    return anomalies
