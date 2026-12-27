"""Every choice in one place. The readings are real. The limit is a choice, and a slider."""
LIMIT = 15                                   # minutes without a rest before the alert, shown first
LIMITS = list(range(5, 61, 5))
LONG_HOURS = 4                               # an alert that lasted at least this long is "long"
REFILL_BAR = 7                               # a run that starts below this pressure is a refill, not a leak sign
NEED_HOURS = 2                               # warning the train operator needs (Veloso et al., Scientific Data 2022)
WEEKS = 26.31                                # 1 March 00:00 to 1 September 03:59:50, 2020
# the four failure reports as the source gives them; a run belongs to a report when the two overlap
REPORTS = [("A", "18 April", (2020, 4, 18, 0, 0), (2020, 4, 18, 23, 59)), ("B", "29 May", (2020, 5, 29, 23, 30), (2020, 5, 30, 6, 0)),
           ("C", "5 June", (2020, 6, 5, 10, 0), (2020, 6, 7, 14, 30)), ("D", "15 July", (2020, 7, 15, 14, 30), (2020, 7, 15, 19, 0))]
KINDS = ["In a reported leak", "Refill from low pressure", "Not in any report"]
CHART_END = 275                              # the 15 July chart ends here: minutes after the run began, 19:00
EMAIL_SECONDS = (72, 70)                     # measured: reading that passed the limit sent, email received (replay of 27 December 2026)
