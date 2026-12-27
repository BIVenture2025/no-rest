"""run.py - ask the Eventhouse for the results of the rule and write the four files the report reads (lakehouse and data/)."""
import csv, io, json, os, sys, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import fab, kql
D = os.path.join(H, "..", "data"); os.makedirs(D, exist_ok=True)
CASES = "datatable(case_id:string, zero:datetime) ['H', datetime(2020-02-18 06:36:48), 'A', datetime(2020-04-18 00:23:59), 'B', datetime(2020-05-29 23:14:56), 'C', datetime(2020-06-05 09:48:30), 'D', datetime(2020-07-15 14:25:23)]"
Q = {
 "rest_run": "RestRuns() | sort by started asc | project run_no, started = format_datetime(started, 'yyyy-MM-dd HH:mm:ss'), ended = format_datetime(ended, 'yyyy-MM-dd HH:mm:ss'), minutes = round(minutes, 4), start_pressure = round(start_pressure, 3), lowest_pressure = round(lowest_pressure, 3)",
 "rest_day": "NoRest(compressor_reading) | summarize readings = count(), frozen = countif(frozen), working = countif(working), low_pressure = countif(lps > 0.5) by day = startofday(reading_time) | sort by day asc | project day = format_datetime(day, 'yyyy-MM-dd'), readings, frozen, working, low_pressure",
 "rest_trace": "let c = " + CASES + "; NoRest(compressor_reading) | where not(frozen) | extend k = 1 | join kind=inner (c | extend k = 1) on k | where reading_time between ((zero - 2h) .. (zero + 8h)) | summarize pressure = avg(tp3), minutes = max(minutes), low = max(lps), clock = min(bin(reading_time, 1m)) by case_id, minute_no = toint(floor((reading_time - zero) / 1m, 1)) | sort by case_id asc, minute_no asc | project case_id, minute_no, clock = format_datetime(clock, 'yyyy-MM-dd HH:mm:ss'), pressure = round(pressure, 3), minutes = round(minutes, 2), low = toint(low)",
 "rest_low": "compressor_reading | sort by reading_time asc | extend on = lps > 0.5, gap_s = (reading_time - prev(reading_time)) / 1s | where on | extend quiet_s = (reading_time - prev(reading_time)) / 1s | where isnull(quiet_s) or quiet_s > 1800 | project started = format_datetime(reading_time, 'yyyy-MM-dd HH:mm:ss'), after_gap = toint(gap_s > 600)"}
log = {}
for n, q in Q.items():
    t = time.time(); cols, rows = kql.run(q); f = io.StringIO(); w = csv.writer(f, lineterminator="\n"); w.writerow(cols); w.writerows(rows); b = f.getvalue().encode()
    open(os.path.join(D, n + ".csv"), "wb").write(b); r = fab.put_file(b, "Files/export/" + n + ".csv"); log[n] = {"rows": len(rows), "seconds": round(time.time() - t, 1), "lakehouse": r["ok"]}; print(n, log[n])
json.dump(log, open(os.path.join(D, "run.json"), "w"), indent=1)
