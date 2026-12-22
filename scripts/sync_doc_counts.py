#!/usr/bin/env python3
"""Keep the skill count in the docs equal to the shelf, without a human typing it.

Passport
  input:   every tracked *.md, *.json and llms.txt outside skills/, tests/, bible/, law/,
           CHANGELOG.md and CONFORMANCE.md; skills/*/SKILL.md (the real count);
           the "Start here" table in README.md (the second legitimate number)
  does:    --check  lists every count claim that matches neither number, and every bare
                    occurrence of the shelf count on a line about skills that no pattern
                    sees (a new phrasing the next rewrite would miss); exit 1 on either
           --write  rewrites each NEAR miss in place: to the shelf count, or to the size of
                    the Start here table when the stale number is nearer to that. A number
                    far from both is left alone and reported: it may not be a count of ours
  why:     the count lived in 20+ places and was typed by hand. Every new skill made the
           docs lie until someone noticed a red CI (19.10: "100" on a 232-skill shelf;
           02.12: 235 against 248; 19.12: 248 against 249). A guard that only fails does
           not fix the cause, so the number is now written by this script
  called:  by .github/workflows/conformance.yml (pull requests: in the checkout, so a new
           skill never turns the count test red; pushes to master: committed back as its
           own commit), by tests/test_doc_counts.py (same patterns, one source), by hand:
           python3 scripts/sync_doc_counts.py --write
  breaks:  a line that states a past fact must carry <!-- count-ok: history -->, otherwise
           --write will "correct" history; a new way of saying the count needs a pattern in
           PATTERNS (--check names the line); if the Start here heading or table format
           changes, update START_HEADING
  stdlib only.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START_HEADING = re.compile(r"^## (Start here|С чего начать)\b.*$", re.M)
SKILL_LINK = re.compile(r"\[`?/([a-z0-9][a-z0-9-]*)`?\]\((?:https://github\.com/[^)]*/)?skills/\1/SKILL\.md\)")
# A number, at most three words from a short list, then "skill"/"скилл": "234 skills",
# "232 battle-tested Claude Code skills", "100 `skills/*/SKILL.md`", "261 скилл".
# "~80 skills" (an estimate of some other system) and "18 движков, ... скиллы" are not claims.
CLAIM = re.compile(
    r"(?<![\w.#/~-])(\d{2,4})(?![\d.,])\s+\**"
    r"(?:(?:battle-tested|production-tested|plain-text|ready-made|Claude|Code)\s+){0,3}`?"
    r"(?:skills?\b|скилл)",
    re.I,
)
# The same count said without the word right after it. Group 1 is always the number.
PATTERNS = (
    CLAIM,
    # "Full map of all 249 →", "всех 249:"; not "все 14 возражений" (a word follows).
    re.compile(r"\b(?:all|всех)\s+(\d{2,4})(?!\d|[.,]\d|\s+\w)", re.I),
    # "rather than as 249 separate downloads"
    re.compile(r"(?<![\w.#/~-])(\d{2,4})(?![\d.,])\s+separate\s+downloads", re.I),
    # share links: "...%20249%20battle-tested%20skills..."
    re.compile(r"(?<=%20)(\d{2,4})(?=%20(?:[A-Za-z-]+%20){0,3}skills)", re.I),
)
ABOUT_SKILLS = re.compile(r"skill|скилл", re.I)
# Generated or historical text that is not about today's shelf.
SKIP_PREFIX = ("skills/", "tests/", "bible/", "law/")
SKIP_FILES = {"CHANGELOG.md", "CONFORMANCE.md"}
HISTORY = "<!-- count-ok: history -->"
# --write repairs drift, it does not guess: the shelf grows by a few skills between releases.
NEAR_TOTAL, NEAR_STARTER = 20, 5


def tracked(root: Path = ROOT) -> list[Path]:
    out = subprocess.run(["git", "ls-files", "*.md", "*.json", "llms.txt"], cwd=root,
                         capture_output=True, text=True, check=True).stdout.split()
    return [root / p for p in out if not p.startswith(SKIP_PREFIX) and p not in SKIP_FILES]


def shelf_count(root: Path = ROOT) -> int:
    return sum(1 for d in (root / "skills").iterdir() if (d / "SKILL.md").is_file())


def start_here(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    m = START_HEADING.search(text)
    if not m:
        raise AssertionError(f"{path.name}: no Start here heading")
    nxt = re.search(r"^## ", text[m.end():], re.M)
    block = text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]
    return SKILL_LINK.findall(block)


def spans(line: str) -> list[tuple[int, int, int, str]]:
    """(start, end, number, fragment) of every count on the line, left to right, no doubles."""
    found = {}
    for pat in PATTERNS:
        for m in pat.finditer(line):
            found.setdefault(m.start(1), (m.start(1), m.end(1), int(m.group(1)), m.group(0)))
    return [found[k] for k in sorted(found)]


def claims(text: str):
    """Yield (line number, stated number, matched fragment) for every count claim."""
    for n, line in enumerate(text.splitlines(), 1):
        if HISTORY in line:
            continue
        for _, _, num, frag in spans(line):
            yield n, num, frag


def numbers(root: Path = ROOT) -> tuple[int, int]:
    return shelf_count(root), len(start_here(root / "README.md"))


def stale(root: Path = ROOT) -> list[str]:
    total, starter = numbers(root)
    return [f"{p.relative_to(root)}:{n}: {frag!r} (shelf has {total})"
            for p in tracked(root) for n, num, frag in claims(p.read_text(encoding="utf-8"))
            if num not in (total, starter)]


def unseen(root: Path = ROOT) -> list[str]:
    """The shelf count written in a way no pattern sees: the next --write would skip it."""
    total, _ = numbers(root)
    bare = re.compile(r"(?<![\d.])%d(?![\d.]\d|\d)" % total)
    out = []
    for p in tracked(root):
        for n, raw in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            line = raw.replace("%20", " ")
            if HISTORY in raw or not ABOUT_SKILLS.search(line):
                continue
            seen = sum(1 for _, _, num, _ in spans(raw) if num == total)
            if len(bare.findall(line)) > seen:
                out.append(f"{p.relative_to(root)}:{n}: the count {total} is written in a way "
                           f"scripts/sync_doc_counts.py does not recognise (add a pattern to PATTERNS)")
    return out


def target(num: int, total: int, starter: int) -> int | None:
    """Which legitimate number a stale one was meant to be; None when it is near neither."""
    near_t, near_s = abs(num - total) <= NEAR_TOTAL, abs(num - starter) <= NEAR_STARTER
    if near_s and (not near_t or abs(num - starter) < abs(num - total)):
        return starter
    return total if near_t else None


def fix_text(text: str, total: int, starter: int) -> tuple[str, int]:
    changed = 0
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if HISTORY in line:
            continue
        for start, end, num, _ in reversed(spans(line)):
            new = None if num in (total, starter) else target(num, total, starter)
            if new is not None:
                line = line[:start] + str(new) + line[end:]
                changed += 1
        lines[i] = line
    return "\n".join(lines), changed


def write(root: Path = ROOT) -> list[str]:
    total, starter = numbers(root)
    done = []
    for p in tracked(root):
        old = p.read_text(encoding="utf-8")
        new, changed = fix_text(old, total, starter)
        if changed:
            p.write_text(new, encoding="utf-8")
            done.append(f"{p.relative_to(root)}: {changed} number(s) -> shelf {total} / start here {starter}")
    return done


def problems(root: Path = ROOT) -> list[str]:
    return stale(root) + unseen(root)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true", help="exit 1 if a doc states a count the shelf does not have")
    g.add_argument("--write", action="store_true", help="rewrite stale counts in place")
    a = ap.parse_args(argv)
    if a.write:
        done = write()
        print("\n".join(done) if done else "skill counts already match the shelf")
        left = problems()
        if left:
            print("not repaired by --write (far from the shelf count, or an unknown phrasing). Fix by hand, "
                  f"or mark a past fact with {HISTORY}:\n" + "\n".join(left), file=sys.stderr)
            return 1
        return 0
    bad = problems()
    if bad:
        print("docs state a skill count the shelf does not have:\n" + "\n".join(bad)
              + "\nfix: python3 scripts/sync_doc_counts.py --write", file=sys.stderr)
        return 1
    print(f"skill counts match the shelf ({shelf_count()})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
