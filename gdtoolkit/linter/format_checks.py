import re
from functools import partial
from types import MappingProxyType
from typing import Callable, List, Set, Tuple

from lark import Token, Tree

from .problem import Problem


def lint(
    gdscript_code: str, parse_tree: Tree, config: MappingProxyType
) -> List[Problem]:
    disable = config["disable"]
    checks_to_run_w_code = [
        (
            "max-line-length",
            partial(
                _max_line_length_check,
                config["max-line-length"],
                config["tab-characters"],
            ),
        ),
        (
            "max-file-lines",
            partial(_max_file_lines_check, config["max-file-lines"]),
        ),
        (
            "trailing-whitespace",
            partial(
                _trailing_ws_check,
                _gather_lines_ending_inside_multiline_strings(parse_tree),
            ),
        ),
        (
            "mixed-tabs-and-spaces",
            partial(
                _mixed_tabs_and_spaces_check,
                _gather_lines_inside_multiline_strings(parse_tree),
            ),
        ),
    ]  # type: List[Tuple[str, Callable]]
    problem_clusters = (
        x[1](gdscript_code) if x[0] not in disable else [] for x in checks_to_run_w_code
    )
    problems = [problem for cluster in problem_clusters for problem in cluster]
    return problems


def _max_line_length_check(threshold, tab_characters, code: str) -> List[Problem]:
    problems = []
    lines = code.splitlines()
    for line_number, line in enumerate(lines):
        assert tab_characters is not None
        line = line.replace("\t", " " * tab_characters)
        if len(line) > threshold:
            problems.append(
                Problem(
                    name="max-line-length",
                    description="Max allowed line length ({}) exceeded".format(
                        threshold
                    ),
                    line=line_number + 1,
                    column=0,
                )
            )
    return problems


def _max_file_lines_check(threshold, code: str) -> List[Problem]:
    problems = []
    lines = code.splitlines()
    if len(lines) > threshold:
        problems.append(
            Problem(
                name="max-file-lines",
                description="Max allowed file lines num ({}) exceeded".format(
                    threshold
                ),
                line=len(lines),
                column=0,
            )
        )
    return problems


def _trailing_ws_check(
    lines_ending_inside_multiline_strings: Set[int], code: str
) -> List[Problem]:
    problems = []
    lines = code.splitlines()
    for line_number, line in enumerate(lines):
        if line_number + 1 in lines_ending_inside_multiline_strings:
            continue
        if re.search(r"\s$", line) is not None:
            problems.append(
                Problem(
                    name="trailing-whitespace",
                    description="Trailing whitespace(s)",
                    line=line_number + 1,
                    column=0,
                )
            )
    return problems


def _gather_multiline_string_tokens(parse_tree: Tree) -> List[Token]:
    return list(
        parse_tree.scan_values(
            lambda v: getattr(v, "type", None)
            in ["LONG_STRING", "LONG_RSTRING", "REGULAR_STRING", "REGULAR_RSTRING"]
        )
    )


def _gather_lines_inside_multiline_strings(parse_tree: Tree) -> Set[int]:
    lines = set()  # type: Set[int]
    for token in _gather_multiline_string_tokens(parse_tree):
        # Leading whitespace of every line but the first one belongs to the string.
        lines.update(range(token.line + 1, token.end_line + 1))
    return lines


def _gather_lines_ending_inside_multiline_strings(parse_tree: Tree) -> Set[int]:
    lines = set()  # type: Set[int]
    for token in _gather_multiline_string_tokens(parse_tree):
        # Trailing whitespace of every line but the last one belongs to the string.
        lines.update(range(token.line, token.end_line))
    return lines


def _mixed_tabs_and_spaces_check(
    lines_inside_multiline_strings: Set[int], code: str
) -> List[Problem]:
    problems = []
    lines = code.splitlines()
    for line_number, line in enumerate(lines):
        if line_number + 1 in lines_inside_multiline_strings:
            continue
        if re.search("^(\t+ +| +\t+)", line) is not None:
            problems.append(
                Problem(
                    name="mixed-tabs-and-spaces",
                    description="Mixed tabs and spaces",
                    line=line_number + 1,
                    column=0,
                )
            )
    return problems
