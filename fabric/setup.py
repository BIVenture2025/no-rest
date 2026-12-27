"""setup.py <MetroPT3 csv> - Eventhouse in the factory workspace, raw file in the lakehouse, all readings into KQL, both checked."""
import gzip, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fab, kql
WS, LH = fab.IDS["workspace"], fab.IDS["lakehouse"]; EH = "EH_Factory"; RAW = "Files/raw/uci_791/MetroPT3.csv.gz"
eh = fab.item(EH, "Eventhouse")
if not eh:
    st, b = fab.lro(*fab.call("POST", fab.FAB + "workspaces/%s/eventhouses" % WS, {"displayName": EH, "description": "Factory floor: readings as they arrive."})); print("eventhouse", st, str(b)[:300]); time.sleep(10); eh = fab.item(EH, "Eventhouse")
for _ in range(12):
    db = fab.item(EH, "KQLDatabase")
    if db: break
    time.sleep(10)
fab.IDS.update(eventhouse=eh, kqldb=db); fab.save_ids(); print("ids", eh, db)
def put_big(b, remote, n=40_000_000):
    u = fab.onelake(remote); h = {"x-ms-version": "2023-11-03"}; r = [fab.call("PUT", u + "?resource=file", data=b"", res=fab.RES_ST, raw=True, headers=dict(h, **{"Content-Length": "0"}))[0]]
    for i in range(0, len(b), n): r.append(fab.call("PATCH", u + "?action=append&position=%d" % i, data=b[i:i + n], res=fab.RES_ST, raw=True, headers=dict(h, **{"Content-Type": "application/octet-stream"}))[0])
    r.append(fab.call("PATCH", u + "?action=flush&position=%d" % len(b), data=b"", res=fab.RES_ST, raw=True, headers=dict(h, **{"Content-Length": "0"}))[0]); return r
raw = gzip.compress(open(sys.argv[1], "rb").read(), 6, mtime=0); print("gz", len(raw), put_big(raw, RAW))
kql.script(os.path.join(H, "rest.kql"))
print("streaming", kql.run(".show table compressor_live policy streamingingestion", True)[1][0][:3])
kql.run(".clear table compressor_reading data", True); t = time.time()
cols, rows = kql.run(".ingest into table compressor_reading (h'https://onelake.dfs.fabric.microsoft.com/%s/%s/%s;impersonate') with (format='csv', ignoreFirstRecord=true)" % (WS, LH, RAW), True); print("ingest", round(time.time() - t), "s", rows[:3])
print(kql.run("compressor_reading | summarize n = count(), a = min(reading_time), b = max(reading_time), tp3 = avg(tp3), nulls = countif(isnull(tp3) or isnull(comp))"))
