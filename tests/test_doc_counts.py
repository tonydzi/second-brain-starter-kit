"""Guards for numbers and lists the docs copy from the repo.

Passport
  input:   scripts/sync_doc_counts.py (the patterns and the rewrite live there, one source);
           the tracked docs it reads; the "Start here" table in README.md
  checks:  (1) every "N skills" / "all N" / "N скиллов" claim equals the number of
           skills/*/SKILL.md, or the size of the Start here table; a line that states a
           past fact keeps its old number with the marker <!-- count-ok: history -->;
           (2) README.md, README.ru.md and llms.txt list the same Start here skills;
           (3) adding a skill and running --write leaves no stale claim, so the count is
           never typed by hand again
  why:     the count was typed by hand into 20+ places; each new skill updated some of them
           and left the rest lying (19.10: "100" in seven files on a 232-skill shelf, then
           "100" and "261" again on 234; 02.12 and 19.12 the same after a release)
  called:  by CI (python3 -m unittest discover -s tests), and by hand after adding a skill
  fix:     python3 scripts/sync_doc_counts.py --write
  stdlib only.
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import sync_doc_counts as sdc  # noqa: E402

HISTORY, SKILL_LINK, claims, start_here = sdc.HISTORY, sdc.SKILL_LINK, sdc.claims, sdc.start_here


def toy_repo(tmp: Path, skills: int, readme: str) -> Path:
    """A git repo with `skills` skills, a three-row Start here table and one more doc."""
    for i in range(skills):
        d = tmp / "skills" / f"s{i:03d}"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("---\nname: x\n---\n", encoding="utf-8")
    rows = "".join(f"| [`/s{i:03d}`](skills/s{i:03d}/SKILL.md) | x |\n" for i in range(3))
    (tmp / "README.md").write_text(readme + "\n## Start here: 3 skills\n\n" + rows + "\n## Next\n", encoding="utf-8")
    (tmp / "CHANGELOG.md").write_text("v1: shipped 10 skills\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
    subprocess.run(["git", "add", "-A"], cwd=tmp, check=True)
    return tmp


class DocCountTest(unittest.TestCase):
    def test_skill_counts_match_shelf(self):
        bad = sdc.problems(ROOT)
        self.assertEqual(bad, [], "docs state a skill count the shelf does not have "
                                  "(fix: python3 scripts/sync_doc_counts.py --write):\n" + "\n".join(bad))

    def test_start_here_same_everywhere(self):
        en = start_here(ROOT / "README.md")
        self.assertTrue(en, "README.md: Start here table lists no skills")
        for f in ("README.ru.md", "llms.txt"):
            other = start_here(ROOT / f) if f != "llms.txt" else SKILL_LINK.findall(
                (ROOT / f).read_text(encoding="utf-8").split("## Start here", 1)[-1].split("\n## ", 1)[0])
            self.assertEqual(sorted(other), sorted(en), f"{f}: Start here list differs from README.md")

    def test_claim_pattern_catches_the_known_shapes(self):
        found = [num for _, num, _ in claims("all 100 skills\n261 скилл\nвсе 100 скилл-команда\n"
                                             "**All 7 skill commands**\n232 battle-tested Claude Code skills\n"
                                             "The 100 `skills/*/SKILL.md` files\n~80 Claude Code skills\n"
                                             "18 движков, на которые скиллы\nвсе 14 возражений")]
        self.assertEqual(found, [100, 261, 100, 232, 100])
        self.assertEqual(list(claims(f"было 100 скиллов {HISTORY}")), [])

    def test_a_new_skill_is_repaired_by_write_not_by_hand(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = toy_repo(Path(t), 12, "12 skills on the shelf, **12 battle-tested skills**, 12 скиллов.\n"
                                        f"Once there were 10 skills {HISTORY}\n~80 skills elsewhere.\n")
            self.assertEqual(sdc.stale(tmp), [])
            new = tmp / "skills" / "brand-new"
            new.mkdir()
            (new / "SKILL.md").write_text("---\nname: brand-new\n---\n", encoding="utf-8")
            self.assertEqual(len(sdc.stale(tmp)), 3, "a new skill must make the three live claims stale")
            sdc.write(tmp)
            self.assertEqual(sdc.stale(tmp), [])
            text = (tmp / "README.md").read_text(encoding="utf-8")
            self.assertIn("13 skills on the shelf, **13 battle-tested skills**, 13 скиллов.", text)
            self.assertIn(f"Once there were 10 skills {HISTORY}", text, "history lines keep their number")
            self.assertIn("~80 skills elsewhere", text, "estimates of other systems are not claims")
            self.assertIn("## Start here: 3 skills", text, "the Start here size is a legitimate number")
            self.assertEqual((tmp / "CHANGELOG.md").read_text(encoding="utf-8"), "v1: shipped 10 skills\n")

    def test_a_stale_start_here_size_goes_to_the_table_not_to_the_shelf(self):
        self.assertEqual(sdc.target(24, 249, 25), 25)
        self.assertEqual(sdc.target(248, 249, 25), 249)
        self.assertEqual(sdc.fix_text("the 24 skills worth the first hour of 248 skills", 249, 25),
                         ("the 25 skills worth the first hour of 249 skills", 2))

    def test_write_repairs_drift_and_does_not_guess(self):
        # A number far from both legitimate ones may not be a count of ours ("12 skills in
        # this course"): --write leaves it, --check keeps it red until a human decides.
        self.assertIsNone(sdc.target(12, 249, 25))
        self.assertIsNone(sdc.target(100, 249, 25))
        self.assertEqual(sdc.fix_text("12 skills in this course, 248 skills on the shelf", 249, 25),
                         ("12 skills in this course, 249 skills on the shelf", 1))

    def test_every_phrasing_of_the_count_is_rewritten(self):
        old = "\n".join(["plus 248 ready-made skills it can use",
                         "rather than as 248 separate downloads.",
                         "Full map of all 248 → [skills/INDEX.md](skills/INDEX.md)",
                         "Полная карта всех 248 → skills/INDEX.md",
                         "Full map of all 248: skills/INDEX.md",
                         "text=second%20brain%3A%20248%20battle-tested%20skills%2C%20a"])
        new, changed = sdc.fix_text(old, 249, 25)
        self.assertEqual(changed, 6)
        self.assertNotIn("248", new)
        self.assertEqual(new.count("249"), 6)

    def test_an_unknown_phrasing_of_the_count_is_named(self):
        with tempfile.TemporaryDirectory() as t:
            tmp = toy_repo(Path(t), 12, "12 skills. A dozen and then some: 12 of our skills, counted.\n")
            self.assertEqual(sdc.stale(tmp), [])
            self.assertEqual(len(sdc.unseen(tmp)), 1, "a bare shelf count on a line about skills must be named")


if __name__ == "__main__":
    unittest.main()
