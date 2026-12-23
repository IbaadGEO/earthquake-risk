"""Download every M5.5+ earthquake since 1990 from the USGS catalogue into data/quakes.csv."""
from datetime import date
from io import StringIO
from urllib.request import urlopen

import pandas as pd

API = "https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&eventtype=earthquake&minmagnitude=5.5"
# Two halves: the API refuses more than 20,000 rows per request.
HALVES = [("1990-01-01", "2008-01-01"), ("2008-01-01", date.today().isoformat())]

parts = []
for start, end in HALVES:
    with urlopen(f"{API}&starttime={start}&endtime={end}", timeout=120) as r:
        parts.append(pd.read_csv(StringIO(r.read().decode())))
quakes = pd.concat(parts).drop_duplicates("id").sort_values("time")
quakes[["time", "latitude", "longitude", "depth", "mag", "place", "id"]].to_csv("data/quakes.csv", index=False)
print(f"{len(quakes):,} earthquakes, {quakes.time.min()} to {quakes.time.max()}")
