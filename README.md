# Earthquake risk forecast

**Result: a tie.** I trained a model to pick the places most likely to have a magnitude 5.5+ earthquake each year. Over eight test years it did no better than counting where they had happened before. **[Turn the globe](https://ibaadgeo.github.io/earthquake-risk/)** to see where it ranked highest.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/drum-dark.svg">
  <img src="docs/drum-light.svg" width="100%" alt="Drum record of every M5.5+ earthquake from 2018 to 2025, one line per year, with each year's score beside it. The model scored higher in 2019, 2020, 2021 and 2025; the past average scored higher in 2018, 2022, 2023 and 2024. The gap is never more than 2 percentage points.">
</picture>

The counts on the right say how many of the cells hit that year were inside the 5% ranked riskiest. Each method was ahead in four years, and three of the eight came down to a single cell.

## Turn the globe

<a href="https://ibaadgeo.github.io/earthquake-risk/"><img src="docs/globe.webp" width="100%" alt="Animation: a dark globe makes one turn while the years 2018 to 2026 play through. Risk glows from blue to orange along the plate boundaries. Earthquakes appear as white spikes inside the riskiest 5% of cells and pink spikes outside it, and a running total counts the cells hit."></a>

The risk map changes every January, using only the earthquakes before that year. White spikes landed inside the riskiest 5% of cells and pink ones outside it. 2026 plays too, but it isn't in the scores here because the year hasn't finished. [Open the live globe](https://ibaadgeo.github.io/earthquake-risk/) to pick a year, stop it on a date or see the 2027 forecast.

The colour is blended between cells to make the map easier to read. Point at the globe for a cell's own figure.

## All eight years together

| Ranking | Hit cells inside the riskiest 5% | ROC AUC | PR AUC |
|---|---:|---:|---:|
| Gradient boosting | 79.5% | 0.972 | 0.486 |
| Past average per cell | 79.8% | 0.946 | 0.479 |
| Past average, smoothed over 250 km | 65.7% | 0.955 | 0.352 |

The model's higher ROC AUC comes from ordering the quieter cells better. It has a blind spot, though: 153 of the 2,114 hits were in cells with no M5.5+ since 1990, and its top 5% held none of them.

Three things to know when reading the scores:

- The riskiest 5% of cells is 6.7% of the Earth's surface, because cells near the equator are larger.
- The model expected 2,246 hit cells over the eight years, 6% more than the 2,114 that happened.
- Aftershocks are included, so one large earthquake can account for several hit cells.

## How it works

The world is split into 16,200 cells of 2° × 2°. For each cell and year, a gradient boosting model uses only the earthquakes from earlier years. It was trained on 2000 to 2014 and tested on 2018 to 2025.

## Run it

Needs Python 3.11 or newer. The earthquake data is already in `data/`.

```
pip install -r requirements.txt
python download.py          # only needed to update the data
python forecast.py
python readme_figure.py     # the drum record above
python globe_tour.py        # the moving globe above; also needs playwright, pillow and Chrome
python test_forecast.py     # no feature uses the forecast year
python -m http.server 8790 -d docs
```

Then open http://localhost:8790. The 2027 forecast needs a rerun of `download.py` and `forecast.py` after the 31st of December to include all of 2026.

## Sources

Earthquakes: [USGS catalogue](https://earthquake.usgs.gov/fdsnws/event/1/). Land outlines: [Natural Earth](https://www.naturalearthdata.com/). Globe: [Globe.gl](https://github.com/vasturiano/globe.gl).

## Licence

© 2026 [Ibaad Sidik](https://github.com/IbaadGEO). The code is available under the [MIT licence](LICENSE). Globe.gl is bundled under [its own MIT licence](docs/globe.gl.LICENSE.txt). USGS earthquake data and Natural Earth outlines are in the public domain.
