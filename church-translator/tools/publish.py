#!/usr/bin/env python3
"""Publish an update of the Church Translator and record it in the app's "What's new" list.

  python3 church-translator/tools/publish.py "commit message" --ko "새 기능 한 문장" --en "The same in English"

--ko and --en can be repeated, one pair for each new feature. The text is filed under today's date in Cleveland.
For small corrections that users do not need to read about, use --quiet instead.
Only the church-translator folder is committed.
"""
import argparse, datetime, json, pathlib, re, subprocess, sys, zoneinfo

APP = pathlib.Path(__file__).resolve().parent.parent
REPO = APP.parent


def add_news(news, day, ko, en):
    """Put the new lines on top of today's entry, or start today's entry."""
    if not news or news[0]["date"] != day:
        news.insert(0, {"date": day, "ko": [], "en": []})
    news[0]["ko"] = ko + news[0]["ko"]
    news[0]["en"] = en + news[0]["en"]
    return news


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, text=True, capture_output=True).stdout.strip()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("message")
    p.add_argument("--ko", action="append", default=[])
    p.add_argument("--en", action="append", default=[])
    p.add_argument("--quiet", action="store_true", help="publish without a line in the news")
    p.add_argument("--dry-run", action="store_true", help="show what would be written, change nothing")
    a = p.parse_args()
    if len(a.ko) != len(a.en) or (not a.ko and not a.quiet):
        sys.exit("Say what is new, once in Korean (--ko) and once in English (--en), or use --quiet.")

    for f in APP.rglob("*"):
        if f.suffix in {".html", ".json", ".py", ".md", ".webmanifest"} and re.search(r"AIza[0-9A-Za-z_-]{30}", f.read_text("utf-8")):
            sys.exit(f"{f.name} contains a Google API key. Nothing was published.")

    path = APP / "news.json"
    news = json.loads(path.read_text("utf-8"))
    if a.ko:
        day = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).date().isoformat()
        news = add_news(news, day, a.ko, a.en)
    text = json.dumps(news, ensure_ascii=False, indent=2) + "\n"
    if a.dry_run:
        return print(text)

    git("fetch", "-q", "origin")
    if git("rev-list", "--count", "HEAD..@{u}") != "0":
        sys.exit("The published version is newer than this copy. Pull first.")
    path.write_text(text, "utf-8")
    git("add", "--", str(APP))
    git("commit", "-q", "-m", a.message, "--", str(APP))
    git("push", "-q")
    print("Published:", git("log", "-1", "--format=%h %s"))


if __name__ == "__main__":
    main()
