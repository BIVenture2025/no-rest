"""replay.py <csv> <from> <to> <speed> - plays recorded readings into the Eventstream, as the machine would send them, only faster."""
import csv, datetime as dt, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fab, site; sys.path.append(site.getusersitepackages())
from azure.eventhub import EventData, EventHubProducerClient, TransportType
C = "row_no reading_time tp2 tp3 h1 dv_pressure reservoirs oil_temperature motor_current comp dv_electric towers mpg lps pressure_switch oil_level caudal_impulses".split()
path, a, b, speed = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); rows = []
with open(path, newline="") as f:
    r = csv.reader(f); next(r)
    for x in r:
        if a <= x[1] <= b: rows.append({c: (v if c == "reading_time" else int(v) if c == "row_no" else float(v)) for c, v in zip(C, x)})
u = fab.FAB + "workspaces/%s/eventstreams/%s/" % (fab.IDS["workspace"], fab.IDS["eventstream"]); s, t, _ = fab.call("GET", u + "topology"); s, k, _ = fab.call("GET", u + "sources/%s/connection" % t["sources"][0]["id"])
now = lambda: dt.datetime.now(dt.timezone.utc); T = lambda s: dt.datetime.strptime(s, "%Y-%m-%d %H:%M:%S"); z = T(rows[0]["reading_time"]); rid = now().strftime("R%m%d%H%M%S"); p = EventHubProducerClient.from_connection_string(k["accessKeys"]["primaryConnectionString"], transport_type=TransportType.AmqpOverWebsocket); t0 = time.time(); n = 0; i = 0; mark = {}
with p:
    while i < len(rows):
        due = [];
        while i < len(rows) and (T(rows[i]["reading_time"]) - z).total_seconds() / speed <= time.time() - t0: due.append(rows[i]); i += 1
        if due:
            q = p.create_batch(); s_ = now().isoformat()
            for d in due: q.add(EventData(json.dumps(dict(d, sent_at=s_, replay_id=rid)))); mark.setdefault(d["reading_time"][:16], s_)
            p.send_batch(q); n += len(due)
        time.sleep(.25)
print(json.dumps({"replay": rid, "sent": n, "rows": len(rows), "seconds": round(time.time() - t0, 1), "speed": speed, "sent_1440": mark.get("2020-07-15 14:40"), "sent_1720": mark.get("2020-07-15 17:20")}))
