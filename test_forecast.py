"""Self-check: python test_forecast.py"""
from datetime import date

import numpy as np

from forecast import FIRST, area, cell_of, features, smooth, span, top_share

# Map edges land in real cells, and both sides of the date line agree.
assert cell_of(90, 0) < 16200 and cell_of(-90, -180) == 0
assert cell_of(10, 180) == cell_of(10, -180)

# Changing the forecast year or later must not change that year's features.
rng = np.random.default_rng(0)
g = rng.poisson(0.05, (16200, 30)).astype(float)
g2 = g.copy()
g2[:, 20:] = 99
yr = FIRST + 20
assert np.array_equal(features([g, smooth(g, 250)], yr), features([g2, smooth(g2, 250)], yr))
assert not np.array_equal(features([g], yr + 1), features([g2], yr + 1))

# Smoothing keeps a uniform rate uniform and spreads across the date line.
assert np.allclose(smooth(area[:, None], 700)[:, 0], area)
one = np.zeros((16200, 1)); one[cell_of(0, 179)] = 1
s = smooth(one, 250)[:, 0]
assert np.isclose(s[cell_of(0, -179)], s[cell_of(0, 177)])

# All-tied scores earn exactly the random share.
hit = rng.random(1000) < 0.1
assert np.isclose(top_share(np.zeros(1000), hit), 0.05)
assert top_share(hit.astype(float), hit, hit.mean()) == 1
# In December next year is forecast; in January last year joins the test and nothing further ahead is added.
assert span(date(2026, 12, 21)) == (range(2018, 2026), 2027)
assert span(date(2027, 1, 2)) == (range(2018, 2027), 2027)
print("ok")
