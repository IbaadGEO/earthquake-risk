"""Draw the README's drum record: every M5.5+ earthquake in the test years, one line per year, with that year's scores."""
import csv
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).parent
THEMES = {
    "dark": dict(bg="#0b1017", line="#263241", ink="#edf1f5", soft="#a9b5c2", trace="#8fa0b3", big="#ff9d2e"),
    "light": dict(bg="#fbf6ea", line="#e2d8c0", ink="#231f18", soft="#6a6152", trace="#5d5547", big="#b85a00"),
}
X0, X1, TOP, ROW, W = 70, 830, 92, 62, 1200


def load():
    quakes = {}
    with open(HERE / "data/quakes.csv", encoding="utf-8") as f:
        for q in csv.DictReader(f):
            t = datetime.fromisoformat(q["time"].replace("Z", "+00:00"))
            start = datetime(t.year, 1, 1, tzinfo=t.tzinfo)
            frac = (t - start) / (datetime(t.year + 1, 1, 1, tzinfo=t.tzinfo) - start)
            quakes.setdefault(t.year, []).append((frac, float(q["mag"])))
    with open(HERE / "results/test_by_year.csv", encoding="utf-8") as f:
        scores = {int(r["year"]): (round(float(r["model"]) * int(r["cells hit"])), round(float(r["past average"]) * int(r["cells hit"])), int(r["cells hit"])) for r in csv.DictReader(f)}
    return quakes, scores


def draw(quakes, scores, c):
    height = TOP + ROW * len(scores) + 44
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" '
           f'font-family="ui-monospace,SFMono-Regular,Consolas,monospace" font-size="17">',
           f'<rect width="{W}" height="{height}" rx="6" fill="{c["bg"]}"/>',
           f'<g fill="{c["soft"]}"><text x="{X0}" y="36">Every M5.5+ earthquake, one line per year</text>'
           f'<text x="980" y="36" text-anchor="end">model</text><text x="1150" y="36" text-anchor="end">past average</text>']
    step = (X1 - X0) / 12
    for m, name in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
        out.append(f'<text x="{X0 + step * m:.0f}" y="66" font-size="14">{name}</text>')
    out.append("</g>")
    for i, (year, (model, average, hit)) in enumerate(scores.items()):
        y = TOP + ROW * i + ROW / 2
        out.append(f'<text x="14" y="{y + 6}" fill="{c["ink"]}">{year}</text>'
                   f'<path d="M{X0} {y}H{X1}" stroke="{c["line"]}"/>')
        small, big = [], []
        for frac, mag in quakes[year]:
            half = 3 * 2.05 ** (mag - 5.5)  # taller for larger magnitudes; not ground motion
            x = X0 + frac * (X1 - X0)
            (big if mag >= 7.5 else small).append(f"M{x:.1f} {y - half:.1f}V{y + half:.1f}")
        out.append(f'<path d="{"".join(small)}" stroke="{c["trace"]}" stroke-width="1.3"/>'
                   f'<path d="{"".join(big)}" stroke="{c["big"]}" stroke-width="3"/>')
        for x, value, ahead in ((980, model, model > average), (1150, average, average > model)):
            out.append(f'<text x="{x}" y="{y + 6}" text-anchor="end" fill="{c["ink"] if ahead else c["soft"]}">{value} of {hit}</text>')
    y = height - 18
    out.append(f'<g fill="{c["soft"]}" font-size="14"><path d="M{X0} {y - 14}v18" stroke="{c["big"]}" stroke-width="3"/>'
               f'<text x="{X0 + 10}" y="{y}">M7.5 or larger. Line height follows magnitude.</text>'
               f'<text x="1150" y="{y}" text-anchor="end">hit cells inside the riskiest 5%</text></g></svg>')
    return "".join(out)


if __name__ == "__main__":
    quakes, scores = load()
    assert sum(m > a for m, a, _ in scores.values()) == 4, "years won changed: update this number, and the count and alt text in README.md"
    for name, colours in THEMES.items():
        (HERE / f"docs/drum-{name}.svg").write_text(draw(quakes, scores, colours), encoding="utf-8")
