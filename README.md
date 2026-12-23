<div align="center">

# Earthquake risk forecast

[Open the live globe](https://ibaadgeo.github.io/earthquake-risk/) · [Results](#results) · [Run it](#run-it) · [Sources](#sources)

<a href="https://ibaadgeo.github.io/earthquake-risk/"><img src="docs/globe.png" width="820" alt="Globe centred on the western Pacific with the 2025 risk forecast in amber. White dots mark 2025 earthquakes inside the riskiest 5% of cells and blue dots those outside; 202 of the 257 cells hit were inside."></a>

<sub>By [Ibaad Sidik](https://github.com/IbaadGEO)</sub>

</div>

Which parts of the world will probably see a magnitude 5.5+ earthquake in a given year?

The world is split into 16,200 cells of 2° × 2°. For each cell and year, a gradient boosting model uses only the earthquakes from earlier years. It was trained on 2000 to 2014 and tested on 2018 to 2025.

## Results

| Ranking | Hit cells inside the riskiest 5% | ROC AUC | PR AUC |
|---|:---:|:---:|:---:|
| Gradient boosting | 79.5% | 0.972 | 0.486 |
| Past average per cell | 79.8% | 0.946 | 0.479 |
| Past average, smoothed over 250 km | 65.7% | 0.955 | 0.352 |

**The model does not beat the past average on the top 5%.** Each was ahead in four of the eight test years. The model's higher ROC AUC comes from ordering the quieter cells better.

- The riskiest 5% of cells is 6.7% of the Earth's surface, because cells near the equator are larger.
- 153 of the 2,114 hits were in cells with no M5.5+ since 1990. The model's top 5% held none of them.
- The model expected 2,246 hit cells over the eight years, 6% more than the 2,114 that happened.
- Aftershocks are included, so one large earthquake can account for several hit cells.

## Run it

Needs Python 3.11 or newer.

```
pip install -r requirements.txt
python download.py
python forecast.py
python -m http.server 8790 -d docs
```

Then open http://localhost:8790. The earthquake data is already in `data/`, so `download.py` is only needed to update it. `python test_forecast.py` checks the grid, the scoring, and that no feature uses the forecast year.

The 2027 forecast needs a rerun of `download.py` and `forecast.py` after the 31st of December to include all of 2026.

## Sources

Earthquakes: [USGS catalogue](https://earthquake.usgs.gov/fdsnws/event/1/). Land outlines: [Natural Earth](https://www.naturalearthdata.com/). Globe: [Globe.gl](https://github.com/vasturiano/globe.gl).

## Notices

A learning project, not for safety or planning decisions.

## Licence

© 2026 [Ibaad Sidik](https://github.com/IbaadGEO). The code is available under the [MIT licence](LICENSE). Globe.gl is bundled under [its own MIT licence](docs/globe.gl.LICENSE.txt). USGS earthquake data and Natural Earth outlines are in the public domain.
