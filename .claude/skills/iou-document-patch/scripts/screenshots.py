"""Take the screenshots in docs/data/screenshots.json from a component's own site.

Usage, from the repository root:
  venv/Scripts/python.exe .claude/skills/iou-document-patch/scripts/screenshots.py "CPSV Editor" [--dry-run]
  venv/Scripts/python.exe .claude/skills/iou-document-patch/scripts/screenshots.py --check

Run it only as part of /iou-document-patch, after docs/repo-versions.json is updated. It needs
requirements-dev.txt and Chromium: python -m playwright install chromium.

The site is the one of the environment that repo-versions.json records (acc or prod), signed
out. Nothing is taken when that site runs another build than the record says. Requests that
could write are refused, except to the paths in allow_post.

--check needs no browser: it reports pictures that are missing, unused, not a PNG, taken from
an older build, or still to be made by hand.
"""

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[4]
LIST = Path("docs/data/screenshots.json")
VERSIONS = Path("docs/repo-versions.json")
IMAGES = Path("docs/assets/screenshots")

VIEWPORT = [1440, 900]
SCALE = 1.5
TIMEOUT_MS = 20_000
READS = {"GET", "HEAD", "OPTIONS"}
PNG = b"\x89PNG\r\n\x1a\n"

# Each step, with the number of values it takes.
STEPS = {"open": 1, "click": 1, "fill": 2, "choose": 1, "select": 2, "upload": 2, "node": 1, "gone": 1, "see": 1}
APP_FIELDS = {"site", "allow_post", "build_steps", "shots"}
SHOT_FIELDS = {"file", "steps", "region", "viewport", "build", "date"}
MANUAL_FIELDS = {"file", "manual", "todo"}


class ScreenshotError(Exception):
    """The list is wrong, or a picture cannot be taken as it says."""


@dataclass
class Result:
    taken: list[str] = field(default_factory=list)
    failed: dict[str, str] = field(default_factory=dict)
    refused: set[str] = field(default_factory=set)


def browser_available() -> bool:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return False
    with sync_playwright() as playwright:
        return Path(playwright.chromium.executable_path).exists()


# --- The list -----------------------------------------------------------------------------


def _check_steps(name: str, steps: list) -> None:
    for verb, *values in steps:
        if verb not in STEPS:
            raise ScreenshotError(f"{name}: unknown step '{verb}'")
        if len(values) != STEPS[verb]:
            raise ScreenshotError(f"{name}: '{verb}' takes {STEPS[verb]}")


def _check_shot(shot: dict) -> None:
    name = shot.get("file", "")
    if not re.fullmatch(r"[a-z0-9-]+\.png", name):
        raise ScreenshotError(f"{name!r}: must be the name of a .png, without a folder")
    unknown = set(shot) - (MANUAL_FIELDS if "manual" in shot else SHOT_FIELDS)
    if unknown:
        raise ScreenshotError(f"{name}: unknown field {', '.join(sorted(unknown))}")
    if "manual" in shot:
        return
    steps = shot.get("steps", [])
    _check_steps(name, steps)
    # Otherwise the picture may show a page that is still loading.
    if not steps or steps[-1][0] != "see":
        raise ScreenshotError(f"{name}: the last step must be 'see'")


def _read(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise ScreenshotError(f"{path.name} cannot be read: {error}") from error


def load_list(root: Path) -> dict:
    """The pictures, per component name as in repo-versions.json."""
    record = _read(root / LIST)
    seen = set()
    for app, entry in record.items():
        if set(entry) != APP_FIELDS:
            raise ScreenshotError(f"{app}: needs exactly {', '.join(sorted(APP_FIELDS))}")
        _check_steps(app, entry["build_steps"])
        for shot in entry["shots"]:
            _check_shot(shot)
            if shot["file"] in seen:
                raise ScreenshotError(f"{shot['file']}: is in the list more than once")
            seen.add(shot["file"])
    return record


def _component(root: Path, app: str) -> dict:
    for entry in _read(root / VERSIONS)["repositories"]:
        if entry["name"] == app and "build" in entry:
            return entry
    raise ScreenshotError(f"{app}: has no build in {VERSIONS.as_posix()}")


def _build_line(component: dict) -> str:
    """The build as the application itself prints it on its Changelog screen."""
    return f"build {component['build']['sha'][:7]} · #{component['build']['run']}"


def _as_text(record: dict) -> str:
    """The list as JSON, with each step on a line of its own."""
    text = json.dumps(record, ensure_ascii=False, indent=2)
    return re.sub(r"\[\n\s+([^\[\]{}]*?)\n\s+\]",
                  lambda match: "[" + re.sub(r",\n\s+", ", ", match[1]) + "]", text) + "\n"


# --- The check, without a browser ------------------------------------------------------------


def check(root: Path) -> list[str]:
    live = "\n".join(
        page.read_text(encoding="utf-8")
        for language in ("en", "nl")
        for page in (root / "docs" / language).rglob("*.md")
        if "archive" not in page.parts
    )
    messages = []
    for app, entry in load_list(root).items():
        expected = _build_line(_component(root, app))
        for shot in entry["shots"]:
            name, picture = shot["file"], root / IMAGES / shot["file"]
            if not picture.exists():
                messages.append(f"{name}: there is no such file")
            elif not picture.read_bytes().startswith(PNG):
                messages.append(f"{name}: is not a PNG")
            if f"assets/screenshots/{name}" not in live:
                messages.append(f"{name}: is on no live page")
            if "manual" in shot:
                if "todo" in shot:
                    messages.append(f"{name}: by hand: {shot['todo']} ({shot['manual']})")
            elif "build" not in shot:
                messages.append(f"{name}: not taken by the script yet")
            elif shot["build"] != expected:
                messages.append(f"{name}: shows {shot['build']}, the record says {expected}")
    return messages


# --- The capture ------------------------------------------------------------------------------


def read_from_component(root: Path, component: dict, path: str) -> bytes:
    """A file from the component's clone beside this repository, at the recorded commit."""
    clone = root.parent / component["ci_repo"].rstrip("/").rsplit("/", 1)[-1]
    done = subprocess.run(["git", "-C", str(clone), "show", f"{component['build']['sha']}:{path}"],
                          capture_output=True)
    if done.returncode:
        reason = done.stderr.decode("utf-8", "replace").strip()
        raise ScreenshotError(f"cannot read {path} from {clone.name}: {reason}")
    return done.stdout


def _click(page, name: str) -> None:
    """By the exact name, or by the start of it: 'RONL Custom…'."""
    if name.endswith("…"):
        options = {"name": re.compile("^" + re.escape(name[:-1]))}
    else:
        options = {"name": name, "exact": True}
    target = page.get_by_role("button", **options)
    for role in ("link", "menuitem", "tab", "heading"):
        target = target.or_(page.get_by_role(role, **options))
    target.click()


def _step(page, site: str, step: list, upload) -> None:
    verb, *values = step
    if verb == "open":
        page.goto(site + values[0])
    elif verb == "click":
        _click(page, values[0])
    elif verb == "fill":
        page.get_by_label(values[0], exact=True).fill(values[1])
    elif verb == "choose":
        page.get_by_role("radio", name=values[0], exact=True).check()
    elif verb == "select":
        page.get_by_label(values[0]).and_(page.locator("select")).select_option(label=values[1])
    elif verb == "upload":
        accept, path = values
        page.locator(f'input[type="file"][accept="{accept}"]').set_input_files({
            "name": path.rsplit("/", 1)[-1],
            "mimeType": "application/octet-stream",
            "buffer": upload(path),
        })
    elif verb == "node":
        page.locator(f'.djs-element[data-element-id="{values[0]}"]').click()
    elif verb == "gone":
        page.get_by_text(values[0]).first.wait_for(state="detached")
    elif verb == "see":
        page.get_by_text(values[0]).filter(visible=True).first.wait_for()


def _photograph(page, region) -> bytes:
    if region is None or region == "page":
        return page.screenshot(full_page=region == "page", animations="disabled")
    if isinstance(region, str):
        return page.locator(region).screenshot(animations="disabled")
    clip = dict(zip(("x", "y", "width", "height"), region, strict=True))
    return page.screenshot(clip=clip, animations="disabled")


def capture(root: Path, app: str, today: str, timeout: int = TIMEOUT_MS, dry_run: bool = False) -> Result:
    """Take the pictures of a component. A failure leaves that picture as it was."""
    from playwright.sync_api import Error, sync_playwright

    record = load_list(root)
    if app not in record:
        raise ScreenshotError(f"{app}: is not in {LIST.as_posix()}")
    entry, component = record[app], _component(root, app)
    site = entry["site"].get(component["environment"])
    if not site:
        raise ScreenshotError(f"{app}: has no site for {component['environment']}")
    expected, allowed, result, pictures = _build_line(component), set(entry["allow_post"]), Result(), {}

    def guard(route):
        request, path = route.request, urlsplit(route.request.url).path
        if request.method in READS or (request.method == "POST" and path in allowed):
            route.continue_()
        else:
            result.refused.add(f"{request.method} {path}")
            route.abort()

    def visit(browser, steps, viewport, finish):
        """Do the steps as a new, signed-out visitor, and return what finish makes of the page."""
        context = browser.new_context(
            viewport={"width": viewport[0], "height": viewport[1]}, device_scale_factor=SCALE,
            locale="en-GB", timezone_id="Europe/Amsterdam", reduced_motion="reduce",
            service_workers="block",
        )
        try:
            context.set_default_timeout(timeout)
            context.route("**/*", guard)
            page = context.new_page()
            for step in steps:
                try:
                    _step(page, site, step, lambda path: read_from_component(root, component, path))
                except Error as error:
                    raise ScreenshotError(f"{step} did not work: {str(error).splitlines()[0]}") from error
            return finish(page)
        except Error as error:
            raise ScreenshotError(str(error).splitlines()[0]) from error
        finally:
            context.close()

    def build_line(page):
        line = page.get_by_text(re.compile(r"^\s*(build [0-9a-f]{7}|local build)")).filter(visible=True).first
        return " ".join(line.inner_text().split())

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        try:
            running = visit(browser, entry["build_steps"], VIEWPORT, build_line)
            if running != expected:
                raise ScreenshotError(f"{site} runs {running}, but the record says {expected}")
            for shot in entry["shots"]:
                if "manual" in shot:
                    continue

                def finish(page, shot=shot):
                    page.evaluate("document.fonts.ready.then(() => true)")
                    return _photograph(page, shot.get("region"))

                try:
                    pictures[shot["file"]] = visit(
                        browser, shot["steps"], shot.get("viewport", VIEWPORT), finish)
                except ScreenshotError as error:
                    result.failed[shot["file"]] = str(error)
        finally:
            browser.close()

    result.taken = list(pictures)
    if dry_run or not pictures:
        return result
    for shot in entry["shots"]:
        if shot["file"] in pictures:
            (root / IMAGES / shot["file"]).write_bytes(pictures[shot["file"]])
            shot.update(build=expected, date=today)
    (root / LIST).write_text(_as_text(record), encoding="utf-8", newline="\n")
    return result


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Take or check the screenshots of a component.")
    parser.add_argument("component", nargs="?", help="the name in repo-versions.json")
    parser.add_argument("--dry-run", action="store_true", help="do every step, write nothing")
    parser.add_argument("--check", action="store_true", help="check the list and the files, no browser")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    options = parser.parse_args(arguments)
    if options.check == bool(options.component):
        parser.error("give a component, or --check")
    try:
        if options.check:
            messages = check(options.root)
            print("\n".join(messages) or "Every picture in the list is current.")
            return 1 if messages else 0
        if options.component not in load_list(options.root):
            raise ScreenshotError(f"{options.component}: is not in {LIST.as_posix()}")
        if not browser_available():
            raise ScreenshotError("Playwright or its Chromium is missing, see the top of this script")
        result = capture(options.root, options.component, date.today().isoformat(), dry_run=options.dry_run)
    except ScreenshotError as error:
        print(f"No picture was taken. {error}")
        return 1
    print("\n".join(f"{'worked' if options.dry_run else 'taken'}: {name}" for name in result.taken))
    for name, reason in result.failed.items():
        print(f"FAILED, left as it was: {name}: {reason}")
    for request in sorted(result.refused):
        print(f"refused, could write: {request}")
    return 1 if result.failed else 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
