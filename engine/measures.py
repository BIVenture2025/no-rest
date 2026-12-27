"""The report's measures and DAX functions, each with a description."""
FM = {"int": "#,0", "one": "#,0.0", "bar": "0.0", "min": '0.0" min"', "hrs": '#,0.0" h"'}
COLOURS = [("Quiet", "ink"), ("Muted", "ink_2"), ("Accent", "anchor")]
FUNCTIONS = [
    ("Local.Setting", "( settingName : STRING )", "LOOKUPVALUE ( Setting[Value], Setting[Setting], settingName )", "One value from the settings table. @param settingName the name as stored."),
    ("Local.Alerts", "( lowestMinutes : DOUBLE )", "COUNTROWS ( FILTER ( Run, Run[Minutes] >= lowestMinutes ) ) + 0", "Runs that last at least this long, for the runs in the filter. Each one gives one alert. @param lowestMinutes minutes without a rest before the alert."),
    ("Local.LeakRun", "( leakCode : STRING, lowestMinutes : DOUBLE )", "CALCULATE ( MIN ( Run[Started] ), Run[Leak] = leakCode, Run[Minutes] >= lowestMinutes )", "Start of the first run in a reported leak that gives an alert. @param leakCode the letter of the leak. @param lowestMinutes minutes without a rest before the alert."),
    ("Local.LowTime", "( leakCode : STRING, lowestMinutes : DOUBLE )", "VAR RunStart = Local.LeakRun ( leakCode, lowestMinutes )\nVAR RunEnd = CALCULATE ( MAX ( Run[Ended] ), Run[Started] = RunStart )\nRETURN\n\tCALCULATE ( MIN ( 'Low Pressure'[Started] ), 'Low Pressure'[After Gap] = 0, 'Low Pressure'[Started] >= RunStart, 'Low Pressure'[Started] <= RunEnd )", "When the train's own low-pressure signal came on during that run; blank when it did not. @param leakCode the letter of the leak. @param lowestMinutes minutes without a rest before the alert."),
    ("Local.HoursText", "( durationMinutes : DOUBLE )", "VAR WholeMinutes = ROUND ( durationMinutes, 0 )\nVAR HourPart = INT ( DIVIDE ( WholeMinutes, Local.Setting ( \"Minutes in an hour\" ) ) )\nVAR MinutePart = WholeMinutes - HourPart * Local.Setting ( \"Minutes in an hour\" )\nRETURN\n\tIF ( HourPart > 0, HourPart & \" h \", \"\" ) & MinutePart & \" min\"", "A duration in words. @param durationMinutes the duration in minutes."),
    ("Local.Times", "( howMany : INT64 )", "FORMAT ( howMany, \"#,0\" ) & IF ( howMany = 1, \" other time\", \" other times\" )", "A count with the right word. @param howMany the count."),
]
M = []
def m(name, dax, fmt, folder, doc): M.append((name, dax, fmt, folder, doc))
OUT = "Kind[In Report] = 0"
# ---- inputs
m("Limit Chosen", "SELECTEDVALUE ( 'Alert After'[Alert After], Local.Setting ( \"Alert after, minutes\" ) )", '0" min"', "Inputs", "Minutes without a rest before the alert, set by the slider.")
m("Leak Chosen", "SELECTEDVALUE ( Leak[Leak], \"C\" ) // dax-ok: STATIC_TEXT the leak shown first", "", "Inputs", "Letter of the leak that is picked; 5 June when none is.")
# ---- rest
m("Usual Run", "CALCULATE ( MEDIAN ( Run[Minutes] ), Month[Healthy] = 1 )", "min", "Rest", "Middle length of a run in the healthy month.")
m("Longest Healthy Run", "CALCULATE ( MAX ( Run[Minutes] ), Month[Healthy] = 1 )", "min", "Rest", "Longest run in the healthy month.")
m("Longest Leak Run", "DIVIDE ( CALCULATE ( MAX ( Run[Minutes] ), Kind[In Report] = 1 ), Local.Setting ( \"Minutes in an hour\" ) )", "hrs", "Rest", "Longest run in a reported leak, hours.")
m("Readings", "SUM ( Day[Readings] )", "int", "Rest", "Readings in the filter.")
m("Healthy Pressure", "CALCULATE ( AVERAGE ( Trace[Pressure] ), Trace[Case] = \"H\" )", "bar", "Rest", "Pressure on the healthy day, bar.")
m("Leak Pressure", "VAR LeakPicked = [Leak Chosen]\nRETURN\n\tCALCULATE ( AVERAGE ( Trace[Pressure] ), Trace[Case] = LeakPicked )", "bar", "Rest", "Pressure around the leak that is picked, bar.")
m("Leak Run Minutes", "VAR RunStart = Local.LeakRun ( [Leak Chosen], [Limit Chosen] )\nRETURN\n\tCALCULATE ( MAX ( Run[Minutes] ), Run[Started] = RunStart )", "int", "Rest", "Length of the first long run of the leak that is picked, minutes.")
DAYMAX = "VAR LongestReported = CALCULATE ( MAX ( Run[Minutes] ), Kind[In Report] = 1 )\nVAR LongestOther = CALCULATE ( MAX ( Run[Minutes] ), Kind[In Report] = 0 )\nRETURN\n\tIF ( LongestReported {} LongestOther, DIVIDE ( {}, Local.Setting ( \"Minutes in an hour\" ) ) )"
m("Day In Report", DAYMAX.format(">", "LongestReported"), "one", "Rest", "Longest run of the day in hours, when it belongs to a reported leak.")
m("Day Not In Report", DAYMAX.format("<=", "LongestOther"), "one", "Rest", "Longest run of the day in hours, when it does not belong to a reported leak.")
# ---- alert
m("Alerts", "Local.Alerts ( [Limit Chosen] )", "int", "Alert", "Alerts in the filter.")
m("Leaks Caught", "VAR LowestMinutes = [Limit Chosen]\nRETURN\n\tCALCULATE ( DISTINCTCOUNT ( Run[Leak] ), Kind[In Report] = 1, Run[Minutes] >= LowestMinutes ) + 0", "0", "Alert", "Reported leaks with at least one alert.")
m("Leaks", "CALCULATE ( COUNTROWS ( Leak ), REMOVEFILTERS ( Leak ) )", "0", "Alert", "Reported leaks.")
m("Other Alerts", f"CALCULATE ( [Alerts], {OUT} )", "int", "Alert", "Alerts outside the reported leaks.")
m("Others a Week", "DIVIDE ( [Other Alerts], Local.Setting ( \"Weeks tested\" ) )", "0.0", "Alert", "Alerts outside the reported leaks, per week.")
m("Alert Time", "VAR LowestMinutes = [Limit Chosen]\nRETURN\n\tLocal.LeakRun ( [Leak Chosen], LowestMinutes ) + DIVIDE ( LowestMinutes, Local.Setting ( \"Minutes in a day\" ) )", "d mmm yyyy hh:nn", "Alert", "When the first alert of the leak goes off.")
m("Low Time", "Local.LowTime ( [Leak Chosen], [Limit Chosen] )", "d mmm yyyy hh:nn", "Alert", "When the train's own low-pressure signal came on during the run.")
m("Warning", "VAR SignalTime = [Low Time]\nRETURN\n\tIF ( NOT ISBLANK ( SignalTime ), ( SignalTime - [Alert Time] ) * Local.Setting ( \"Minutes in a day\" ) )", "0", "Alert", "Minutes between the alert and the low-pressure signal.")
m("Warning 15 July", "CALCULATE ( [Warning], Leak[Leak] = \"D\" )", '0" min"', "Alert", "Warning time of the one leak in which the low-pressure signal came on.")
m("Warning Text", "Local.HoursText ( [Warning 15 July] )", "", "Alert", "Warning time in words.")
m("Alert At", "FORMAT ( [Alert Time], \"d mmm, hh:nn\" )", "", "Alert", "When the alert goes off, as text.")
m("Low At", "IF ( ISBLANK ( [Low Time] ), \"Not while it ran\", FORMAT ( [Low Time], \"d mmm, hh:nn\" ) )", "", "Alert", "When the low-pressure signal came on, as text.")
m("Run Length", "Local.HoursText ( [Leak Run Minutes] )", "", "Alert", "Length of the first long run, as text.")
PHASE = "VAR AlertMinute = [Limit Chosen]\nVAR SignalTime = Local.LowTime ( \"D\", AlertMinute )\nVAR LastMinute = Local.Setting ( \"Chart end, minutes\" )\nRETURN\n\tCALCULATE ( AVERAGE ( Trace[Pressure] ), Trace[Case] = \"D\", KEEPFILTERS ( Trace[Minute Number] <= LastMinute ), {} )"
m("Pressure Before", PHASE.format("KEEPFILTERS ( Trace[Minute Number] < AlertMinute )").replace("VAR SignalTime = Local.LowTime ( \"D\", AlertMinute )\n", ""), "bar", "Alert", "Pressure on 15 July until the alert, bar.")
m("Pressure After", PHASE.format("KEEPFILTERS ( Trace[Minute Number] >= AlertMinute ), KEEPFILTERS ( Trace[Clock] < SignalTime )"), "bar", "Alert", "Pressure on 15 July from the alert until the low-pressure signal, bar.")
m("Pressure Low", PHASE.format("KEEPFILTERS ( Trace[Clock] >= SignalTime )"), "bar", "Alert", "Pressure on 15 July after the low-pressure signal, bar.")
m("In Reports At Limit", "VAR LowestMinutes = MAX ( 'Limit Step'[Minutes] )\nRETURN\n\tCALCULATE ( Local.Alerts ( LowestMinutes ), Kind[In Report] = 1 )", "int", "Alert", "Alerts in the reported leaks, for the limit on the axis.")
m("Others At Limit", f"VAR LowestMinutes = MAX ( 'Limit Step'[Minutes] )\nRETURN\n\tCALCULATE ( Local.Alerts ( LowestMinutes ), {OUT} )", "int", "Alert", "Alerts outside the reported leaks, for the limit on the axis.")
# ---- others
LONG = "Local.Setting ( \"Long alert, hours\" ) * Local.Setting ( \"Minutes in an hour\" )"
m("Long Others", f"CALCULATE ( Local.Alerts ( {LONG} ), {OUT} )", "int", "Others", "Alerts outside the reported leaks that lasted long.")
m("Refill Alerts", "CALCULATE ( [Alerts], Kind[Kind] = \"Refill from low pressure\" )", "int", "Others", "Alerts while the tank fills again from low pressure.")
m("Signal Times", "COUNTROWS ( 'Low Pressure' )", "int", "Others", "Times the train's own low-pressure signal came on.")
m("Signal After Gap", "CALCULATE ( [Signal Times], 'Low Pressure'[After Gap] = 1 )", "int", "Others", "Times the signal came on right after a gap in the readings.")
m("Band Alerts", f"VAR LowMinutes = MAX ( SELECTEDVALUE ( 'Length Band'[From Minutes] ), [Limit Chosen] )\nVAR HighMinutes = SELECTEDVALUE ( 'Length Band'[To Minutes] )\nRETURN\n\tCALCULATE ( COUNTROWS ( FILTER ( Run, Run[Minutes] >= LowMinutes && Run[Minutes] < HighMinutes ) ), {OUT} ) + 0", "int", "Others", "Alerts outside the reported leaks, by how long they lasted.")
m("Other Hours", f"VAR LongestMinutes = CALCULATE ( MAX ( Run[Minutes] ), {OUT} )\nRETURN\n\tIF ( LongestMinutes >= [Limit Chosen], DIVIDE ( LongestMinutes, Local.Setting ( \"Minutes in an hour\" ) ) )", "one", "Others", "Length of an alert outside the reported leaks, hours.")
# ---- words
m("Headline Rest", "\"A healthy compressor rests after about \" & FORMAT ( [Usual Run], \"0\" ) & \" minutes. With an air leak it worked up to \" & FORMAT ( [Longest Leak Run], \"0\" ) & \" hours without a rest\"", "", "Headlines", "Headline of the Rest page.")
m("Ref Usual", "\"Half of the runs in February are shorter\" // dax-ok: STATIC_TEXT a card note must be a measure", "", "Card notes", "What the usual run means.")
m("Ref Healthy", "\"In February 2020, \" & FORMAT ( CALCULATE ( COUNTROWS ( Run ), Month[Healthy] = 1 ), \"#,0\" ) & \" runs\"", "", "Card notes", "Runs in the healthy month.")
m("Ref Leak Run", "\"From 5 June 2020, one of \" & [Leaks] & \" reported leaks\"", "", "Card notes", "Where the longest run belongs.")
m("Ref Readings", "\"February to August 2020, \" & FORMAT ( COUNTROWS ( Day ), \"0\" ) & \" days\"", "", "Card notes", "Period of the readings.")
m("Sub Pressure", "\"Pressure in bar, by hour. At hour 0 the long run of \" & LOOKUPVALUE ( Leak[Leak Day], Leak[Leak], [Leak Chosen] ) & \" begins\"", "", "Titles", "The leak on the chart.")
m("Headline Alert", "\"An alert after \" & [Limit Chosen] & \" minutes without a rest finds \" & [Leaks Caught] & \" of \" & [Leaks] & \" reported leaks. It also goes off \" & Local.Times ( [Other Alerts] )", "", "Headlines", "Headline of the Alert page; follows the slider.")
m("Ref Caught", "\"Of \" & [Leaks] & \" air leaks in the reports\"", "", "Card notes", "Number of reported leaks.")
m("Ref Others", "\"About \" & FORMAT ( [Others a Week], \"0.0\" ) & \" a week, March to August\"", "", "Card notes", "Other alerts per week.")
m("Ref Warning", "IF ( ROUND ( [Warning 15 July], 0 ) >= Local.Setting ( \"Warning needed, hours\" ) * Local.Setting ( \"Minutes in an hour\" ), \"Enough: \", \"Too short: \" ) & \"the operator needs \" & Local.Setting ( \"Warning needed, hours\" ) & \" hours\"", "", "Card notes", "Warning time against what the operator needs.")
m("Ref Limit", "\"The longest run in February: \" & FORMAT ( [Longest Healthy Run], \"0.0\" ) & \" minutes\"", "", "Card notes", "The limit against the healthy month.")
m("Headline Others", "FORMAT ( [Other Alerts], \"#,0\" ) & \" other alerts in six months. \" & [Long Others] & \" lasted over \" & Local.Setting ( \"Long alert, hours\" ) & \" hours, as long as the reported leaks, and no report mentions them\"", "", "Headlines", "Headline of the Others page; follows the slider.")
m("Ref Long", "\"Over \" & Local.Setting ( \"Long alert, hours\" ) & \" hours without a rest\"", "", "Card notes", "What counts as long.")
m("Ref Refill", "\"They start below \" & Local.Setting ( \"Refill below, bar\" ) & \" bar\"", "", "Card notes", "What counts as a refill.")
m("Ref Signal", "FORMAT ( [Signal After Gap], \"0\" ) & \" of them right after a gap in the readings\"", "", "Card notes", "The signal mostly comes on when the train starts.")
MEASURES = M
