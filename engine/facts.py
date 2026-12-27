"""Facts of the report from the separate count (count.py). Shares no code with the KQL rule or the model.
python3 facts.py <raw csv> ../checks/facts.json"""
import datetime, json, statistics, sys
import count as C, settings as S
F = []; U = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc); serial = lambda t: t / 86400 + 25569; ts = lambda v: int(datetime.datetime(*v, tzinfo=datetime.timezone.utc).timestamp())
def add(i, dax, v, tol=1e-6): F.append({"id": i, "dax": dax, "value": round(float(v), 6), "tol": tol, "source": "count.py"})
c = lambda m, *f: f"CALCULATE ( [{m}], {', '.join(f)} )" if f else f"[{m}]"
R = [{"s": a, "e": b, "m": (b - a) / 60, "p": p, "leak": next((k for k, _, x, y in S.REPORTS if a <= ts(y) and b >= ts(x)), None)} for a, b, p, _ in C.runs]
feb = [r["m"] for r in R if U(r["s"]).month == 2]; low = [C.S(a) for a, g in C.low if not g]; oth = [r for r in R if not r["leak"]]
add("usual", "[Usual Run]", statistics.median(feb), .001); add("feb longest", "[Longest Healthy Run]", max(feb), .001); add("leak longest", "[Longest Leak Run]", max(r["m"] for r in R if r["leak"]) / 60, .001); add("readings", "[Readings]", sum(d[0] for d in C.days.values()))
add("signal", "[Signal Times]", len(C.low)); add("signal gap", "[Signal After Gap]", sum(g for _, g in C.low)); add("long others", "[Long Others]", sum(r["m"] >= 240 for r in oth)); add("runs", "COUNTROWS ( Run )", len(R))
for L in S.LIMITS:
    f = f"'Alert After'[Alert After] = {L}"; o = [r for r in oth if r["m"] >= L]; i = [r for r in R if r["leak"] and r["m"] >= L]
    add(f"{L} caught", c("Leaks Caught", f), len({r["leak"] for r in i})); add(f"{L} others", c("Other Alerts", f), len(o)); add(f"{L} week", c("Others a Week", f), len(o) / S.WEEKS); add(f"{L} all", c("Alerts", f), len(o) + len(i)); add(f"{L} refills", c("Refill Alerts", f), sum(r["p"] < 7 for r in o))
    add(f"{L} axis in", c("In Reports At Limit", f"'Limit Step'[Minutes] = {L}"), len(i)); add(f"{L} axis others", c("Others At Limit", f"'Limit Step'[Minutes] = {L}"), len(o))
    for m in range(2, 10): add(f"{L} month {m}", c("Other Alerts", f, f"'Month'[Month Number] = {m}"), sum(U(r["s"]).month == m for r in o))
    for a, b in ((0, 30), (30, 60), (60, 240), (240, 1e6)): add(f"{L} band {a}", c("Band Alerts", f, f"'Length Band'[From Minutes] = {a}"), sum(a <= r["m"] < b for r in o))
    for k, *_ in S.REPORTS:
        g = f"Leak[Leak] = \"{k}\""; r = min((r for r in i if r["leak"] == k), key=lambda r: r["s"]); al = r["s"] + 60 * L; lo = min((t for t in low if r["s"] <= t <= r["e"]), default=None)
        add(f"{L} {k} alert", c("Alert Time", f, g) + " * 1", serial(al), 1e-5); add(f"{L} {k} run", c("Leak Run Minutes", f, g), r["m"], .001); add(f"{L} {k} signal", f"IF ( ISBLANK ( {c('Low Time', f, g)} ), 0, 1 )", lo is not None)
        if lo: add(f"{L} {k} warning", c("Warning", f, g), (lo - al) / 60, .01)
for d in C.days:
    x = [r for r in R if U(r["s"]).strftime("%Y-%m-%d") == d]
    if not x: continue
    b = max(x, key=lambda r: r["m"]); y, m, q = map(int, d.split("-")); add(f"day {d}", f"CALCULATE ( [Day In Report] + [Day Not In Report], 'Day'[Day] = DATE ( {y}, {m}, {q} ) )", b["m"] / 60, .001); add(f"day {d} in", f"IF ( ISBLANK ( CALCULATE ( [Day In Report], 'Day'[Day] = DATE ( {y}, {m}, {q} ) ) ), 0, 1 )", b["leak"] is not None)
for (k, n), q in C.trace.items():
    if n % 60 == 30: v = sum(y[0] for y in q) / len(q); add(f"trace {k} {n}", (f"CALCULATE ( [Healthy Pressure], Trace[Minute Number] = {n} )" if k == "H" else f"CALCULATE ( [Leak Pressure], Trace[Minute Number] = {n}, Leak[Leak] = \"{k}\" )"), v, .002)
z = C.Z["D"]; sig = min(t for t in low if t >= z)
for n in range(-60, 276, 15):
    q = C.trace["D", n]; v = sum(y[0] for y in q) / len(q); ck = (z + 60 * n) // 60 * 60
    for L in (15, 40): w = "Pressure Before" if n < L else "Pressure After" if ck < sig else "Pressure Low"; add(f"15 July {n} {L}", f"CALCULATE ( [{w}], Trace[Minute Number] = {n}, 'Alert After'[Alert After] = {L} )", v, .002)
json.dump({"facts": F, "outcomes": {}}, open(sys.argv[2], "w"), indent=1); print(len(F), "facts")
