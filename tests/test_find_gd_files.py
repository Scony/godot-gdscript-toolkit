import os

from gdtoolkit.common.utils import find_gd_files_from_paths


def test_file_in_excluded_directory_is_skipped(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    paths = [
        os.path.join("addons", "x", "a.gd"),
        os.path.join(str(tmp_path), "addons", "b.gd"),
        "c.gd",
        os.path.join("src", "d.gd"),
    ]
    assert find_gd_files_from_paths(paths, frozenset({"addons"})) == paths[2:]


def test_excluded_directory_above_current_one_is_ignored(tmp_path, monkeypatch):
    project_dir = tmp_path / "addons" / "project"
    project_dir.mkdir(parents=True)
    monkeypatch.chdir(project_dir)
    paths = ["a.gd", str(project_dir / "b.gd")]
    assert find_gd_files_from_paths(paths, frozenset({"addons"})) == paths


def test_file_outside_current_directory_is_checked(tmp_path, monkeypatch):
    (tmp_path / "cwd").mkdir()
    monkeypatch.chdir(tmp_path / "cwd")
    paths = [os.path.join("..", "addons", "a.gd"), os.path.join("..", "b.gd")]
    assert find_gd_files_from_paths(paths, frozenset({"addons"})) == paths[1:]
