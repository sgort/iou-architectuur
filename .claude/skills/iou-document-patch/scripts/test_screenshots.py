"""Tests for screenshots.py, against a small site of our own: no test leaves this machine.

The capture tests are skipped without Playwright and its Chromium.
Run: venv/Scripts/python.exe -m unittest discover -s .claude/skills/iou-document-patch/scripts -p "test_*.py" -v
"""

import contextlib
import http.server
import importlib.util
import io
import json
import pathlib
import struct
import subprocess
import tempfile
import threading
import unittest

HERE = pathlib.Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("screenshots", HERE / "screenshots.py")
screenshots = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(screenshots)

NAME = "demo-start.png"
PNG = b"\x89PNG\r\n\x1a\n" + b"old"
PAGE = """<!doctype html><html lang="en"><body style="margin:0">
<div id="box" style="width:200px;height:100px"><h1 style="margin:0">Welcome</h1></div>
<button onclick="document.getElementById('build').hidden=false">Changelog</button>
<p id="build" hidden>build abc1234 · #7</p>
<h3 onclick="say('card')">Card</h3>
<button onclick="say('layer')">RONL Custom 2E</button>
<button onclick="send()">Send</button>
<p style="display:none">Twice</p><p>Twice</p>
<label>Name <input id="name"></label>
<label><input type="radio" id="no"> No</label>
<label>Vendor (code) <select id="vendor"><option>One</option><option>Two</option></select></label>
<button onclick="done()">Done</button>
<button onclick="list.innerHTML='<option>For a moment</option>';setTimeout(()=>{list.innerHTML='';vendor.value='Two'},300)">List</button>
<select id="list" aria-label="List"></select>
<input type="file" accept=".ttl" style="display:none"
 onchange="this.files[0].text().then(t=>say(this.files[0].name+': '+t))">
<svg width="60" height="60"><g class="djs-element" data-element-id="Task_1" onclick="say('node')">
<rect width="50" height="50"/></g></svg>
<p id="out"></p><div style="height:3000px"></div>
<script>
const name=document.getElementById('name'), no=document.getElementById('no'),
 vendor=document.getElementById('vendor'), out=document.getElementById('out');
function done(){say(name.value+' '+no.checked+' '+vendor.value)}
function say(t){out.textContent='Said '+t}
function send(){Promise.allSettled([fetch('/v1/read',{method:'POST'}),
 fetch('/v1/read/more',{method:'POST'}),fetch('/v1/write',{method:'PUT'})]).then(()=>say('sent'))}
</script></body></html>"""


def size(png: bytes) -> tuple[int, int]:
    return struct.unpack(">II", png[16:24])


class Site(unittest.TestCase):
    """A documentation repository in a temporary folder, with one picture on one page."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(tmp.cleanup)
        self.work = pathlib.Path(tmp.name)
        self.root = self.work / "docs-repo"
        self.images = self.root / "docs/assets/screenshots"
        self.images.mkdir(parents=True)
        self.site = "http://127.0.0.1:1"
        self.sha = "abc1234"
        self.page("docs/en/demo/start.md", NAME)

    def page(self, path, *names):
        path = self.root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("".join(f"![Alt](../../assets/screenshots/{n})\n" for n in names), "utf-8")

    def shot(self, steps=(("open", "/"), ("see", "Welcome")), file=NAME, **more):
        return {"file": file, "steps": [list(step) for step in steps], **more}

    def write(self, *shots, environment="acc", **more):
        entry = {"site": {"acc": self.site, "prod": "http://127.0.0.1:1"}, "allow_post": [],
                 "build_steps": [["open", "/"], ["click", "Changelog"]], "shots": list(shots), **more}
        record = {"repositories": [{"name": "Demo", "environment": environment,
                                    "build": {"sha": self.sha, "run": 7},
                                    "ci_repo": "https://github.com/example/demo-app"}]}
        (self.root / "docs/data").mkdir(exist_ok=True)
        self.list = self.root / "docs/data/screenshots.json"
        self.list.write_text(json.dumps({"Demo": entry}), "utf-8")
        (self.root / "docs/repo-versions.json").write_text(json.dumps(record), "utf-8")

    def saved(self, index=0):
        return json.loads(self.list.read_text("utf-8"))["Demo"]["shots"][index]


class ListTest(Site):
    def rejects(self, shot, message):
        self.write(shot)
        with self.assertRaisesRegex(screenshots.ScreenshotError, message):
            screenshots.load_list(self.root)

    def test_a_shot_must_end_with_see(self):
        self.rejects(self.shot([("open", "/")]), "last step must be 'see'")

    def test_an_unknown_step_is_refused(self):
        self.rejects(self.shot([("hover", "x"), ("see", "y")]), "unknown step 'hover'")

    def test_a_step_with_too_few_values_is_refused(self):
        self.rejects(self.shot([("upload", ".ttl"), ("see", "y")]), "'upload' takes 2")

    def test_a_misspelled_field_is_refused(self):
        self.rejects(self.shot(regoin="page"), "regoin")

    def test_a_file_outside_the_folder_is_refused(self):
        self.rejects(self.shot(file="../x.png"), r"\.\./x\.png")

    def test_a_manual_entry_needs_no_steps(self):
        self.write({"file": NAME, "manual": "needs a sign-in", "todo": "the new button"})
        self.assertIn("Demo", screenshots.load_list(self.root))


class CheckTest(Site):
    def check(self, shot, picture=PNG):
        if picture is not None:
            (self.images / NAME).write_bytes(picture)
        self.write(shot)
        return "\n".join(screenshots.check(self.root))

    def test_a_current_picture_gives_no_message(self):
        self.assertEqual(self.check(self.shot(build="build abc1234 · #7")), "")

    def test_an_older_build_is_reported(self):
        self.assertIn("shows build 0000000 · #6", self.check(self.shot(build="build 0000000 · #6")))

    def test_a_picture_never_taken_by_the_script_is_reported(self):
        self.assertIn("not taken by the script yet", self.check(self.shot()))

    def test_a_missing_file_is_reported(self):
        self.assertIn("no such file", self.check(self.shot(build="build abc1234 · #7"), picture=None))

    def test_a_jpeg_named_png_is_reported(self):
        self.assertIn("not a PNG", self.check(self.shot(build="build abc1234 · #7"), b"\xff\xd8\xff"))

    def test_a_picture_only_on_an_archived_page_is_reported(self):
        self.page("docs/en/demo/start.md")
        self.page("docs/en/demo/user-guide/archive/old.md", NAME)
        self.assertIn("on no live page", self.check(self.shot(build="build abc1234 · #7")))

    def test_a_manual_picture_reports_what_is_still_to_do(self):
        message = self.check({"file": NAME, "manual": "needs a sign-in", "todo": "the new button"})
        self.assertIn("by hand: the new button", message)


@unittest.skipUnless(screenshots.browser_available(), "Playwright and its Chromium are not installed")
class CaptureTest(Site):
    def setUp(self):
        super().setUp()
        self.received = received = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write(PAGE.encode())

            def do_POST(self):
                received.append(f"{self.command} {self.path}")
                self.send_response(200)
                self.end_headers()

            do_PUT = do_POST

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.site = f"http://127.0.0.1:{server.server_port}"

    def capture(self, *shots, dry_run=False, **options):
        self.write(*shots, **options)
        return screenshots.capture(self.root, "Demo", today="2026-12-19", timeout=1500, dry_run=dry_run)

    def picture(self, **more):
        result = self.capture(self.shot(**more))
        self.assertEqual(result.failed, {})
        return (self.images / NAME).read_bytes()

    def said(self, steps, expected, **options):
        shot = self.shot([("open", "/"), *steps, ("see", "Said " + expected)])
        result = self.capture(shot, **options)
        self.assertEqual(result.failed, {})
        return result

    def test_the_picture_is_the_window_at_one_and_a_half_times(self):
        self.assertEqual(size(self.picture()), (2160, 1350))

    def test_a_viewport_of_its_own(self):
        self.assertEqual(size(self.picture(viewport=[800, 600])), (1200, 900))

    def test_a_selector_as_region(self):
        self.assertEqual(size(self.picture(region="#box")), (300, 150))

    def test_numbers_as_region(self):
        self.assertEqual(size(self.picture(region=[10, 0, 100, 40])), (150, 60))

    def test_the_whole_page_as_region(self):
        self.assertGreater(size(self.picture(region="page"))[1], 4500)

    def test_the_list_records_build_and_date(self):
        self.picture()
        self.assertEqual((self.saved()["build"], self.saved()["date"]), ("build abc1234 · #7", "2026-12-19"))

    def test_the_list_keeps_each_step_on_one_line(self):
        self.picture()
        self.assertIn('["see", "Welcome"]', self.list.read_text("utf-8"))

    def test_the_environment_of_the_record_decides_the_site(self):
        with self.assertRaises(screenshots.ScreenshotError):
            self.capture(self.shot(), environment="prod")

    def test_another_build_stops_before_any_picture(self):
        (self.images / NAME).write_bytes(PNG)
        self.sha = "fffffff"
        with self.assertRaisesRegex(screenshots.ScreenshotError, "build abc1234 · #7.*build fffffff · #7"):
            self.capture(self.shot())
        self.assertEqual((self.images / NAME).read_bytes(), PNG)

    def test_one_failure_leaves_that_picture_and_takes_the_others(self):
        (self.images / NAME).write_bytes(PNG)
        result = self.capture(self.shot([("open", "/"), ("see", "Nowhere")]), self.shot(file="demo-two.png"))
        self.assertIn("['see', 'Nowhere']", result.failed[NAME])
        self.assertEqual(result.taken, ["demo-two.png"])
        self.assertEqual((self.images / NAME).read_bytes(), PNG)
        self.assertNotIn("build", self.saved(0))
        self.assertIn("build", self.saved(1))

    def test_a_manual_entry_is_left_alone(self):
        result = self.capture({"file": NAME, "manual": "needs a sign-in"})
        self.assertEqual((result.taken, result.failed), ([], {}))

    def test_a_dry_run_writes_nothing(self):
        self.write(self.shot())
        before = self.list.read_text("utf-8")
        result = self.capture(self.shot(), dry_run=True)
        self.assertEqual(result.taken, [NAME])
        self.assertFalse((self.images / NAME).exists())
        self.assertEqual(self.list.read_text("utf-8"), before)

    def test_see_ignores_hidden_text(self):
        self.picture(steps=[("open", "/"), ("see", "Twice")])

    def test_gone_waits_for_a_list_that_is_still_loading(self):
        self.said([("fill", "Name", "Bo"), ("click", "List"), ("gone", "For a moment"), ("click", "Done")],
                  "Bo false Two")

    def test_gone_fails_for_a_message_that_stays(self):
        result = self.capture(self.shot([("open", "/"), ("gone", "Welcome"), ("see", "Welcome")]))
        self.assertIn("['gone', 'Welcome']", result.failed[NAME])

    def test_click_a_card_by_its_heading(self):
        self.said([("click", "Card")], "card")

    def test_click_by_the_start_of_a_name(self):
        self.said([("click", "RONL Custom…")], "layer")

    def test_click_wants_the_whole_name_otherwise(self):
        result = self.capture(self.shot([("open", "/"), ("click", "RONL Custom"), ("see", "Welcome")]))
        self.assertIn(NAME, result.failed)

    def test_fill_choose_and_select(self):
        self.said([("fill", "Name", "Bo"), ("choose", "No"), ("select", "Vendor", "Two"), ("click", "Done")],
                  "Bo true Two")

    def test_click_an_element_on_the_canvas(self):
        self.said([("node", "Task_1")], "node")

    def test_upload_reads_the_file_at_the_recorded_commit(self):
        clone = self.work / "demo-app"
        clone.mkdir()

        def git(*args):
            return subprocess.run(["git", "-C", clone, "-c", "user.name=t", "-c", "user.email=t@example.org",
                                   *args], check=True, capture_output=True, text=True).stdout.strip()

        git("init", "-q")
        (clone / "a.ttl").write_text("recorded", "utf-8")
        git("add", ".")
        git("-c", "commit.gpgsign=false", "commit", "-q", "-m", "x")
        (clone / "a.ttl").write_text("changed later", "utf-8")
        commit = git("rev-parse", "HEAD")
        original = screenshots.read_from_component
        self.addCleanup(setattr, screenshots, "read_from_component", original)
        # The test page states a fixed build, so only the commit to read is replaced.
        screenshots.read_from_component = lambda root, entry, path: original(
            root, {**entry, "build": {"sha": commit}}, path)
        self.said([("upload", ".ttl", "a.ttl")], "a.ttl: recorded")

    def test_an_unknown_upload_fails_that_picture(self):
        result = self.capture(self.shot([("open", "/"), ("upload", ".ttl", "none.ttl"), ("see", "Welcome")]))
        self.assertIn("none.ttl", result.failed[NAME])

    def test_writes_never_reach_the_site_unless_listed(self):
        result = self.said([("click", "Send")], "sent", allow_post=["/v1/read"])
        self.assertEqual(self.received, ["POST /v1/read"])
        self.assertEqual(result.refused, {"POST /v1/read/more", "PUT /v1/write"})


class MainTest(Site):
    def run_main(self, *arguments):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = screenshots.main([*arguments, "--root", str(self.root)])
        return code, out.getvalue()

    def test_check_exits_one_with_messages(self):
        self.write(self.shot())
        code, text = self.run_main("--check")
        self.assertEqual(code, 1)
        self.assertIn(NAME, text)

    def test_an_unknown_component_is_explained(self):
        self.write(self.shot())
        code, text = self.run_main("Nope")
        self.assertEqual(code, 1)
        self.assertIn("Nope", text)


if __name__ == "__main__":
    unittest.main()
