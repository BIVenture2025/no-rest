"""count.py <MetroPT3 csv> - second count, reading by reading, without KQL. Compares every figure of the four result files. Writes nothing."""
import calendar, collections, csv, os, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data"); rd = lambda n: list(csv.DictReader(open(os.path.join(D, n + ".csv"))))
from datetime import datetime as dt
S = lambda s: calendar.timegm((int(s[:4]), int(s[5:7]), int(s[8:10]), int(s[11:13]), int(s[14:16]), int(s[17:19])))
CASE = {r["case_id"]: 0 for r in rd("rest_trace")}
ZERO = {"H": "2020-02-18 06:36:48", "A": "2020-04-18 00:23:59", "B": "2020-05-29 23:14:56", "C": "2020-06-05 09:48:30", "D": "2020-07-15 14:25:23"}; Z = {k: S(v) for k, v in ZERO.items()}
runs, days, low, trace = [], collections.OrderedDict(), [], collections.defaultdict(list); still = 0; s = None; pv = pt = None; lastlow = None
with open(sys.argv[1], newline="") as f:
    r = csv.reader(f); next(r)
    for x in r:
        t = S(x[1]); v = tuple(float(y) for y in x[2:9]); comp = float(x[9]); lp = float(x[13]) > .5; gap = 1e9 if pt is None else t - pt
        still = still + 1 if v == pv else 0; w = comp < .5 and v[6] > 2 and still < 30
        if s and (not w or gap > 600): runs.append(s); s = None
        if w:
            if not s: s = [t, t, v[1], v[1]]
            s[1] = t; s[3] = min(s[3], v[1])
        mins = (t - s[0]) / 60 if s else 0; d = days.setdefault(x[1][:10], [0, 0, 0, 0]); d[0] += 1; d[1] += still >= 30; d[2] += w; d[3] += lp
        if lp:
            if lastlow is None or t - lastlow > 1800: low.append((x[1], int(gap > 600)))
            lastlow = t
        for c, z in Z.items():
            if z - 7200 <= t <= z + 28800 and still < 30: trace[c, (t - z) // 60].append((v[1], mins, lp))
        pv, pt = v, t
if s: runs.append(s)
bad = n = 0
def same(a, b, tol):
    global bad, n; n += 1; bad += abs(float(a) - float(b)) > tol
R = rd("rest_run"); print("runs", len(R), len(runs)); assert len(R) == len(runs)
for a, b in zip(R, runs): same(S(a["started"]), b[0], 0); same(S(a["ended"]), b[1], 0); same(a["minutes"], (b[1] - b[0]) / 60, .001); same(a["start_pressure"], b[2], .0006); same(a["lowest_pressure"], b[3], .0006)
for a, (k, b) in zip(rd("rest_day"), days.items()):
    assert a["day"] == k
    for c, y in zip(("readings", "frozen", "working", "low_pressure"), b): same(a[c], y, 0)
L = rd("rest_low"); assert [(a["started"], int(a["after_gap"])) for a in L] == low; n += len(L)
T = rd("rest_trace"); assert len(T) == len(trace)
for a in T:
    q = trace[a["case_id"], int(a["minute_no"])]; same(a["minutes"], max(y[1] for y in q), .006); same(a["low"], max(y[2] for y in q), 0); same(a["pressure"], sum(y[0] for y in q) / len(q), .02)
print("figures compared", n, "different", bad)
if __name__ == "__main__": sys.exit(1 if bad else 0)
