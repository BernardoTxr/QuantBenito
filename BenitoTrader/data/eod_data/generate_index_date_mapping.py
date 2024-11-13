import pandas as pd

open_days = pd.read_csv("../open_days.csv", header=None)
open_days[0] = pd.to_datetime(open_days[0])

# Filter days between 2015-01-01 and 2024-01-01, restart the index count with the newly filtered dates, and rename 0 col to be called 'date
# Also discard the first 30 dates
open_days = open_days[(open_days[0] >= "2015-01-01") & (open_days[0] <= "2024-01-01")].rename({0: 'date'}, axis=1)[30:].reset_index().drop(columns=['index'])

open_days.to_csv("../backtest_dates.csv", index=False)
print(open_days)