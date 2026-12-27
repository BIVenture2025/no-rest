#!/usr/bin/env python3
r"""build_report.py - the Power BI model and report of No Rest, written from code.
    python build_report.py --engine ../kit --out ../report --embed ../data              the data travels inside the model
    python build_report.py --engine ../kit --out ../report --data "C:\path\to\repo"     the model reads the CSV files from <path>\data"""
import argparse, base64, gzip, json, os, sys, uuid
ap = argparse.ArgumentParser(); ap.add_argument("--engine", required=True); ap.add_argument("--out", required=True); ap.add_argument("--data", default=""); ap.add_argument("--pages"); ap.add_argument("--embed", help="folder of the CSV files: packs them inside the model, so the online copy refreshes without a computer"); X = ap.parse_args()
sys.path.insert(0, os.path.join(X.engine, "lib")); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ds_kit as D  # noqa: E402
import pbir_kit as P  # noqa: E402
from measures import MEASURES, FUNCTIONS, COLOURS, FM  # noqa: E402
NAME = "P51_NoRest"; NS = uuid.UUID("51515151-2026-5122-8515-515127122026")
tag = lambda *a: str(uuid.uuid5(NS, "/".join(a))); q = lambda n: n if n.replace("_", "").isalnum() else f"'{n}'"
DT = {"date": ("dateTime", "type date"), "stamp": ("dateTime", "type datetime"), "text": ("string", "type text"), "int": ("int64", "Int64.Type"), "num": ("double", "type number")}
H = {"hide": 1}
import settings as ST  # noqa: E402
from guide import GUIDE_PAGES, WORDS, ASSUMPTIONS, STEPS  # noqa: E402
import calendar  # noqa: E402
_t = lambda v: "#datetime(%d, %d, %d, %d, %d, 0)" % v
LEAK_M = "".join(f"if [started] <= {_t(e)} and [ended] >= {_t(b)} then \"{c}\" else " for c, _, b, e in ST.REPORTS) + "\"None\""
KIND_M = f"if [Leak] <> \"None\" then \"{ST.KINDS[0]}\" else if [start_pressure] < {ST.REFILL_BAR} then \"{ST.KINDS[1]}\" else \"{ST.KINDS[2]}\""
TABLES = [
    ("Run", "rest_run.csv", "One row for each time the compressor worked without a rest. Written by the rule RestRuns in the Eventhouse.", [("Run Number", "int", {**H, "key": 1, "fmt": "0", "src": "run_no"}), ("Started", "stamp", {"fmt": "d mmm yyyy hh:nn", "src": "started"}), ("Ended", "stamp", {**H, "fmt": "d mmm yyyy hh:nn", "src": "ended"}), ("Minutes", "num", {**H, "fmt": "#,0.0", "src": "minutes"}), ("Start Pressure", "num", {**H, "fmt": "0.0", "src": "start_pressure"}), ("Lowest Pressure", "num", {**H, "fmt": "0.0", "src": "lowest_pressure"}),
        ("Day", "date", {**H, "fmt": "d mmm yyyy", "m": "DateTime.Date([started])"}), ("Leak", "text", {**H, "m": LEAK_M}), ("Kind", "text", {**H, "m": KIND_M})]),
    ("Day", "rest_day.csv", "One row for each day with readings.", [("Day", "date", {"key": 1, "fmt": "d mmm yyyy", "src": "day"}), ("Readings", "int", {**H, "fmt": "#,0", "src": "readings"}), ("Frozen Readings", "int", {**H, "fmt": "#,0", "src": "frozen"}), ("Working Readings", "int", {**H, "fmt": "#,0", "src": "working"}), ("Low Pressure Readings", "int", {**H, "fmt": "#,0", "src": "low_pressure"}), ("Month Number", "int", {**H, "fmt": "0", "m": "Date.Month([day])"})]),
    ("Trace", "rest_trace.csv", "Pressure by minute around the start of each reported leak (A to D) and on a healthy day (H).", [("Case", "text", {**H, "src": "case_id"}), ("Minute Number", "int", {**H, "fmt": "0", "src": "minute_no"}), ("Clock", "stamp", {**H, "fmt": "d mmm yyyy hh:nn", "src": "clock"}), ("Pressure", "num", {**H, "fmt": "0.0", "src": "pressure"}), ("Minutes", "num", {**H, "fmt": "0.0", "src": "minutes"}), ("Low", "int", {**H, "fmt": "0", "src": "low"}),
        ("Hour", "num", {"fmt": "0.0", "m": "[minute_no] / 60"}), ("Clock Hour", "num", {"fmt": "0.0", "m": "Time.Hour([clock]) + Time.Minute([clock]) / 60"})]),
    ("Low Pressure", "rest_low.csv", "Each time the train's own low-pressure signal came on after at least 30 quiet minutes.", [("Started", "stamp", {**H, "key": 1, "fmt": "d mmm yyyy hh:nn", "src": "started"}), ("After Gap", "int", {**H, "fmt": "0", "src": "after_gap"})]),
]
CALC = []
SETTINGS = [("Alert after, minutes", ST.LIMIT), ("Long alert, hours", ST.LONG_HOURS), ("Refill below, bar", ST.REFILL_BAR), ("Warning needed, hours", ST.NEED_HOURS), ("Weeks tested", ST.WEEKS), ("Chart end, minutes", ST.CHART_END), ("Minutes in an hour", 60), ("Minutes in a day", 1440)]
SMALL = [
    ("Setting", "Default choices the report reads. Written from the settings file.", [("Setting", "text", {"key": 1}), ("Value", "num", {"fmt": "0.00"})], SETTINGS),
    ("Month", "Months with readings.", [("Month Number", "int", {**H, "key": 1, "fmt": "0"}), ("Month", "text", {"sort": "Month Number"}), ("Healthy", "int", {**H, "fmt": "0"})], [(i, calendar.month_abbr[i], int(i == 2)) for i in range(2, 10)]),
    ("Leak", "The four air leaks in the failure reports of the source.", [("Leak", "text", {**H, "key": 1}), ("Leak Day", "text", {"sort": "Leak"})], [(c, d) for c, d, _, _ in ST.REPORTS]),
    ("Kind", "What a run belongs to.", [("Kind", "text", {"key": 1, "sort": "Kind Order"}), ("Kind Order", "int", {**H, "fmt": "0"}), ("In Report", "int", {**H, "fmt": "0"})], [(k, i, int(i == 1)) for i, k in enumerate(ST.KINDS, 1)]),
    ("Limit Step", "The limits on the axis of the chart that compares them.", [("Minutes", "int", {"key": 1, "fmt": "0"})], [(i,) for i in ST.LIMITS]),
    ("Length Band", "How long an alert lasted.", [("Length", "text", {"sort": "From Minutes"}), ("From Minutes", "int", {**H, "key": 1, "fmt": "0"}), ("To Minutes", "int", {**H, "fmt": "0"})], [("Under 30 min", 0, 30), ("30 to 60 min", 30, 60), ("1 to 4 hours", 60, 240), ("Over 4 hours", 240, 1000000)]),
    ("Guide Page", "What each page answers.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Page", "text", {"sort": "Order"}), ("Question", "text"), ("How to use it", "text")], [(i, *r) for i, r in enumerate(GUIDE_PAGES, 1)]),
    ("Build Step", "How the figures were made in Microsoft Fabric.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Part", "text", {"sort": "Order"}), ("What it does", "text"), ("Why it is there", "text")], [(i, *r) for i, r in enumerate(STEPS, 1)]),
    ("Word", "Terms used in the report.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Term", "text", {"sort": "Order"}), ("Meaning", "text")], [(i, *r) for i, r in enumerate(WORDS, 1)]),
    ("Assumption", "What the figures assume. Written from the settings file.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Assumption", "text", {"sort": "Order"}), ("Used", "text"), ("Basis", "text")], [(i, *r) for i, r in enumerate(ASSUMPTIONS, 1)]),
]
SERIES = [("Alert After", "Minutes without a rest before the alert. Set by a slider.", f"GENERATESERIES ( {ST.LIMITS[0]}, {ST.LIMITS[-1]}, {ST.LIMITS[1] - ST.LIMITS[0]} )", "int64", "0")]
REL = [("Run", "Day", "Day", "Day"), ("Run", "Kind", "Kind", "Kind"), ("Day", "Month Number", "Month", "Month Number")]
S_ = os.path.join(X.out, NAME + ".SemanticModel")
def W(p, x):
    p = os.path.join(S_, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as fh: fh.write(x.replace("\r\n", "\n").replace("\n", "\r\n"))
def cols_(n, cols):
    x = ""
    for c in cols:
        cn, k = c[0], c[1]; o = c[2] if len(c) > 2 else {}
        x += f"\tcolumn {q(cn)}\n" + ("\t\tisKey\n" if o.get("key") else "") + f"\t\tdataType: {DT[k][0]}\n" + ("\t\tisHidden\n" if o.get("hide") else "") + (f"\t\tformatString: {o['fmt']}\n" if o.get("fmt") else "")
        x += f"\t\tlineageTag: {tag(n, cn)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {o.get('src', cn)}\n" + (f"\t\tsortByColumn: {q(o['sort'])}\n" if o.get("sort") else "") + "\n\t\tannotation SummarizationSetBy = Automatic\n\n"
    return x
def calc(n):
    return "".join(f"\t/// {d}\n\tcolumn {q(c)} =\n" + "\n".join("\t\t\t" + l for l in x.split("\n")) + f"\n\t\tisHidden\n\t\tformatString: {f}\n\t\tlineageTag: {tag(n, c)}\n\t\tsummarizeBy: none\n\n\t\tannotation SummarizationSetBy = Automatic\n\n" for c, x, f, d in CALC)
def source(f):
    """The M steps that read one CSV: from the data folder, or packed inside the model."""
    csv_ = "[Delimiter=\",\", Encoding=65001, QuoteStyle=QuoteStyle.Csv]"
    if not X.embed: return f"\t\t\t\t    Source = Csv.Document(File.Contents(DataFolder & \"\\data\\{f}\"), {csv_}),\n"
    z = base64.b64encode(gzip.compress(open(os.path.join(X.embed, f), "rb").read(), 9, mtime=0)).decode(); n = 30000
    return "\t\t\t\t    Packed = Text.Combine({\n" + ",\n".join(f"\t\t\t\t        \"{z[i:i + n]}\"" for i in range(0, len(z), n)) + f"}}),\n\t\t\t\t    Source = Csv.Document(Binary.Decompress(Binary.FromText(Packed, BinaryEncoding.Base64), Compression.GZip), {csv_}),\n"
def model(t):
    order = []
    for n, f, doc, cols in TABLES:
        order.append(n); ty = ", ".join('{"%s", %s}' % ((c[2] if len(c) > 2 else {}).get("src", c[0]), DT[c[1]][1]) for c in cols if "m" not in c[2]); add = "".join(f",\n\t\t\t\t    Add{i} = Table.AddColumn({'Typed' if i == 1 else f'Add{i - 1}'}, \"{c[0]}\", each {c[2]['m']}, {DT[c[1]][1]})" for i, c in enumerate([c for c in cols if "m" in c[2]], 1)); last = f"Add{sum('m' in c[2] for c in cols)}" if add else "Typed"
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n" + cols_(n, cols) + calc(n) + f"\tpartition {q(n)} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n" + source(f) +
          f"\t\t\t\t    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n\t\t\t\t    Typed = Table.TransformColumnTypes(Promoted, {{{ty}}}, \"en-US\"){add}\n\t\t\t\tin\n\t\t\t\t    {last}\n\n\tannotation PBI_ResultType = Table\n\n")
    mt = {"date": "date", "text": "text", "int": "Int64.Type", "num": "number"}
    for n, doc, cols, rows in SMALL:
        order.append(n); body = ",".join("{" + ",".join(f'"{v}"' if c[1] == "text" else "#date({}, {}, {})".format(*map(int, v.split("-"))) if c[1] == "date" else str(v) for v, c in zip(r, cols)) + "}" for r in rows); ty = ", ".join(('#"%s" = %s' if " " in c[0] else "%s = %s") % (c[0], mt[c[1]]) for c in cols)
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n" + cols_(n, cols) + f"\tpartition {q(n)} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n\t\t\t\t    Rows = {{{body}}},\n\t\t\t\t    Result = #table(type table [{ty}], Rows)\n\t\t\t\tin\n\t\t\t\t    Result\n\n\tannotation PBI_ResultType = Table\n\n")
    for n, doc, dax, dt, fmt in SERIES:
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n\tcolumn {q(n)}\n\t\tdataType: {dt}\n\t\tformatString: {fmt}\n\t\tlineageTag: {tag(n, n)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: [Value]\n\n\t\textendedProperty ParameterMetadata =\n\t\t\t\t{{\n\t\t\t\t  \"version\": 0\n\t\t\t\t}}\n\n\t\tannotation SummarizationSetBy = Automatic\n\n\tpartition {q(n)} = calculated\n\t\tmode: import\n\t\tsource = {dax}\n\n\tannotation PBI_Id = {tag('id', n).replace('-', '')}\n\n")
    x = f"/// All measures, in folders.\ntable _Measures\n\tlineageTag: {tag('_Measures')}\n\n"
    for n, dax, fmt, folder, doc in MEASURES + [(f"Colour {a}", f'"{t[k]}" // dax-ok: STATIC_TEXT a palette colour', "", "Colours", f"From the design system: {k}.") for a, k in COLOURS]:
        x += f"\t/// {doc}\n"; f = FM.get(fmt, fmt)
        x += (f"\tmeasure {q(n)} =\n" + "\n".join("\t\t\t" + l for l in dax.split("\n")) + "\n") if "\n" in dax else f"\tmeasure {q(n)} = {dax}\n"
        x += (f"\t\tformatString: {f}\n" if f else "") + ("\t\tisHidden\n" if folder == "Colours" else "") + f"\t\tdisplayFolder: {folder}\n\t\tlineageTag: {tag('m', n)}\n\n"
    x += f"\tcolumn Blank\n\t\tdataType: string\n\t\tisHidden\n\t\tlineageTag: {tag('_Measures', 'Blank')}\n\t\tsummarizeBy: none\n\t\tsourceColumn: Blank\n\n\t\tannotation SummarizationSetBy = Automatic\n\n\tpartition _Measures = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n\t\t\t\t    Result = #table(type table [Blank = text], {{}})\n\t\t\t\tin\n\t\t\t\t    Result\n\n\tannotation PBI_ResultType = Table\n\n".replace("{{}}", "{}")
    W("definition/tables/_Measures.tmdl", x); order.append("_Measures")
    W("definition/functions.tmdl", "".join(f"/// {d}\nfunction '{n}' =\n\t\t{a} =>\n" + "\n".join("\t\t\t" + l for l in b.split("\n")) + f"\n\tlineageTag: {tag('f', n)}\n\n" for n, a, b, d in FUNCTIONS))
    if not X.embed: W("definition/expressions.tmdl", f'expression DataFolder = "{X.data}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\tlineageTag: {tag("DataFolder")}\n\n\tannotation PBI_ResultType = Text\n\n')
    W("definition/database.tmdl", "database\n\tcompatibilityLevel: 1702\n\n")
    W("definition/model.tmdl", "model Model\n\tculture: en-MY\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tsourceQueryCulture: en-MY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n" f"annotation PBI_QueryOrder = {json.dumps(([] if X.embed else ['DataFolder']) + order)}\n\nannotation __PBI_TimeIntelligenceEnabled = 0\n\nannotation PBI_ProTooling = [\"DevMode\"]\n\n" + "".join(f"ref table {q(n)}\n" for n in order + [s[0] for s in SERIES]) + "\n")
    W("definition/relationships.tmdl", "".join(f"relationship {tag('r', *r)}\n\tfromColumn: {q(r[0])}.{q(r[1])}\n\ttoColumn: {q(r[2])}.{q(r[3])}\n\n" for r in REL))
    P.write_json(os.path.join(S_, "definition.pbism"), {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {"qnaEnabled": False}})
    P.write_json(os.path.join(S_, ".platform"), {"$schema": P.SCHEMA["platform"], "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": tag("model", NAME)}})
import pages as PG  # noqa: E402
if __name__ == "__main__":
    pg = PG.pages(D, P); want = X.pages.split(",") if X.pages else list(pg); pg = {k: v for k, v in pg.items() if k in want}
    k0 = next(iter(pg.values()))[1]; model(k0.t); rep = os.path.join(X.out, NAME + ".Report")
    for p, (label, k, vis) in pg.items(): k.write_page(rep, p, label, vis)
    k0.write_report(rep, f"../{NAME}.SemanticModel", list(pg), NAME)
    print(NAME, len(MEASURES), "measures,", len(FUNCTIONS), "functions,", sum(len(v[2]) for v in pg.values()), "visuals,", len(pg), "pages")
