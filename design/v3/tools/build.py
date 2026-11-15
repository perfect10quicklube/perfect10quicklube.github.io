"""One command for the whole build, in the right order, checked at the end.

    python design/v3/tools/build.py staging        the review copy (pages.dev)
    python design/v3/tools/build.py launch         the copy for perfect10quicklube.com
    python design/v3/tools/build.py mark-launched  once the real domain is live

The steps used to be typed out by hand, with the review flag on two of them.
Forgetting it in one place and not the other is exactly the mistake the last
step exists to catch, so the mode is said once, here, and passed along.

Once the site is marked as launched, a review copy can no longer be built on
main. Pushing one there would take the live site out of search without a
single visible change. Review copies belong on a branch after that: Cloudflare
gives every branch its own preview address.
"""
import datetime, pathlib, shutil, subprocess, sys

if len(sys.argv) != 2 or sys.argv[1] not in ("staging", "launch", "mark-launched"):
    sys.exit(__doc__)
MODE = sys.argv[1]
ROOT = pathlib.Path(__file__).resolve().parents[3]
TOOLS = ROOT / "design" / "v3" / "tools"
SRC = ROOT / "design" / "v3" / "concept-c.html"
TYPE = ROOT / "design" / "v3" / "concept-c-type-a.html"
SITE = ROOT / "site"
MARK = ROOT / "design" / "v3" / ".launched"


def run(tool, *rest):
    print(f"\n--- {tool} ---", flush=True)
    done = subprocess.run([sys.executable, str(TOOLS / tool), *map(str, rest)], cwd=ROOT)
    if done.returncode:
        sys.exit(f"\n{tool} stopped the build.")


if MODE == "mark-launched":
    # Only a launch copy can be marked: the check runs first and stops this if not.
    run("launch-check.py", SITE, "--expect", "launch")
    MARK.write_text(f"Launched {datetime.date.today().isoformat()}. "
                    "While this file exists, build.py will not make a review copy on main.\n", encoding="utf-8")
    print(f"\nMarked as launched: {MARK.relative_to(ROOT)}\nCommit and push it.")
    sys.exit(0)

if MODE == "staging" and MARK.exists():
    branch = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--abbrev-ref", "HEAD"],
                            capture_output=True, text=True).stdout.strip()
    if branch in ("main", "master", ""):
        sys.exit("\nThis site is launched, and this is main.\n"
                 "A review copy pushed from here would hide the live site from search.\n"
                 "Make the change on a branch, or build with: build.py launch")

flag = ["--staging"] if MODE == "staging" else []
run("seo.py", SRC, *flag)
run("make-type-a.py", SRC, TYPE)
run("svg-type.py", TYPE)
shutil.copyfile(TYPE, SITE / "index.html")
run("build-pages.py", SITE, *flag)
run("strip-comments.py", SITE)          # before the hashes: they are taken from what is served
run("harden-csp.py", SITE)
run("launch-check.py", SITE, "--expect", MODE)
