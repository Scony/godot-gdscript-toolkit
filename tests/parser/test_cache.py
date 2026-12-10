import os
from importlib.metadata import version
from unittest.mock import patch

from gdtoolkit.parser.parser import Parser


def test_cache_directory_created_concurrently(tmp_path):
    cache_dirpath = str(tmp_path / "gdtoolkit" / version("gdtoolkit"))
    original_makedirs = os.makedirs

    def makedirs_racing_with_other_process(path, *args, **kwargs):
        # Another process creates the directory right before we do.
        if path == cache_dirpath:
            original_makedirs(path, exist_ok=True)
        return original_makedirs(path, *args, **kwargs)

    with patch(
        "gdtoolkit.parser.parser.get_cache_directory", return_value=str(tmp_path)
    ):
        a_parser = Parser()
    with patch(
        "gdtoolkit.parser.parser.os.makedirs", makedirs_racing_with_other_process
    ):
        a_parser.parse("pass\n")

    assert os.path.isfile(os.path.join(cache_dirpath, "parser.pickle"))
