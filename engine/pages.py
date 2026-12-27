"""The four pages, built with kit/lib/ds_kit.py. All pages use the Finance profile, palette Ink."""
def pages(D, P):
    s, b, num, lng = P.s, P.b, P.num, P.lng
    K = lambda **k: D.Kit("ink", "finance", base_profile="finance", **k)
    NAV = 392; out = {}
    def slider(k, name, box, table, title, default, alt, group):
        """A number slider with one value. The default is stored in the file."""
        v = k._v(name, "slicer", box, {"queryState": {"Values": {"projections": [{**k.col(table, table), "active": True}]}}},
                 {"data": [{"properties": {"mode": s("Single"), "numericStart": num(default)}}],
                  "general": [{"properties": {"filter": {"filter": {"Approach": 2, "From": [{"Name": "p", "Entity": table, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 0,
                              "Left": {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": table}}, "Right": {"Literal": {"Value": f"{default}L"}}}}}]}}}}],
                  "header": [{"properties": {"show": b(True), "text": s(title), "textSize": num(k.t["size"]["body"]), "fontFamily": s(k.t["text"]), "fontColor": P.color(k.t["ink_2"])}}],
                  "numericInputStyle": [{"properties": {"textSize": num(k.t["size"]["title"]), "fontFamily": s(k.t["strong"]), "fontColor": P.color(k.t["ink"])}}],
                  "slider": [{"properties": {"show": b(True), "color": P.color(k.t["anchor"])}}]}, alt=alt)
        v["visual"]["syncGroup"] = {"groupName": group, "fieldChanges": True, "filterChanges": True}; return v
    def frame():
        k = K(header=80); g = k.grid; g.row("sliders", 80); g.row("cards", k.t["card_px"], section=False); g.row("main", None); return k, g
    limit = lambda k, box: slider(k, "slLimit", box, "Alert After", "Alert after this many minutes without a rest", 15, "Slider: minutes without a rest before the alert.", "Alert After")
    def leaks(k, box):
        """Four tiles in a row, one always picked. The first pick is stored in the file."""
        t = k.t
        return k._v("slLeak", "slicer", box, {"queryState": {"Values": {"projections": [{**k.col("Leak", "Leak Day"), "active": True}]}}},
                 {"data": [{"properties": {"mode": s("Basic")}}], "selection": [{"properties": {"strictSingleSelect": b(True)}}],
                  "general": [{"properties": {"orientation": num(1), "filter": {"filter": {"Version": 2, "From": [{"Name": "l", "Entity": "Leak", "Type": 0}], "Where": [{"Condition": {"In": {"Expressions": [{"Column": {"Expression": {"SourceRef": {"Source": "l"}}, "Property": "Leak Day"}}], "Values": [[{"Literal": {"Value": "'5 June'"}}]]}}}]}}}}],
                  "header": [{"properties": {"show": b(True), "text": s("Reported leak, 2020"), "textSize": num(t["size"]["body"]), "fontFamily": s(t["text"]), "fontColor": P.color(t["ink_2"])}}],
                  "items": [{"properties": {"textSize": num(t["size"]["body"]), "fontFamily": s(t["text"]), "fontColor": P.color(t["ink"])}}]}, alt="Pick one of the four reported leaks.")
    # ------------------------------------------------ 1 Rest
    k, g = frame()
    out["PageRest"] = ("Rest", k, k.shell("Headline Rest", ("text", "Data: MetroPT-3, UCI 791, CC BY 4.0. One air compressor on a metro train in Porto, Portugal, February to August 2020. Not a factory machine"), nav_width=NAV) + [
        leaks(k, g.at("sliders", 0, 5)),
        k.text("why", g.at("sliders", 5, 7), ("text", "Why it matters: a compressor fills a tank, then rests. With an air leak the tank never gets full, so it keeps working. The pressure can look normal for hours, and nobody sees the leak."), "body", colour="ink_2", alt="Why a missing rest is a sign of a leak."),
        k.card("kpis", g.at("cards", 0, 12), [("Usual Run", "Usual time it works, healthy month", "Ref Usual"), ("Longest Healthy Run", "Longest, healthy month", "Ref Healthy"), ("Longest Leak Run", "Longest, with an air leak", "Ref Leak Run"), ("Readings", "Readings", "Ref Readings")],
               "Four figures: usual run and longest run in the healthy month, longest run with an air leak, and number of readings."),
        k.chart("pressure", "lineChart", g.at("main", 0, 6), k.col("Trace", "Hour", "Hours from the start of the long run"), [k.m("Healthy Pressure", "Healthy day"), k.m("Leak Pressure", "Air leak")], ("text", "Up and down is healthy. Flat is not"), "Sub Pressure", "Line chart of pressure by hour, on a healthy day and around the start of the leak.", colours=["ink_3", "anchor"], legend=True, value_axis=True, units=1, precision=0, sort=P.by_column("Trace", "Hour")),
        k.chart("days", "columnChart", g.at("main", 6, 6), k.col("Day", "Day"), [k.m("Day In Report", "In a reported leak"), k.m("Day Not In Report", "Not in a report")], ("text", "Longest time without a rest, each day"), ("text", "Hours, by the day the run started"), "Column chart of the longest run of each day in hours, in and outside the reported leaks.", colours=["anchor", "ink_3"], legend=True, value_axis=True, units=1, precision=0, sort=P.by_column("Day", "Day"))])
    # ------------------------------------------------ 2 Alert
    k, g = frame()
    out["PageAlert"] = ("Alert", k, k.shell("Headline Alert", ("text", "Rule tested on every reading in a Microsoft Fabric Eventhouse. Low-pressure signal: the train's own warning, below 7 bar. Data: MetroPT-3, UCI 791, CC BY 4.0"), nav_width=NAV) + [
        limit(k, g.at("sliders", 0, 4)),
        k.text("how", g.at("sliders", 5, 7), ("text", "One rule, one number: how long may the compressor work without a rest? A short limit warns earlier, but goes off more often. A long limit is quiet, but late."), "body", colour="ink_2", alt="How the rule works."),
        k.card("kpis", g.at("cards", 0, 12), [("Leaks Caught", "Reported leaks found", "Ref Caught"), ("Other Alerts", "Other alerts", "Ref Others"), ("Warning Text", "Warning on 15 July", "Ref Warning"), ("Limit Chosen", "Alert after", "Ref Limit")],
               "Four figures: reported leaks found, other alerts, warning time on 15 July and the limit."),
        k.chart("day", "lineChart", g.at("main", 0, 5), k.col("Trace", "Clock Hour", "Hour of the day"), [k.m("Pressure Before", "Before the alert"), k.m("Pressure After", "Alert on"), k.m("Pressure Low", "After the low-pressure signal")], ("text", "15 July: the alert, then the pressure falls"), ("text", "Pressure in bar"), "Line chart of pressure on 15 July 2020: before the alert, from the alert to the low-pressure signal, and after it.", colours=["ink_3", "anchor", "bad"], legend=True, value_axis=True, units=1, precision=0, sort=P.by_column("Trace", "Clock Hour")),
        k.table("leaks", g.at("main", 5, 4), [k.col("Leak", "Leak Day", "Leak"), k.m("Alert At", "Alert"), k.m("Low At", "Low-pressure signal"), k.m("Run Length", "Worked for")], ("text", "The four reported leaks"), ("text", "First alert of each, 2020"), "Table of the four reported leaks: alert, low-pressure signal and length of the run.", sort=P.by_column("Leak", "Leak Day"), words=("Alert At", "Low At", "Run Length")),
        k.chart("limits", "columnChart", g.at("main", 9, 3), k.col("Limit Step", "Minutes", "Alert after, minutes"), [k.m("In Reports At Limit", "In reported leaks"), k.m("Others At Limit", "Other")], ("text", "Shorter limit, more alerts"), ("text", "Alerts, by limit in minutes"), "Stacked column chart of alerts by limit, in and outside the reported leaks.", colours=["anchor", "ink_3"], legend=True, value_axis=True, units=1, precision=0, sort=P.by_column("Limit Step", "Minutes"))])
    # ------------------------------------------------ 3 Others
    k, g = frame()
    out["PageOthers"] = ("Others", k, k.shell("Headline Others", ("text", "The source lists four failures and does not say that the list is complete. These alerts can be leaks that nobody wrote down, or false alarms. Data: UCI 791, CC BY 4.0"), nav_width=NAV) + [
        limit(k, g.at("sliders", 0, 4)),
        k.text("what", g.at("sliders", 5, 7), ("text", "The honest part: a rule that finds every reported leak also finds other things. Before anyone acts on such an alert, somebody has to look at the machine and write down what they saw."), "body", colour="ink_2", alt="Why the other alerts need a check."),
        k.card("kpis", g.at("cards", 0, 12), [("Other Alerts", "Other alerts", "Ref Others"), ("Long Others", "Long ones", "Ref Long"), ("Refill Alerts", "Refills after low pressure", "Ref Refill"), ("Signal Times", "The train's own signal came on", "Ref Signal")],
               "Four figures: other alerts, long ones, refills after low pressure, and times the train's own low-pressure signal came on."),
        k.chart("months", "clusteredColumnChart", g.at("main", 0, 4), k.col("Month", "Month"), [k.m("Other Alerts", "Alerts")], ("text", "Other alerts, by month"), ("text", "Number of alerts, March to August"), "Column chart of other alerts by month.", colours=["anchor"], labels=True, units=1, precision=0, sort=P.by_column("Month", "Month")),
        k.chart("bands", "clusteredColumnChart", g.at("main", 4, 4), k.col("Length Band", "Length"), [k.m("Band Alerts", "Alerts")], ("text", "How long they lasted"), ("text", "Number of alerts"), "Column chart of other alerts by how long they lasted.", colours=["anchor"], labels=True, units=1, precision=0, sort=P.by_column("Length Band", "Length")),
        k.table("list", g.at("main", 8, 4), [k.col("Run", "Started"), k.col("Kind", "Kind", "What it looks like"), k.m("Other Hours", "Hours")], ("text", "The list, longest first"), None, "Table of the other alerts with start, kind and length in hours.", sort=k.by("Other Hours") if hasattr(k, "by") else P.by_measure("_Measures", "Other Hours"))])
    # ------------------------------------------------ 4 Guide
    k = K(header=48); g = k.grid; g.row("top", 128); g.row("low", 216, section=False); g.row("made", None, section=False)
    out["PageGuide"] = ("Guide", k, k.shell(("text", "Weekend Project 4 of 10. How to read this report, and what it assumes"), ("text", "Data: MetroPT-3, Davari, Veloso, Ribeiro and Gama, UCI 791, CC BY 4.0. An independent exercise, no link with the metro operator"), nav_width=NAV) + [
        k.table("pages", g.at("top", 0, 12), [k.col("Guide Page", "Page"), k.col("Guide Page", "Question", "Question it answers"), k.col("Guide Page", "How to use it")], ("text", "Pages"), None, "Table of the pages and the question each one answers.", sort=P.by_column("Guide Page", "Page")),
        k.table("words", g.at("low", 0, 6), [k.col("Word", "Term"), k.col("Word", "Meaning")], ("text", "Words"), None, "Table of terms and what they mean.", sort=P.by_column("Word", "Term")),
        k.table("assume", g.at("low", 6, 6), [k.col("Assumption", "Assumption"), k.col("Assumption", "Used"), k.col("Assumption", "Basis")], ("text", "What the figures assume"), None, "Table of the assumptions and their basis.", sort=P.by_column("Assumption", "Assumption")),
        k.table("made", g.at("made", 0, 12), [k.col("Build Step", "Part"), k.col("Build Step", "What it does"), k.col("Build Step", "Why it is there")], ("text", "How the figures were made, in Microsoft Fabric"), None, "Table of the parts of Microsoft Fabric that were used and why.", sort=P.by_column("Build Step", "Part"))])
    return out
