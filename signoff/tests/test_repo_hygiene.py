"""The lint passes on this tree and fails, naming the file, on each planted fault."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SIGNOFF = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SIGNOFF))

import repo_hygiene  # noqa: E402

REPO = SIGNOFF.parent
CLEAN = {
    "README.md": f"# block\n\n{repo_hygiene.REPRODUCE_HEADING}\n",
    "package.json": json.dumps({"scripts": {"lint": "python3 check.py"}}),
    "ok.py": "x = 1\n",
}


def plant(tmp_path, **changes):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    for name, text in {**CLEAN, **changes}.items():
        (tmp_path / name).write_text(text, encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "-A"], check=True)


def test_this_tree_passes():
    assert [e for _, errors in repo_hygiene.run_all(REPO) for e in errors] == []


def test_clean_fixture_passes(tmp_path, capsys):
    plant(tmp_path)
    assert repo_hygiene.main(["--root", str(tmp_path)]) == 0


@pytest.mark.parametrize(
    ("name", "text"),
    [
        ("bad.py", "def (:\n"),
        ("bad.json", "{,}\n"),
        ("nan.json", '{"a": NaN}\n'),
        ("package.json", '{"scripts": {"lint": "echo \\"lint not configured\\" && exit 1"}}'),
        ("package.json", '{"scripts": {"lint": "true"}}'),
        ("package.json", '{"scripts": {"lint": "echo \\"todo; later\\""}}'),
        ("README.md", "# block\n"),
    ],
)
def test_planted_fault_fails_and_names_the_file(tmp_path, capsys, name, text):
    plant(tmp_path, **{name: text})
    assert repo_hygiene.main(["--root", str(tmp_path)]) == 1
    assert name in capsys.readouterr().err
