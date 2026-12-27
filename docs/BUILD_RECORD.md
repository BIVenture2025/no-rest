# Build record: No Rest

Built on 27 December 2026.

## Sources
| Used | Source |
|---|---|
| 1,516,948 readings, one about every 10 seconds, 1 February to 1 September 2020, and the four failure reports | MetroPT-3, UCI Machine Learning Repository, data set 791, CC BY 4.0 |
| The operator needs two hours of warning; how the low-pressure signal works | Veloso, Ribeiro, Gama and Pereira, *The MetroPT dataset for predictive maintenance*, Scientific Data 9, 764 (2022) |

## Decisions
| Decision | Why |
|---|---|
| The question changed from "before it stops" to "in time" | The data shows that a leaking compressor does not stop. It cannot rest |
| One rule with one number, no trained model | Four reported leaks are too few to train on, and everybody can check a rule |
| 15 minutes | Almost four times the longest run in February. Every limit from 5 to 60 minutes finds all four leaks |
| A gap of 10 minutes, or five minutes of frozen sensors, ends a run | Without this, 22 to 25 June looks like a run of 62 hours, with every sensor stuck on one value |
| Four parts of Fabric | A door for live data, a store that reads in order of time, an alert, and a place for files |

## Checks
| Check | Result |
|---|---|
| Rule in KQL against a separate count in plain Python, reading by reading | 65,350 figures, 0 different |
| Report figures against the same count, in Power BI Desktop and online | 902 of 902 |
| Live test: 2,347 readings of 15 July 2020, replayed 60 times faster | All arrived, within 3 seconds. Two runs passed 15 minutes, two emails came: 72 and 70 seconds after the reading |
| Headlines | Read at all 12 limits |
| Slider online, by hand | 60 minutes shows "too short"; a typed 32 goes to 30; the pages stay in step; the four leaks change the chart |

## Faults found while building, and how
| Fault | Found by |
|---|---|
| Frozen sensors looked like the longest run of all | Listing the longest runs |
| A line in the chart of 15 July joined points across a gap | Looking at the page |
| "2 h 0 min" shown next to "too short" for a need of two hours | Reading the headline at every limit |

## Limits
- One compressor, on one metro train. A factory compressor can behave differently.
- Four reported leaks, all in the same period. The rule may do worse elsewhere.
- It sees a leak minutes after the long run starts, not days before.
- 26 other alerts at 15 minutes. The source does not say whether its list of failures is complete, so they are neither proven leaks nor proven false alarms.
- One entry of the source's failure table names a repair a month before the failure (30 April for 29 May).
- Only 15 July has a warning time: in the other three leaks the low-pressure signal did not come on while the compressor ran.
- The alert was tested with replayed readings, not with a real machine.
