"""Render the weekly ICTU assessment series as tables and inline SVG charts.

The scores live in one place — `docs/data/ictu-assessments.yml` — and every
rendering of them is generated from it at build time. A page asks for one by
leaving a placeholder on a line of its own:

    <!-- ictu:scores -->      the current assessment's score table
    <!-- ictu:totals -->      totals per component over time, as a line chart
    <!-- ictu:heatmap -->     the current per-recommendation scores, as a grid
    <!-- ictu:movement -->    what each week added, per component
    <!-- ictu:changes -->     the reasons for the last three passes, as a table

The two charts over time (`totals` and `movement`) show a window of the last
WINDOW_WEEKS weeks, counted back from the latest assessment, so the axis stays
readable as the series grows; the data file keeps every week.

A component can join the series later than the others (CPRMV was first scored
on 6 December 2026, the Norm Editor on 27 December 2026). An assessment simply
has no scores for it before then, and every renderer draws or compares a
component only where it has a value. A component that is listed under
`components` but has no score in any assessment yet is left out of every
table, chart and legend, so preparing it never publishes an empty column; its
colour is fixed by its place in the list, so it keeps that colour once scored.

Why generate rather than write the tables by hand: the series is re-scored
every week, and a hand-maintained table and chart drift apart the first time
someone edits one of them. The data file is the single record; if a score is
wrong it is wrong in exactly one place.

The charts are inline SVG, not a JavaScript library. Three reasons: the site's
Content-Security-Policy work (#98) is about removing third-party script
origins rather than adding one; an inline `<svg>` inherits Material's own CSS
variables, so it follows the palette into dark mode without a second theme
definition; and it renders with no network request and no layout shift.

Colours come from `var(--md-*)` and from the five `--ictu-s*` variables defined
in `docs/stylesheets/extra.css`, so nothing here hard-codes a hex value that
would survive a palette change.

A missing or malformed data file is deliberately non-fatal: the placeholder is
replaced with an admonition saying so, and the rest of the page still builds.
"""

import os
import re
from datetime import date, timedelta

import yaml

DATA_REL = os.path.join("data", "ictu-assessments.yml")

# Chart geometry. The viewBox is fixed and the SVG scales to its container;
# `preserveAspectRatio` keeps the aspect on narrow screens.
W, H = 720, 300
PAD_L, PAD_R, PAD_T, PAD_B = 46, 118, 18, 34

# The charts over time show exactly this many weeks, ending at the latest
# assessment: an assessment older than WINDOW_WEEKS weeks before it drops off.
# Counted by date, not by entry, so a missed Sunday narrows the window rather
# than stretching it back in time.
WINDOW_WEEKS = 16

# The minimum vertical distance between two line-end labels, in viewBox units.
LABEL_GAP = 14


def _esc(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _fmt_date(value):
    """'2026-09-20' or a date -> '20 Sep'."""
    if isinstance(value, str):
        value = date.fromisoformat(value)
    return f"{value.day} {value.strftime('%b')}"


def _load(config):
    path = os.path.join(config["docs_dir"], DATA_REL)
    with open(path, encoding="utf-8") as handle:
        data = yaml.safe_load(handle)

    order = [key for key, _ in _recommendations(data)]
    for entry in data["assessments"]:
        for comp, scores in entry["scores"].items():
            if len(scores) != len(order):
                raise ValueError(
                    f"{entry['date']} {comp}: {len(scores)} scores, "
                    f"expected {len(order)}"
                )
    return data


def _recommendations(data):
    return [(item["id"], item) for item in data["recommendations"]]


def _components(data):
    return data["components"]


def _total(entry, comp_key):
    return sum(entry["scores"][comp_key])


def _has(entry, comp_key):
    """Whether this assessment scored the component at all."""
    return comp_key in entry.get("scores", {})


def _scored(data):
    """(n, component) for each component scored in at least one assessment.

    n is the component's place in `components`, counted from 1, which fixes its
    series colour (`ictu-s<n>`) whether or not the components before it are
    drawn. A component listed before its first score is left out.
    """
    return [
        (n, comp)
        for n, comp in enumerate(_components(data), start=1)
        if any(_has(entry, comp["key"]) for entry in data["assessments"])
    ]


def _tested(data):
    """(n, component) for each component with at least one row under `tests`."""
    series = data.get("tests") or []
    return [
        (n, comp)
        for n, comp in enumerate(_components(data), start=1)
        if any(comp["key"] in entry for entry in series)
    ]


def _as_date(value):
    return date.fromisoformat(value) if isinstance(value, str) else value


def _window(entries):
    """The assessments of the last WINDOW_WEEKS weeks, ending at the latest."""
    if not entries:
        return entries
    start = _as_date(entries[-1]["date"]) - timedelta(weeks=WINDOW_WEEKS)
    return [e for e in entries if _as_date(e["date"]) > start]


def _spread_labels(labels):
    """Move line-end labels apart vertically so equal totals stay legible.

    `labels` is a list of [y, ...] lists; the y values are adjusted in place,
    keeping their order and at least LABEL_GAP apart.
    """
    ordered = sorted(labels, key=lambda item: item[0])
    for prev, cur in zip(ordered, ordered[1:]):
        if cur[0] - prev[0] < LABEL_GAP:
            cur[0] = prev[0] + LABEL_GAP
    return labels


def _measured(entry):
    return entry.get("kind", "measured") == "measured"


# --------------------------------------------------------------------------
# tables


def _scores_table(data):
    """The current assessment, one column per component, with the change."""
    latest = data["assessments"][-1]
    previous = data["assessments"][-2] if len(data["assessments"]) > 1 else None
    comps = [comp for _, comp in _scored(data)]

    head = "| | Recommendation | " + " | ".join(c["name"] for c in comps) + " |"
    rule = "|---|---|" + ":-:|" * len(comps)
    rows = [head, rule]

    group = None
    for rid, rec in _recommendations(data):
        if rec.get("group") and rec["group"] != group:
            group = rec["group"]
            rows.append(f"| | **{group}** |" + " |" * len(comps))
        cells = []
        for comp in comps:
            index = [r for r, _ in _recommendations(data)].index(rid)
            if not _has(latest, comp["key"]):
                cells.append("—")
                continue
            score = latest["scores"][comp["key"]][index]
            if previous and _has(previous, comp["key"]):
                delta = score - previous["scores"][comp["key"]][index]
                cells.append(f"{score} {_delta_badge(delta)}" if delta else str(score))
            else:
                cells.append(str(score))
        rows.append(f"| {rid} | {rec['short']} | " + " | ".join(cells) + " |")

    totals = [f"**{_total(latest, c['key'])}**" if _has(latest, c["key"]) else "—" for c in comps]
    rows.append("| | **Total, of 55** | " + " | ".join(totals) + " |")
    return "\n".join(rows)


def _delta_badge(delta):
    return f"<span class=\"ictu-up\">+{delta}</span>" if delta > 0 else f"<span class=\"ictu-down\">{delta}</span>"


# How many passes the reasons table shows. Only measured entries count: a week
# reconstructed afterwards had no pass, and the full record stays in the data file.
CHANGES_PASSES = 3


def _changes_table(data):
    """Every cell that moved in the last few passes, with the reason."""
    comps = {c["key"]: c["name"] for c in _components(data)}
    rows = ["| Week | Component | | Change | Why |", "|---|---|---|---|---|"]
    passes = [e for e in data["assessments"] if _measured(e)][-CHANGES_PASSES:]
    for entry in reversed(passes):
        for change in entry.get("changes", []):
            rows.append(
                "| {date} | {comp} | {rid} | {frm} → {to} | {why} |".format(
                    date=_fmt_date(entry["date"]),
                    comp=comps.get(change["component"], change["component"]),
                    rid=change["recommendation"],
                    frm=change["from"],
                    to=change["to"],
                    why=change["why"],
                )
            )
    if len(rows) == 2:
        return "*No scored change recorded yet.*"
    return "\n".join(rows)


# --------------------------------------------------------------------------
# charts


def _svg_open(title, desc, width=W, height=H):
    return (
        f'<svg class="ictu-chart" viewBox="0 0 {width} {height}" role="img" '
        f'preserveAspectRatio="xMidYMid meet" '
        f'aria-label="{_esc(title)}">'
        f"<title>{_esc(title)}</title><desc>{_esc(desc)}</desc>"
    )


def _totals_chart(data):
    entries = _window(data["assessments"])
    comps = _scored(data)
    xs =[PAD_L + i * (W - PAD_L - PAD_R) / max(len(entries) - 1, 1) for i in range(len(entries))]

    values = [_total(e, c["key"]) for e in entries for _, c in comps if _has(e, c["key"])]
    top = max(values) + 4
    bottom = max(min(values) - 4, 0)

    def y(value):
        return PAD_T + (top - value) * (H - PAD_T - PAD_B) / (top - bottom)

    out = [
        _svg_open(
            "ICTU guideline score per component, per week",
            f"Total score out of 55 for each component at each weekly assessment "
            f"of the last {WINDOW_WEEKS} weeks.",
        ),
        "<g class='ictu-grid'>",
    ]
    step = 5
    tick = bottom + (step - bottom % step) % step
    while tick <= top:
        out.append(
            f"<line x1='{PAD_L}' x2='{W - PAD_R + 8}' y1='{y(tick):.1f}' y2='{y(tick):.1f}'/>"
            f"<text class='ictu-axis' x='{PAD_L - 8}' y='{y(tick) + 4:.1f}' text-anchor='end'>{tick}</text>"
        )
        tick += step
    out.append("</g><g class='ictu-axis'>")
    for i, entry in enumerate(entries):
        out.append(
            f"<text x='{xs[i]:.1f}' y='{H - PAD_B + 18}' text-anchor='middle'>{_fmt_date(entry['date'])}</text>"
        )
    out.append("</g>")

    labels = []
    for n, comp in comps:
        present =[i for i, e in enumerate(entries) if _has(e, comp["key"])]
        if not present:
            continue
        points = [(xs[i], y(_total(entries[i], comp["key"]))) for i in present]
        path = " ".join(
            ("M" if j == 0 else "L") + f"{px:.1f},{py:.1f}" for j, (px, py) in enumerate(points)
        )
        out.append(f"<path class='ictu-line ictu-s{n}' d='{path}'/>")
        for i, (px, py) in zip(present, points):
            hollow = "" if _measured(entries[i]) else " ictu-hollow"
            out.append(f"<circle class='ictu-dot ictu-s{n}{hollow}' cx='{px:.1f}' cy='{py:.1f}' r='4'/>")
        last_x, last_y = points[-1]
        labels.append([last_y, last_x, n, f"{_esc(comp['name'])} {_total(entries[present[-1]], comp['key'])}"])
    for label_y, label_x, n, text in _spread_labels(labels):
        out.append(
            f"<text class='ictu-label ictu-s{n}' x='{label_x + 10:.1f}' y='{label_y + 4:.1f}'>{text}</text>"
        )
    out.append("</svg>")
    return "".join(out)


def _movement_chart(data):
    """What each week added, per component: grouped bars of the weekly delta."""
    entries = _window(data["assessments"])
    comps = _scored(data)
    weeks = list(zip(entries, entries[1:]))
    if not weeks:
        return ""

    height = 260
    pad_b = 46
    # A component's first week has no previous total to compare with: no bar.
    deltas = [
        [
            _total(to, c["key"]) - _total(frm, c["key"])
            if _has(frm, c["key"]) and _has(to, c["key"])
            else 0
            for _, c in comps
        ]
        for frm, to in weeks
    ]
    top = max(max(row) for row in deltas) or 1
    slot = (W - PAD_L - 16) / len(weeks)
    bar = min(slot / (len(comps) + 1.4), 26)

    def y(value):
        return PAD_T + (top - value) * (height - PAD_T - pad_b) / top

    out = [
        _svg_open(
            "Points added per week, per component",
            f"The change in each component's total from one weekly assessment to the next, "
            f"over the last {WINDOW_WEEKS} weeks.",
            height=height,
        ),
        f"<line class='ictu-base' x1='{PAD_L}' x2='{W - 16}' y1='{y(0):.1f}' y2='{y(0):.1f}'/>",
    ]
    for w, (frm, to) in enumerate(weeks):
        centre = PAD_L + slot * (w + 0.5)
        for slot_n, (n, _comp) in enumerate(comps, start=1):
            delta = deltas[w][slot_n - 1]
            x = centre + (slot_n - (len(comps) + 1) / 2) * bar
            if delta:
                out.append(
                    f"<rect class='ictu-bar ictu-s{n}' x='{x - bar / 2:.1f}' y='{y(delta):.1f}' "
                    f"width='{bar:.1f}' height='{y(0) - y(delta):.1f}' rx='2'/>"
                    f"<text class='ictu-barlabel' x='{x:.1f}' y='{y(delta) - 5:.1f}' text-anchor='middle'>+{delta}</text>"
                )
        out.append(
            f"<text class='ictu-axis' x='{centre:.1f}' y='{y(0) + 18:.1f}' text-anchor='middle'>"
            f"{_fmt_date(frm['date'])}&#8202;→&#8202;{_fmt_date(to['date'])}</text>"
        )
    out.append(_legend(comps, height))
    out.append("</svg>")
    return "".join(out)


def _legend(comps, height):
    """A swatch per drawn component; `comps` holds (n, component) pairs."""
    parts = ["<g class='ictu-legend'>"]
    x = PAD_L
    for n, comp in comps:
        parts.append(
            f"<rect class='ictu-bar ictu-s{n}' x='{x}' y='{height - 20}' width='10' height='10' rx='2'/>"
            f"<text class='ictu-axis' x='{x + 15}' y='{height - 11}'>{_esc(comp['name'])}</text>"
        )
        x += 24 + 7.0 * len(comp["name"])
    parts.append("</g>")
    return "".join(parts)


def _heatmap(data):
    """Current score per recommendation, per component, as a 0–5 grid."""
    latest = data["assessments"][-1]
    comps = [comp for _, comp in _scored(data)]
    recs = _recommendations(data)

    cell, gap = 34, 4
    left, top_pad = 40, 58
    width = left + len(recs) * (cell + gap) + 130
    height = top_pad + len(comps) * (cell + gap) + 26

    out = [
        _svg_open(
            "Score per recommendation, per component",
            "Each recommendation scored 0 to 5 for each component at the latest assessment.",
            width=width,
            height=height,
        )
    ]
    for i, (rid, _rec) in enumerate(recs):
        x = left + i * (cell + gap) + cell / 2
        out.append(f"<text class='ictu-axis' x='{x:.1f}' y='{top_pad - 10}' text-anchor='middle'>{rid}</text>")
    for r, comp in enumerate(comps):
        y = top_pad + r * (cell + gap)
        out.append(
            f"<text class='ictu-axis' x='{left + len(recs) * (cell + gap) + 8}' y='{y + cell / 2 + 4:.1f}'>"
            f"{_esc(comp['name'])} {_total(latest, comp['key']) if _has(latest, comp['key']) else '—'}</text>"
        )
        if not _has(latest, comp["key"]):
            continue
        for i, _ in enumerate(recs):
            score = latest["scores"][comp["key"]][i]
            x = left + i * (cell + gap)
            out.append(
                f"<rect class='ictu-cell ictu-v{score}' x='{x}' y='{y}' width='{cell}' height='{cell}' rx='4'/>"
                f"<text class='ictu-cellv ictu-t{score}' x='{x + cell / 2}' y='{y + cell / 2 + 5:.1f}' "
                f"text-anchor='middle'>{score}</text>"
            )
    out.append("</svg>")
    return "".join(out)


# --------------------------------------------------------------------------
# the test work of the same weeks


def _tests_chart(data):
    """Test files added since the first week, per component.

    Absolute counts would be unreadable together — one application starts at
    15 files and another at 235 — and indexing them as percentages would flatter
    whichever started smallest. Growth from a common zero compares the work
    itself, and the table beneath carries the absolute numbers.
    """
    series = data.get("tests") or []
    if len(series) < 2:
        return ""

    xs = [PAD_L + i * (W - PAD_L - PAD_R) / (len(series) - 1) for i in range(len(series))]
    # Growth is measured from each component's own first week, so a component
    # that joins later starts at +0: its first week is a single point.
    drawn = _tested(data)
    base = {c["key"]: next(e[c["key"]]["files"] for e in series if c["key"] in e) for _, c in drawn}
    top = max(
        entry[c["key"]]["files"] - base[c["key"]] for entry in series for _, c in drawn if c["key"] in entry
    )
    top = max(top + 6, 10)

    def y(value):
        return PAD_T + (top - value) * (H - PAD_T - PAD_B) / top

    out = [
        _svg_open(
            "Test files added per component, per week",
            "Growth in the number of test files in each component since its first week: "
            "16 August 2026 for the three applications, 6 December 2026 for CPRMV, "
            "27 December 2026 for the Norm Editor.",
        ),
        "<g class='ictu-grid'>",
    ]
    tick = 0
    while tick <= top:
        out.append(
            f"<line x1='{PAD_L}' x2='{W - PAD_R + 8}' y1='{y(tick):.1f}' y2='{y(tick):.1f}'/>"
            f"<text class='ictu-axis' x='{PAD_L - 8}' y='{y(tick) + 4:.1f}' text-anchor='end'>+{tick}</text>"
        )
        tick += 20
    out.append("</g><g class='ictu-axis'>")
    for i, entry in enumerate(series):
        out.append(
            f"<text x='{xs[i]:.1f}' y='{H - PAD_B + 18}' text-anchor='middle'>{_fmt_date(entry['date'])}</text>"
        )
    out.append("</g>")

    labels = []
    for n, comp in drawn:
        key = comp["key"]
        points = [(xs[i], y(e[key]["files"] - base[key])) for i, e in enumerate(series) if key in e]
        if len(points) > 1:
            path = " ".join(
                ("M" if i == 0 else "L") + f"{px:.1f},{py:.1f}" for i, (px, py) in enumerate(points)
            )
            out.append(f"<path class='ictu-line ictu-s{n}' d='{path}'/>")
        for px, py in points:
            out.append(f"<circle class='ictu-dot ictu-s{n}' cx='{px:.1f}' cy='{py:.1f}' r='4'/>")
        last_x, last_y = points[-1]
        added = series[-1][key]["files"] - base[key]
        labels.append([last_y, last_x, n, f"{_esc(comp['name'])} +{added}"])
    for label_y, label_x, n, text in _spread_labels(labels):
        out.append(
            f"<text class='ictu-label ictu-s{n}' x='{label_x + 10:.1f}' y='{label_y + 4:.1f}'>{text}</text>"
        )
    out.append("</svg>")
    return "".join(out)


def _tests_table(data):
    """Test files, end-to-end specs and the gates around them, week by week."""
    series = data.get("tests") or []
    comps = [comp for _, comp in _tested(data)]
    if not series:
        return "*No test measurements recorded.*"

    head = "| Week | " + " | ".join(
        f"{c['name']}<br>files · e2e · CI · floor" for c in comps
    ) + " |"
    rows = [head, "|---|" + ":-:|" * len(comps)]
    for entry in series:
        cells = []
        for comp in comps:
            if comp["key"] not in entry:
                cells.append("—")
                continue
            item = entry[comp["key"]]
            floor = "✅" if item["floor"] else "—"
            cells.append(
                f"{item['files']} · {item['e2e'] or '—'} · {item['ci']}/{item['workflows']} · {floor}"
            )
        rows.append(f"| {_fmt_date(entry['date'])} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


# --------------------------------------------------------------------------
# MkDocs hooks

RENDERERS = {
    "scores": _scores_table,
    "totals": _totals_chart,
    "movement": _movement_chart,
    "heatmap": _heatmap,
    "changes": _changes_table,
    "tests": _tests_chart,
    "testgates": _tests_table,
}


def on_config(config, **kwargs):
    try:
        config["extra"]["ictu"] = _load(config)
    except (OSError, ValueError, KeyError) as error:
        config["extra"]["ictu"] = None
        config["extra"]["ictu_error"] = str(error)
    return config


def on_page_markdown(markdown, page, config, **kwargs):
    if "<!-- ictu:" not in markdown:
        return markdown

    data = config["extra"].get("ictu")
    for name, render in RENDERERS.items():
        token = f"<!-- ictu:{name} -->"
        if token not in markdown:
            continue
        if data is None:
            body = (
                '!!! failure "The assessment data could not be read"\n\n'
                f"    `docs/{DATA_REL}`: {config['extra'].get('ictu_error', 'unknown error')}\n"
            )
        else:
            body = render(data)
        # Only a placeholder on a line of its own: a page that mentions one in its
        # text, as doc-architecture/overview.md does, keeps the mention.
        markdown = re.sub(
            rf"^{re.escape(token)}[ \t]*$", lambda _: body, markdown, flags=re.MULTILINE
        )
    return markdown
