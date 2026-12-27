import datetime
import xml.etree.ElementTree as ET

import build

counts = [0, 4, 5, 0, 1, 10, 14, 15, 0] + [0] * 362
weeks = [{"contributionDays": [
    {"contributionCount": c, "weekday": i % 7}
    for i, c in list(enumerate(counts))[w * 7:w * 7 + 7]]} for w in range(53)]
days = [d for w in weeks for d in w["contributionDays"]]

assert build.longest_streak(days) == 4
svg = build.render({"totalContributions": sum(counts), "weeks": weeks}, datetime.date(2026, 11, 20))
ET.fromstring(svg)  # valid XML
assert "prefers-color-scheme:dark" in svg
# Days at 1/5/10/15 and up, plus one legend square each.
assert [svg.count(f'class="l{n}"') for n in (1, 2, 3, 4)] == [3, 2, 3, 2]
print("ok")
