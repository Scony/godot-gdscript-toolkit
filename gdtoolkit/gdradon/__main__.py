"""GDScript code metrics calculator

Experimental tool which converts GDScript code to Python and runs radon tool on it.

Usage:
  gdradon cc <path>... [options]

Options:
  -h --help                  Show this screen.
  --version                  Show version.

Examples:
  gdradon cc file1.gd file2.gd path/
"""

import sys
from typing import List
from importlib.metadata import version as pkg_version

from docopt import docopt
from radon.complexity import cc_rank, cc_visit
from radon.visitors import Function
from radon.cli.colors import LETTERS_COLORS, RANKS_COLORS, RESET

from gdtoolkit.common.utils import find_gd_files_from_paths
from gdtoolkit.gd2py import convert_code_with_line_mapping

Path = str


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    arguments = docopt(
        __doc__,
        version="gdradon {}".format(pkg_version("gdtoolkit")),
    )

    files: List[Path] = find_gd_files_from_paths(arguments["<path>"])
    for file_path in files:
        _cc(file_path)


def _cc(file_path: str) -> None:
    try:
        with open(file_path, "r", encoding="utf-8-sig") as handle:
            python_code, line_mapping = convert_code_with_line_mapping(handle.read())
            results = cc_visit(python_code)
            if not results:
                return
            print(file_path)
            for result in results:
                letter = "F" if isinstance(result, Function) else "C"
                rank = cc_rank(result.complexity)
                source_position = line_mapping[result.lineno - 1]
                # pylint: disable=duplicate-string-formatting-argument
                print(
                    "    {}{}{} {}:{} {} - {}{} ({}){}".format(
                        LETTERS_COLORS[letter],
                        letter,
                        RESET,
                        source_position.line,
                        source_position.column,
                        result.name,
                        RANKS_COLORS[rank],
                        rank,
                        result.complexity,
                        RESET,
                    )
                )
    except OSError as exception:
        print(
            "Cannot open file '{}': {}".format(file_path, exception.strerror),
            file=sys.stderr,
        )
    except Exception as exception:  # pylint: disable=broad-except
        print(
            "Cannot process file '{}' due to exception: {}".format(
                file_path, exception
            ),
            file=sys.stderr,
        )
