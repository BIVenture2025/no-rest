"""fab.py - Fabric and Power BI REST helpers with your own Azure CLI sign-in.

The ids of your workspace and lakehouse go into ids.json beside this file.
"""
import base64
import glob
import hashlib
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ENGINE_ROOT = os.path.dirname(os.path.dirname(ROOT))
FAB, PBI = "https://api.fabric.microsoft.com/v1/", "https://api.powerbi.com/v1.0/myorg/"
RES_FAB, RES_PBI, RES_ST = "https://api.fabric.microsoft.com", "https://analysis.windows.net/powerbi/api", "https://storage.azure.com"
az = "az.cmd" if os.name == "nt" else "az"
TOK = {}
IDS_PATH = os.path.join(HERE, "ids.json")
IDS = json.load(open(IDS_PATH, encoding="utf-8")) if os.path.exists(IDS_PATH) else {}


def save_ids():
    json.dump(IDS, open(IDS_PATH, "w", encoding="utf-8"), indent=1)


def tok(res):
    if res not in TOK or TOK[res][1] - time.time() < 600:
        j = json.loads(subprocess.run([az, "account", "get-access-token", "--resource", res, "-o", "json"], capture_output=True, text=True,
                                      timeout=120).stdout)
        TOK[res] = (j["accessToken"], float(j.get("expires_on") or time.time() + 900))
    return TOK[res][0]


def call(method, url, body=None, res=RES_FAB, raw=False, data=None, headers=None):
    payload = data if data is not None else (None if body is None else json.dumps(body).encode())
    for attempt in range(8):
        r = urllib.request.Request(url, data=payload, method=method)
        r.add_header("Authorization", "Bearer " + tok(res))
        if data is None:
            r.add_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            r.add_header(k, v)
        try:
            with urllib.request.urlopen(r, timeout=300) as resp:
                b = resp.read()
                if raw:
                    return resp.status, b, dict(resp.headers)
                t = b.decode("utf-8-sig") or "{}"
                return resp.status, (json.loads(t) if t.strip()[:1] in "{[" else t), dict(resp.headers)
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 7:
                time.sleep(int(e.headers.get("Retry-After", "20") or 20))
                continue
            return e.code, e.read().decode("utf-8", "replace")[:3000], dict(e.headers)
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            never_sent = any(x in str(e) for x in ("10060", "10061", "getaddrinfo"))
            if attempt < 7 and (method == "GET" or never_sent):        # a write repeats only when nothing reached the server
                time.sleep(min(60, 5 * (attempt + 1)))
                continue
            raise


def lro(st, body, hdr):
    if st != 202:
        return st, body
    loc = hdr.get("Location") or hdr.get("location")
    if not loc:
        return st, body
    for _ in range(240):
        time.sleep(int(hdr.get("Retry-After", 5) or 5))
        st, body, _h = call("GET", loc)
        s = body.get("status") if isinstance(body, dict) else None
        if s == "Succeeded":
            st2, r2, _ = call("GET", loc.rstrip("/") + "/result")
            return (200, r2) if st2 == 200 else (200, body)
        if s == "Failed":
            return 500, body
    return 408, "LRO timeout"


def item(name, typ, ws=None):
    st, b, _ = call("GET", FAB + "workspaces/%s/items?type=%s" % (ws or IDS["workspace"], typ))
    for it in (b.get("value", []) if isinstance(b, dict) else []):
        if it["displayName"] == name:
            return it["id"]
    return None


def parts_from(folder, skip=(".platform",)):
    out = []
    for p in sorted(glob.glob(os.path.join(folder, "**", "*"), recursive=True)):
        if os.path.isfile(p):
            rel = os.path.relpath(p, folder).replace("\\", "/")
            if rel in skip or rel.endswith(".pyc") or "__pycache__" in rel:
                continue
            out.append({"path": rel, "payload": base64.b64encode(open(p, "rb").read()).decode(), "payloadType": "InlineBase64"})
    return out


def upsert(name, typ, folder=None, fmt=None, desc="", parts=None):
    parts = parts if parts is not None else parts_from(folder)
    d = {"parts": parts}
    if fmt:
        d["format"] = fmt
    ws = IDS["workspace"]
    iid = item(name, typ)
    if iid:
        st, b = lro(*call("POST", FAB + "workspaces/%s/items/%s/updateDefinition" % (ws, iid), {"definition": d}))
        return iid, "updated", st, b, len(parts)
    st, b = lro(*call("POST", FAB + "workspaces/%s/items" % ws, {"displayName": name, "type": typ, "description": desc, "definition": d}))
    iid = (b.get("id") if isinstance(b, dict) else None) or item(name, typ)
    return iid, "created", st, b, len(parts)


def run_job(iid, jobtype, limit=3600, params=None):
    body = {"executionData": {"parameters": params}} if params else {}
    st, b, h = call("POST", FAB + "workspaces/%s/items/%s/jobs/instances?jobType=%s" % (IDS["workspace"], iid, jobtype), body)
    if st not in (200, 202):
        return {"submit": st, "error": b}
    loc = h.get("Location") or h.get("location")
    t0 = time.time()
    while time.time() - t0 < limit:
        time.sleep(15)
        s, b, _ = call("GET", loc)
        if isinstance(b, dict) and b.get("status") in ("Completed", "Failed", "Cancelled", "Deduped"):
            return {"status": b["status"], "seconds": round(time.time() - t0), "failureReason": b.get("failureReason")}
    return {"status": "Timeout", "seconds": round(time.time() - t0)}


def onelake(path):
    return "https://onelake.dfs.fabric.microsoft.com/%s/%s/%s" % (IDS["workspace"], IDS["lakehouse"], path)


def put_file(local_or_bytes, remote):
    b = local_or_bytes if isinstance(local_or_bytes, bytes) else open(local_or_bytes, "rb").read()
    u = onelake(remote)
    h = {"x-ms-version": "2023-11-03"}
    s1 = call("PUT", u + "?resource=file", data=b"", res=RES_ST, raw=True, headers=dict(h, **{"Content-Length": "0"}))[0]
    s2 = call("PATCH", u + "?action=append&position=0", data=b, res=RES_ST, raw=True, headers=dict(h, **{"Content-Type": "application/octet-stream"}))[0]
    s3 = call("PATCH", u + "?action=flush&position=%d" % len(b), data=b"", res=RES_ST, raw=True, headers=dict(h, **{"Content-Length": "0"}))[0]
    s4, back, _ = call("GET", u, res=RES_ST, raw=True, headers=h)
    return {"file": remote, "bytes": len(b), "status": [s1, s2, s3, s4],
            "ok": s4 == 200 and hashlib.sha1(back).hexdigest() == hashlib.sha1(b).hexdigest()}


def get_file(remote):
    s, b, _ = call("GET", onelake(remote), res=RES_ST, raw=True, headers={"x-ms-version": "2023-11-03"})
    return s, b


def dax(dataset, q):
    st, b, _ = call("POST", PBI + "groups/%s/datasets/%s/executeQueries" % (IDS["workspace"], dataset),
                    {"queries": [{"query": q}], "serializerSettings": {"includeNulls": True}}, res=RES_PBI)
    return st, b


def refresh_model(iid, retries=3):
    out = {}
    for attempt in range(retries):              # a gold table made minutes earlier can be unknown to Direct Lake: wait, retry
        s, b, _ = call("POST", PBI + "groups/%s/datasets/%s/refreshes" % (IDS["workspace"], iid), {"type": "full"}, res=RES_PBI)
        out["refresh_submit"] = s
        if s not in (200, 202):
            out["refresh_error"] = b
            return out
        for _ in range(90):
            time.sleep(10)
            s, b, _ = call("GET", PBI + "groups/%s/datasets/%s/refreshes?$top=1" % (IDS["workspace"], iid), res=RES_PBI)
            r = b.get("value", [{}])[0] if isinstance(b, dict) else {}
            if r.get("status") in ("Completed", "Failed", "Disabled", "Cancelled"):
                out["refresh"] = {k: r.get(k) for k in ("status", "startTime", "endTime", "serviceExceptionJson", "refreshType")}
                break
        if out.get("refresh", {}).get("status") == "Completed":
            break
        out.setdefault("refresh_retries", []).append(out.get("refresh"))
        time.sleep(60)
    out["ok"] = out.get("refresh", {}).get("status") == "Completed"
    return out
