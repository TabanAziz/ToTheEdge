import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "totheedge"
DRAW = SKILL / "scripts" / "draw.py"
FAMILIES = ["--plain", "a", "b", "c", "--original", "d", "e", "f"]

sys.path.insert(0, str(ROOT / "evals"))


def draw(*args):
    return subprocess.run([sys.executable, str(DRAW), *args], capture_output=True, text=True, encoding="utf-8")


class DrawTest(unittest.TestCase):
    def test_prints_six_complete_directions(self):
        result = draw(*FAMILIES)
        self.assertEqual(result.returncode, 0, result.stderr)
        for column in ("mechanism", "person", "texture", "twist"):
            self.assertEqual(len(re.findall(rf"\b{column}  +\S", result.stdout)), 6, column)

    def test_repeats_closed_families(self):
        out = draw(*FAMILIES).stdout
        for family in "abcdef":
            self.assertIn(f"  - {family}\n", out)

    def test_seed_repeats_a_draw_and_default_does_not(self):
        self.assertEqual(draw("--seed", "7", *FAMILIES).stdout, draw("--seed", "7", *FAMILIES).stdout)
        self.assertNotEqual(draw(*FAMILIES).stdout, draw(*FAMILIES).stdout)

    def test_needs_both_maps(self):
        self.assertNotEqual(draw().returncode, 0)
        self.assertNotEqual(draw("--plain", "a", "b", "c").returncode, 0)
        result = draw("--plain", "a", "b", "c", "--original", "d")
        self.assertIn("map both middles", result.stderr)

    def test_rejects_bad_count(self):
        for count in ("0", "13"):
            self.assertNotEqual(draw("-n", count, *FAMILIES).returncode, 0)


class DataTest(unittest.TestCase):
    def test_lists_are_clean(self):
        for name, minimum in (("mechanisms", 100), ("roles", 100), ("situations", 60), ("surfaces", 70), ("conditions", 40), ("twists", 40)):
            lines = (SKILL / "data" / f"{name}.txt").read_text(encoding="utf-8").splitlines()
            self.assertGreaterEqual(len(lines), minimum, name)
            self.assertEqual(len(lines), len({line.lower() for line in lines}), f"duplicate in {name}")
            self.assertTrue(all(line == line.strip() and line for line in lines), name)

    def test_mechanisms_have_no_label(self):
        """A label such as 'Lichen: ...' leaks into the finished idea."""
        for line in (SKILL / "data" / "mechanisms.txt").read_text(encoding="utf-8").splitlines():
            self.assertNotIn(":", line)


class PackageTest(unittest.TestCase):
    def test_frontmatter_follows_the_agent_skills_spec(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        fields = dict(re.findall(r"^(\w[\w-]*): (.+)$", text.split("---")[1], re.M))
        self.assertEqual(fields["name"], SKILL.name)
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertLess(len(text.splitlines()), 500)

    def test_files_named_in_the_skill_exist(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for path in re.findall(r"\b((?:scripts|data)/[\w.]+)", text):
            self.assertTrue((SKILL / path).exists(), path)

    def test_draw_command_runs_as_written(self):
        """The command in the skill and the permission for it have to name the same script and the same starters."""
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        command = re.search(r'^python3 "/full/path/to/totheedge/(scripts/draw\.py)" (.+)$', text, re.M)
        self.assertIsNotNone(command)
        result = draw(*re.findall(r'--\w+|(?<=")[^" ]+(?=")', command[2]))
        self.assertEqual(result.returncode, 0, result.stderr)
        for shell in ("Bash", "PowerShell"):
            for start in ("python3", "python", "py"):
                self.assertIn(f'{shell}({start} "${{CLAUDE_SKILL_DIR}}/{command[1]}" *)', text)

    def test_manifests_agree(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["name"], market["plugins"][0]["name"])
        self.assertEqual(plugin["name"], SKILL.name)


class BenchTest(unittest.TestCase):
    def test_ablation_still_builds(self):
        import bench

        with tempfile.TemporaryDirectory() as tmp:
            text = (bench.without_draw(Path(tmp)) / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("## 2. Map both middles", text)
        self.assertNotIn("draw.py", text)

    def test_parse_survives_chatter(self):
        import bench

        self.assertEqual(bench.parse('Sure: {"same": [1, 2]} ok'), {"same": [1, 2]})
        self.assertIsNone(bench.parse("no json"))


if __name__ == "__main__":
    unittest.main()
