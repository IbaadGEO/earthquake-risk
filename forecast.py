"""Yearly M5.5+ risk per 2 x 2 degree cell: features, model, baselines, test scores and globe data."""
import json

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score

FIRST = 1990
TRAIN, CHECK, TEST_FROM = range(2000, 2015), range(2015, 2018), 2018
NLAT, NLON = 90, 180
TOP = 0.05

lat = np.repeat(np.arange(-89, 90, 2.0), NLON)
lon = np.tile(np.arange(-179, 180, 2.0), NLAT)
area = np.cos(np.radians(lat))


def cell_of(la, lo):
    row = np.clip((np.asarray(la) + 90) // 2, 0, NLAT - 1).astype(int)
    col = ((np.asarray(lo) + 180) // 2).astype(int) % NLON  # +180 and -180 are the same meridian
    return row * NLON + col


def span(latest):
    """Test years and last forecast year, given the date of the newest earthquake.

    A year is scored once the next one has started. The next year is forecast from December, so a few
    days of January never become a forecast for the year after.
    """
    return range(TEST_FROM, latest.year), latest.year + (latest.month == 12)


def count_grid(q, last):
    grid = np.zeros((NLAT * NLON, last - FIRST + 1))
    np.add.at(grid, (cell_of(q.latitude, q.longitude), q.year - FIRST), 1)
    return grid


def smooth(grid, km):
    """Gaussian average over neighbours, scaled so each value is still 'earthquakes per cell'."""
    la, lo = np.radians(lat), np.radians(lon)
    xyz = np.c_[np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]
    out = np.empty_like(grid)
    for rows in np.array_split(np.arange(len(grid)), 20):  # in blocks, the full matrix needs 2 GB
        k = np.exp((xyz[rows] @ xyz.T - 1) * (6371 / km) ** 2)  # Gaussian on a sphere, km = standard deviation
        out[rows] = (k @ grid) / (k @ area)[:, None] * area[rows, None]
    return out


def features(grids, year):
    """Average so far, last year and last 5 years, for each grid. Uses years before `year` only."""
    n = year - FIRST
    return np.column_stack([f for g in grids for f in (g[:, :n].mean(1), g[:, n - 1], g[:, n - 5:n].mean(1))])


def top_share(score, hit, frac=TOP):
    """Share of hits inside the top `frac` of cells. Cells tied at the cut-off count pro rata."""
    k = round(len(score) * frac)
    cut = np.sort(score)[-k]
    above, tied = score > cut, score == cut
    return (hit[above].sum() + hit[tied].sum() * (k - above.sum()) / tied.sum()) / hit.sum()


def main():
    q = pd.read_csv("data/quakes.csv")
    q["time"] = pd.to_datetime(q.time, format="ISO8601")
    q["year"] = q.time.dt.year
    last = int(q.year.max())
    test_years, final = span(q.time.max())
    counts = count_grid(q, last)
    grids = [counts, smooth(counts, 250), smooth(counts, 700)]
    hits = counts > 0
    y = lambda yr: hits[:, yr - FIRST]

    model = HistGradientBoostingClassifier(max_iter=90, learning_rate=0.06, max_leaf_nodes=8,
                                           l2_regularization=1.0, early_stopping=False, random_state=0)
    model.fit(np.vstack([features(grids, t) for t in TRAIN]), np.concatenate([y(t) for t in TRAIN]))

    scores = {t: {"model": model.predict_proba(features(grids, t))[:, 1],
                  "past average": features(grids, t)[:, 0],
                  "past average, smoothed 250 km": features(grids, t)[:, 3]} for t in range(CHECK[0], final + 1)}

    def summary(years):
        hit = np.concatenate([y(t) for t in years])
        rows = {}
        for name in scores[years[0]]:
            s = np.concatenate([scores[t][name] for t in years])
            # The top 5% is picked separately each year, then hits are pooled over the years.
            caught = sum(top_share(scores[t][name], y(t)) * y(t).sum() for t in years)
            rows[name] = {"roc_auc": roc_auc_score(hit, s), "pr_auc": average_precision_score(hit, s),
                          "top5": caught / hit.sum()}
        return pd.DataFrame(rows).T

    test = summary(test_years)
    print("2015-2017 check years\n", summary(CHECK).round(3), f"\n\n2018-{test_years[-1]} test years\n", test.round(3))

    years = pd.DataFrame([{"year": t, "cells hit": int(y(t).sum()),
                           **{n: top_share(s, y(t)) for n, s in scores[t].items()}} for t in test_years])
    print("\n", years.round(3).to_string(index=False))

    hit = np.concatenate([y(t) for t in test_years])
    p = np.concatenate([scores[t]["model"] for t in test_years])
    k = round(TOP * len(area))
    order = {t: np.argsort(-scores[t]["model"], kind="stable")[:k] for t in range(test_years[0], final + 1)}
    top_area = np.mean([area[order[t]].sum() / area.sum() for t in test_years])
    new = {t: y(t) & (counts[:, :t - FIRST].sum(1) == 0) for t in test_years}
    print(f"\nExpected hit cells {p.sum():.0f}, actual {hit.sum()}. Base rate {hit.mean():.2%}")
    print(f"The top 5% of cells is {top_area:.1%} of the Earth's surface")
    print(f"{sum(n.sum() for n in new.values())} hits fell in cells with no M5.5+ since 1990; "
          f"the model's top 5% held {sum(new[t][order[t]].sum() for t in test_years)}")

    test.to_csv("results/test_scores.csv", float_format="%.4f")
    years.to_csv("results/test_by_year.csv", index=False, float_format="%.4f")

    out = {"updated": q.time.max().strftime("%Y-%m-%d"), "lastFull": test_years[-1], "topArea": round(top_area, 4),
           "test": {"model": round(test.top5["model"], 4), "average": round(test.top5["past average"], 4)}, "years": {}}
    for t in range(test_years[0], final + 1):
        s = scores[t]["model"]
        top = np.zeros(len(s), bool)
        top[order[t]] = True
        e = q[q.year == t]
        c = cell_of(e.latitude, e.longitude)
        out["years"][t] = {
            "risk": [round(float(v) * 1000) for v in s],
            "top": np.flatnonzero(top).tolist(),
            "hit": int(y(t).sum()) if t <= last else 0,
            "caught": int((y(t) & top).sum()) if t <= last else 0,
            "average": round(float(top_share(scores[t]["past average"], y(t))), 4) if t in test_years else None,
            "quakes": [[round(a, 2), round(b, 2), m, int(d), str(pl), int(top[i]), int(i)] for a, b, m, d, pl, i in
                       zip(e.latitude, e.longitude, e.mag, e.time.dt.day_of_year, e.place.fillna("Unnamed location"), c)]}
    with open("docs/data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"), ensure_ascii=False)


if __name__ == "__main__":
    main()
