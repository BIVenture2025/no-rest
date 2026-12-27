"""kql.py - run KQL against the Eventhouse with your own sign-in."""
import re, fab
def target():
    if "kql_uri" not in fab.IDS:
        st, b, _ = fab.call("GET", fab.FAB + "workspaces/%s/kqlDatabases/%s" % (fab.IDS["workspace"], fab.IDS["kqldb"])); fab.IDS["kql_uri"] = b["properties"]["queryServiceUri"]; fab.IDS["kql_db"] = b["displayName"]; fab.save_ids()
    return fab.IDS["kql_uri"], fab.IDS["kql_db"]
def run(csl, mgmt=None):
    uri, db = target(); mgmt = csl.lstrip().startswith(".") if mgmt is None else mgmt
    st, b, _ = fab.call("POST", uri + ("/v1/rest/mgmt" if mgmt else "/v1/rest/query"), {"db": db, "csl": csl, "properties": {"Options": {"servertimeout": "00:10:00", "notruncation": True}}}, res=uri)
    if st != 200: raise SystemExit("KQL %s: %s" % (st, str(b)[:1500]))
    t = b["Tables"][0]; return [c["ColumnName"] for c in t["Columns"]], t["Rows"]
def script(path):
    for part in re.split(r"(?m)^//----\s*$", open(path, encoding="utf-8").read()):
        body = "\n".join(l for l in part.splitlines() if not l.startswith("//")).strip()
        if body: run(body, True); print("done:", body[:90].replace("\n", " "))
