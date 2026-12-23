import subprocess

from ..common import write_file


def test_cc_on_empty_file_succeeds(tmp_path):
    dummy_file = write_file(tmp_path, "script.gd", "")
    outcome = subprocess.run(
        ["gdradon", "cc", dummy_file], check=False, capture_output=True
    )
    assert outcome.returncode == 0
    assert len(outcome.stdout.decode().splitlines()) == 0
    assert len(outcome.stderr.decode().splitlines()) == 0


def test_cc_on_file_with_single_function_succeeds(tmp_path):
    dummy_file = write_file(tmp_path, "script.gd", "func foo(): pass\n")
    outcome = subprocess.run(
        ["gdradon", "cc", dummy_file], check=False, capture_output=True
    )
    assert outcome.returncode == 0
    assert len(outcome.stdout.decode().splitlines()) == 2
    assert len(outcome.stderr.decode().splitlines()) == 0


def test_cc_reports_gdscript_source_positions(tmp_path):
    dummy_file = write_file(
        tmp_path,
        "script.gd",
        """extends Node3D

@export var name = "World"

func _ready():
    print("Hello, %s!" % name)

class Inner:
	static func foo(x):
		if x:
			pass
""",
    )
    outcome = subprocess.run(
        ["gdradon", "cc", dummy_file], check=False, capture_output=True
    )
    assert outcome.returncode == 0
    assert outcome.stdout.decode().splitlines()[1:] == [
        "    F 5:0 _ready - A (1)",
        "    C 8:0 Inner - A (3)",
        "    F 9:1 foo - A (2)",
    ]
    assert len(outcome.stderr.decode().splitlines()) == 0


def test_cc_on_file_with_utf8_bom_succeeds(tmp_path):
    dummy_file = tmp_path / "script.gd"
    dummy_file.write_bytes(b"\xef\xbb\xbffunc foo(): pass\n")
    outcome = subprocess.run(
        ["gdradon", "cc", dummy_file], check=False, capture_output=True
    )
    assert outcome.returncode == 0, outcome.stderr.decode()
    assert outcome.stdout.decode().splitlines()[1:] == ["    F 1:0 foo - A (1)"]
