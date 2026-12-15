"""Eight deliberately broken setups. Runs with no model and no network:
    python tests/test_checks.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import helper  # noqa: E402

GOOD = dict(env={"OPENROUTER_API_KEY": "x"}, py=(3, 13, 0), in_venv=True, version="0.1.26")
# name, provider, what to break, check that must FAIL (None = all pass)
CASES = [
    ("healthy setup", "openrouter", {}, None),
    ("old Python", "openrouter", {"py": (3, 9, 0)}, "Python 3.11"),
    ("no virtual environment", "openrouter", {"in_venv": False}, "virtual environment"),
    ("OpenMinion missing", "openrouter", {"version": None}, "OpenMinion installed"),
    ("no OpenRouter key", "openrouter", {"env": {}}, "OPENROUTER_API_KEY"),
    ("no Groq key", "groq", {"env": {}}, "GROQ_API_KEY"),
    ("empty key", "openrouter", {"env": {"OPENROUTER_API_KEY": ""}}, "OPENROUTER_API_KEY"),
    ("demo needs no key", "demo", {"env": {}}, None),
]


def main():
    failed = 0
    for name, provider, change, must_fail in CASES:
        results = helper.run_checks(provider, **{**GOOD, **change})
        bad = [n for n, ok, _ in results if not ok]
        good = (not bad) if must_fail is None else (len(bad) == 1 and must_fail in bad[0])
        failed += not good
        print(("PASS " if good else "FAIL ") + name)
    print(f"{len(CASES) - failed}/{len(CASES)} passed")
    return failed


if __name__ == "__main__":
    sys.exit(main())
