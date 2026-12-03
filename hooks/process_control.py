"""Render the weekly process-control measure as tables.

The record is `docs/data/process-control.yml`; a page asks for a rendering by
leaving a placeholder on a line of its own:

    <!-- pc:guardrails -->     every guardrail, where it lives and its kind
    <!-- pc:counts -->         how many guardrails there are of each kind
    <!-- pc:summary -->        the headline counts, as a sentence
    <!-- pc:repositories -->   the per-repository guardrails, as a grid
    <!-- pc:series -->         both counts for every measurement

Generated for the same reason as the ICTU series (hooks/kpi_charts.py): a count
typed into the prose drifts from the table it was counted from.

A missing or malformed data file is non-fatal: the placeholder becomes an
admonition saying so, and the rest of the page still builds.
"""

import os
import re

import yaml

DATA_REL = os.path.join("data", "process-control.yml")

KINDS = {
    "gate": ("CI gate", "A machine blocks the merge"),
    "monitoring": ("Monitoring", "Detects and reports; does not block"),
    "local": ("Local, deterministic", "Runs every time, but does not encode the working rules"),
    "skippable": ("Local, skippable", "`--no-verify` passes it"),
    "instruction": ("Instruction", "Holds as long as the assistant follows it"),
    "human": ("Human judgement", "Holds as long as the person does"),
    "absent": ("**Not in place**", "—"),
}
CELLS = {"Y": "enforced", "N": "**not in place**", "-": "n/a"}


def _load(config):
    with open(os.path.join(config["docs_dir"], DATA_REL), encoding="utf-8") as handle:
        return validate(yaml.safe_load(handle))


def validate(data):
    """Refuse a record whose counts would be wrong without looking wrong."""
    ids = [g["id"] for g in data["guardrails"]]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate guardrail id")
    width = len(_per_repo(data))
    keys = {r["key"] for r in data["repositories"]}
    if not data["measurements"]:
        raise ValueError("no measurements")
    for entry in data["measurements"]:
        when = entry["date"]
        if set(entry["kinds"]) != set(ids):
            raise ValueError(f"{when}: kinds do not match the guardrails: {sorted(set(entry['kinds']) ^ set(ids))}")
        unknown = set(entry["kinds"].values()) - set(KINDS)
        if unknown:
            raise ValueError(f"{when}: unknown kind {sorted(unknown)}")
        if set(entry["repositories"]) != keys:
            raise ValueError(f"{when}: repositories do not match: {sorted(set(entry['repositories']) ^ keys)}")
        for key, cells in entry["repositories"].items():
            if len(cells) != width or set(cells) - set(CELLS):
                raise ValueError(f"{when} {key}: expected {width} of Y, N or -, got {cells!r}")
    return data


def _per_repo(data):
    return [g for g in data["guardrails"] if g.get("per_repo")]


def _headline(entry):
    """(enforced, enforced or monitored, all)"""
    kinds = list(entry["kinds"].values())
    gates = kinds.count("gate")
    return gates, gates + kinds.count("monitoring"), len(kinds)


def _repo_count(cells):
    """(enforced, applicable)"""
    return cells.count("Y"), len(cells) - cells.count("-")


def _all_repos(entry):
    pairs = [_repo_count(c) for c in entry["repositories"].values()]
    return sum(p[0] for p in pairs), sum(p[1] for p in pairs)


def _share(part, whole):
    return f"{part} of {whole} ({round(100 * part / whole)}%)"


def _guardrails(data):
    kinds = data["measurements"][-1]["kinds"]
    rows = ["| Guardrail | Where | Kind |", "|---|---|---|"]
    rows += [f"| {g['name']} | {g['where']} | {KINDS[kinds[g['id']]][0]} |" for g in data["guardrails"]]
    return "\n".join(rows)


def _counts(data):
    kinds = list(data["measurements"][-1]["kinds"].values())
    rows = ["| Kind | Count | What it means |", "|---|--:|---|"]
    rows += [f"| {label} | {kinds.count(key)} | {meaning} |" for key, (label, meaning) in KINDS.items()]
    return "\n".join(rows)


def _summary(data):
    entry = data["measurements"][-1]
    gates, seen, total = _headline(entry)
    enforced, applicable = _all_repos(entry)
    return (
        f"**{_share(gates, total)} of the guardrails are enforced by a machine that blocks the merge.** "
        f"Counting monitoring, {_share(seen, total)} are blocked or reported. "
        f"Repository by repository, {_share(enforced, applicable)} of the gates that could apply are in place."
    )


def _repositories(data):
    entry = data["measurements"][-1]
    rails = _per_repo(data)
    repos = data["repositories"]
    rows = [
        "| Guardrail | " + " | ".join(r["name"] for r in repos) + " |",
        "|---|" + ":-:|" * len(repos),
    ]
    for index, rail in enumerate(rails):
        cells = [CELLS[entry["repositories"][r["key"]][index]] for r in repos]
        rows.append(f"| {rail['per_repo']} | " + " | ".join(cells) + " |")
    totals = ["**{} of {}**".format(*_repo_count(entry["repositories"][r["key"]])) for r in repos]
    rows.append("| **Enforced** | " + " | ".join(totals) + " |")
    return "\n".join(rows)


def _series(data):
    repos = data["repositories"]
    rows = [
        "| Measured | Guardrails enforced | Per repository | " + " | ".join(r["name"] for r in repos) + " |",
        "|---|:-:|:-:|" + ":-:|" * len(repos),
    ]
    for entry in reversed(data["measurements"]):
        gates, _, total = _headline(entry)
        cells = ["{} of {}".format(*_repo_count(entry["repositories"][r["key"]])) for r in repos]
        when = entry["date"]
        rows.append(
            f"| {when.day} {when.strftime('%B %Y')} | **{_share(gates, total)}** | "
            f"{_share(*_all_repos(entry))} | " + " | ".join(cells) + " |"
        )
    return "\n".join(rows)


RENDERERS = {
    "guardrails": _guardrails,
    "counts": _counts,
    "summary": _summary,
    "repositories": _repositories,
    "series": _series,
}


def on_config(config, **kwargs):
    try:
        config["extra"]["process_control"] = _load(config)
        config["extra"].pop("process_control_error", None)
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        config["extra"]["process_control"] = None
        config["extra"]["process_control_error"] = str(error)
    return config


def on_page_markdown(markdown, page, config, files, **kwargs):
    data = config["extra"].get("process_control")
    for name, render in RENDERERS.items():
        token = f"<!-- pc:{name} -->"
        if token not in markdown:
            continue
        if data is None:
            body = (
                '!!! failure "The process-control data could not be read"\n\n'
                f"    `docs/{DATA_REL}`: {config['extra'].get('process_control_error', 'unknown error')}\n"
            )
        else:
            body = render(data)
        # Only a placeholder on a line of its own: a page that mentions one in its
        # text, as doc-architecture/overview.md does, keeps the mention.
        markdown = re.sub(
            rf"^{re.escape(token)}[ \t]*$", lambda _: body, markdown, flags=re.MULTILINE
        )
    return markdown
