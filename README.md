<div align="center">

# Earthquake risk forecast

**Yearly risk of a magnitude 5.5 or larger earthquake in 2° cells worldwide, tested on 2018 to 2025 against the past average**

[![Live globe](https://img.shields.io/badge/live_globe-ibaadgeo.github.io-ff7030?style=flat-square)](https://ibaadgeo.github.io/earthquake-risk/) ![Data: USGS](https://img.shields.io/badge/data-USGS_catalogue-2f9e44?style=flat-square) [![Code: MIT](https://img.shields.io/badge/code-MIT-868e96?style=flat-square)](LICENSE)

<a href="https://ibaadgeo.github.io/earthquake-risk/"><img src="docs/globe.webp" width="100%" alt="Rotating globe, 2018 to 2026. Forecast risk is shaded from blue to orange along the plate boundaries. White spikes are earthquakes inside the riskiest 5% of cells, pink spikes are outside."></a>

<sub>Forecast risk and M5.5+ earthquakes, 2018 to 2026. White: inside the riskiest 5% of cells. Pink: outside. 2026 is incomplete and is not scored.</sub>

| **16,200** | **8** | **79.5%** | **79.8%** |
|:---:|:---:|:---:|:---:|
| cells of 2° × 2° | test years | of hit cells in the riskiest 5%, model | same, past average |

**[Open the live globe](https://ibaadgeo.github.io/earthquake-risk/)** · [Results by year](#results-by-year) · [Method](#method) · [References](#references)

<sub>By [Ibaad Sidik](https://github.com/IbaadGEO)</sub>

</div>

I trained a gradient boosting model on the USGS catalogue to rank 2° cells by the chance of at least one M5.5+ earthquake in the following year. Over eight test years it performed no better than ranking cells by their average number of M5.5+ earthquakes since 1990.

## Main results

- The riskiest 5% of cells contained 79.5% of the cells hit from 2018 to 2025 with the model, and 79.8% with the past average.
- Each method scored higher in four of the eight years. The difference was never more than 2 percentage points.
- The model had the higher ROC AUC (0.972 against 0.946), from a better ordering of cells with few earthquakes.
- 153 of the 2,114 hits were in cells with no M5.5+ since 1990. None of these were in the model's riskiest 5%.
- The model expected 2,246 hit cells, 6% more than observed.

| Ranking | Hit cells in the riskiest 5% | ROC AUC | PR AUC |
|---|:---:|:---:|:---:|
| Gradient boosting | 79.5% | **0.972** | **0.486** |
| Past average per cell | **79.8%** | 0.946 | 0.479 |
| Past average, smoothed over 250 km | 65.7% | 0.955 | 0.352 |

<sub>All test years pooled. A cell is hit if it has at least one M5.5+ earthquake in the year. The riskiest 5% is chosen separately each year. Highest in bold.</sub>

Long-term forecasts built from past earthquake locations are the standard reference for this problem. Frankel (1995) mapped seismic hazard in the central and eastern United States from smoothed historical seismicity, and Helmstetter et al. (2007) used the same principle for a time-independent M≥5 forecast in California. Here, smoothing over 250 km lowered the score, because it spreads risk away from narrow plate boundaries.

## Results by year

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/drum-dark.svg">
  <img src="docs/drum-light.svg" width="100%" alt="M5.5+ earthquakes from 2018 to 2025, one line per year, with the hit cells inside the riskiest 5%. The model scored higher in 2019, 2020, 2021 and 2025, the past average in 2018, 2022, 2023 and 2024.">
</picture>

<sub>M5.5+ earthquakes by date. Right: hit cells inside the riskiest 5% for each method, with the higher score emphasised.</sub>

## Method

The globe is divided into 16,200 cells of 2° × 2°. For each cell and year, the inputs are the average yearly count since 1990, the count in the previous year and the average of the previous five years. Each is calculated for the cell itself and for Gaussian-smoothed counts at 250 km and 700 km. Only earthquakes from earlier years are used.

The model is a histogram gradient boosting classifier (Pedregosa et al., 2011), trained on 2000 to 2014, checked on 2015 to 2017 and tested on 2018 to 2025.

Three properties of the grid affect the scores:

- Cells near the equator are larger, so the riskiest 5% of cells cover 6.7% of the Earth's surface.
- Aftershocks are included, so one large earthquake can account for several hit cells.
- The colours on the globe are interpolated between cells. Hovering shows the value for a single cell.

## Run it

Requires Python 3.11 or newer. The earthquake catalogue is included in `data/`.

```bash
pip install -r requirements.txt
python download.py          # only to update the catalogue
python forecast.py
python readme_figure.py     # yearly results figure
python globe_tour.py        # globe animation; also needs playwright, pillow and Chrome
python test_forecast.py     # checks that no input uses the forecast year
python -m http.server 8790 -d docs
```

Then open http://localhost:8790. For a 2027 forecast that includes all of 2026, rerun `download.py` and `forecast.py` after the 31st of December.

## References

- Frankel, A. (1995) 'Mapping seismic hazard in the central and eastern United States', *Seismological Research Letters*, 66(4), pp. 8–21. doi:10.1785/gssrl.66.4.8.
- Helmstetter, A., Kagan, Y. Y. and Jackson, D. D. (2007) 'High-resolution time-independent grid-based forecast for M ≥ 5 earthquakes in California', *Seismological Research Letters*, 78(1), pp. 78–86. doi:10.1785/gssrl.78.1.78.
- Pedregosa, F. et al. (2011) 'Scikit-learn: machine learning in Python', *Journal of Machine Learning Research*, 12, pp. 2825–2830.
- U.S. Geological Survey (2026) *ANSS Comprehensive Earthquake Catalog*. Available at: https://earthquake.usgs.gov/fdsnws/event/1/.

Land outlines are from [Natural Earth](https://www.naturalearthdata.com/). The globe uses [Globe.gl](https://github.com/vasturiano/globe.gl).

## Licence

© 2026 [Ibaad Sidik](https://github.com/IbaadGEO). The code is available under the [MIT licence](LICENSE). Globe.gl is bundled under [its own MIT licence](docs/globe.gl.LICENSE.txt). USGS earthquake data and Natural Earth outlines are in the public domain.
