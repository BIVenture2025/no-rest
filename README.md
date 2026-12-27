# No Rest: seeing an air leak in a compressor in time

*Weekend Project 4 of 10: one factory floor, one question a week, one more tool each time.*

A healthy air compressor works for about two minutes, then rests. With an air leak it cannot rest. One rule in Microsoft Fabric counts the minutes without a rest,
sends an email after 15, and was tested on 1.5 million real readings from the compressor of a metro train in Porto, Portugal, 2020. The result is a four-page Power BI report.

**[Open the live report](https://app.powerbi.com/view?r=eyJrIjoiYzA1YmUzYzUtODZiNy00NjZmLTgwNzAtMTZjZDBlOGFiYzM2IiwidCI6IjQ5MDk0YTAyLTRjNzktNGEyYy1iZDdmLThlZTBmMjgzN2Y0MSJ9)**, no sign-in needed.

**Rebuild guide:** https://biventure2025.github.io/no-rest/docs/guide.html

![Rest page](docs/img/rest.jpg)

## What the data shows

- **Healthy: 1.7 minutes of work, then a rest.** The longest run in February was 4 minutes.
- **With an air leak: 3 to 30 hours without a rest.** Often the pressure still looks normal.
- **An alert after 15 minutes finds all four reported leaks.** On 15 July 2020 it comes 2 hours 40 minutes before the train's own low-pressure signal. The operator needs 2 hours.
- **It also goes off 26 other times, about once a week.** Six of those runs lasted over 4 hours. No report mentions them: missed leaks or false alarms, the data does not say.

![Alert page](docs/img/alert.jpg)

## Open it in five minutes

Download this repository, open `report/P51_NoRest.pbip` in Power BI Desktop and press **Refresh**. The data travels inside the model: no sign-in, no Fabric needed.

## How it is built

| Folder | What is in it |
|---|---|
| `data/` | The four result files that the rule wrote. The raw file (218 MB) is at [UCI](https://archive.ics.uci.edu/dataset/791) |
| `fabric/rest.kql` | Two tables and the rule, in KQL |
| `fabric/setup.py`, `run.py` | Create the Eventhouse, load the readings, write the result files |
| `fabric/live.py`, `replay.py` | Create the Eventstream and the alert, and play recorded readings into them |
| `engine/count.py`, `facts.py` | Count 902 figures again in plain Python, without KQL |
| `engine/build_report.py`, `measures.py`, `pages.py` | Write the Power BI model and report |
| `report/` | The finished Power BI project: 50 measures, 6 DAX functions, 4 pages |
| `checks/` | The expected figures, the query that reads them from the model, and the tool that compares |
| `kit/` | The theme generator and helpers the page builder uses |
| `docs/` | Rebuild guide and build record |

## Known limits

One compressor on one metro train, not a factory machine. Four reported leaks. The rule sees a leak minutes after it starts, not days before. The 15 minutes is a choice.
The alert was tested with replayed readings, not with a real machine. The full list is in [docs/BUILD_RECORD.md](docs/BUILD_RECORD.md).

## Licence and contact

Code: MIT. Data: Davari, N., Veloso, B., Ribeiro, R. and Gama, J. (2021), *MetroPT-3 Dataset*, UCI Machine Learning Repository, https://doi.org/10.24432/C5VW3R, CC BY 4.0. An independent exercise, no link with the metro operator.

Built by Yeong Wai Son, Kuala Lumpur · waisonyeong@gmail.com · [Portfolio](https://biventure2025.github.io)
