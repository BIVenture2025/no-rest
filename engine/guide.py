"""Words of the Guide page. Numbers come from settings.py, so they cannot drift from the calculation."""
import settings as S
GUIDE_PAGES = [("Rest", "What changes when the compressor has an air leak?", "Pick one of the four reported leaks."),
               ("Alert", "What would an alert have found, and how early?", "Move the slider to change when the alert goes off."),
               ("Others", "What about the alerts that no report explains?", "The slider works here too. The list shows the longest first.")]
WORDS = [("Compressor", "The machine that makes compressed air. Here: on a metro train"),
         ("Run", "The time it works without a rest. It rests when the tank is full"), ("Air leak", "Air escapes, so the tank never gets full and the compressor cannot rest"),
         ("bar", "Unit of pressure. The usual range here is 8 to 10 bar"), ("Refill", f"A run that starts below {S.REFILL_BAR} bar, often after the train was switched off")]
ASSUMPTIONS = [("Alert after", f"{S.LIMIT} minutes", "My choice: almost 4 times the longest run in February"),
    ("Healthy month", "February 2020", "No failure is reported before April"), ("Reported leak", "The run overlaps the reported time", "Four reports, UCI 791"),
    ("Low pressure", "The train's own signal, below 7 bar", "UCI 791"), ("Frozen sensors", "Every value the same for 5 minutes", "They end a run, and are not drawn"),
    ("Missing readings", "A gap over 10 minutes ends a run", "The machine may have rested")]
STEPS = [("Eventstream", "Takes the readings one by one, as a machine would send them", "One door for live data. Nothing to refresh"),
    ("Eventhouse", "Keeps 1,516,948 readings. One rule counts the minutes without a rest", "Made for readings in order of time. The rule runs over all of them in seconds"),
    ("Activator", "Asks the rule every minute and sends an email", f"In the test the email came {S.EMAIL_SECONDS[0]} seconds after the reading"),
    ("Lakehouse", "Keeps the raw file and the results", "The same place as in episode 3"), ("This report", "Reads a copy of the results", "The public link does not depend on Fabric")]
