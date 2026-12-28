import re
from typing import List, Optional, Tuple

from lark import Tree

from ..parser import parser
from .context import Context
from .constants import (
    TAB_INDENT_SIZE,
    INLINE_COMMENT_OFFSET,
    GLOBAL_SCOPE_SURROUNDING_EMPTY_LINES_TABLE,
)
from .types import FormattedLines
from .block import format_block
from .class_statement import format_class_statement
from .comments import (
    gather_standalone_comments,
    gather_inline_comments,
)


def format_code(
    gdscript_code: str,
    max_line_length: int,
    spaces_for_indent: Optional[int] = None,
    parse_tree: Optional[Tree] = None,
    comment_parse_tree: Optional[Tree] = None,
) -> str:
    parse_tree = (
        parse_tree
        if parse_tree is not None
        else parser.parse(gdscript_code, gather_metadata=True)
    )
    comment_parse_tree = (
        comment_parse_tree
        if comment_parse_tree is not None
        else parser.parse_comments(gdscript_code)
    )
    gdscript_code_lines = [
        "",
        *gdscript_code.splitlines(),
    ]  # type: List[str]
    formatted_lines = []  # type: FormattedLines
    single_indent_size = (
        TAB_INDENT_SIZE if spaces_for_indent is None else spaces_for_indent
    )
    single_indent_string = (
        "\t" if spaces_for_indent is None else " " * spaces_for_indent
    )
    context = Context(
        single_indent_size=single_indent_size,
        single_indent_string=single_indent_string,
        previously_processed_line_number=0,
        max_line_length=max_line_length,
        gdscript_code_lines=gdscript_code_lines,
        standalone_comments=gather_standalone_comments(
            gdscript_code, comment_parse_tree
        ),
        inline_comments=gather_inline_comments(gdscript_code, comment_parse_tree),
    )
    formatted_lines, _ = format_block(
        parse_tree.children,
        format_class_statement,
        context,
        GLOBAL_SCOPE_SURROUNDING_EMPTY_LINES_TABLE,
    )
    formatted_lines.append((None, ""))
    formatted_lines = _add_inline_comments(formatted_lines, context.inline_comments)
    formatted_lines = _add_standalone_comments(
        formatted_lines, context.standalone_comments, context.indent_regex
    )
    lines = _restore_unformatted_regions(
        [line for _, line in formatted_lines], gdscript_code_lines
    )
    return "\n".join(lines)


def _restore_unformatted_regions(
    formatted_lines: List[str], gdscript_code_lines: List[str]
) -> List[str]:
    """Replaces formatted lines between '# gdformat: off' and '# gdformat: on'
    comments with the original ones. The markers are matched by their order."""
    original_regions = _find_unformatted_regions(gdscript_code_lines)
    formatted_regions = _find_unformatted_regions(formatted_lines[:-1])
    lines = formatted_lines[:]
    for (original_begin, original_end), (formatted_begin, formatted_end) in reversed(
        list(zip(original_regions, formatted_regions))
    ):
        lines[formatted_begin:formatted_end] = gdscript_code_lines[
            original_begin:original_end
        ]
    return lines


def _find_unformatted_regions(lines: List[str]) -> List[Tuple[int, int]]:
    regions = []
    region_begin = None
    for i, line in enumerate(lines):
        match = re.match(r"^#\s*gdformat\s*:\s*(off|on)$", line.strip())
        if match is not None and match.group(1) == "off" and region_begin is None:
            region_begin = i + 1
        elif match is not None and match.group(1) == "on" and region_begin is not None:
            regions.append((region_begin, i))
            region_begin = None
    if region_begin is not None:
        regions.append((region_begin, len(lines)))
    return regions


def _add_inline_comments(
    formatted_lines: FormattedLines, comments: List[Optional[str]]
) -> FormattedLines:
    remaining_comments = comments[:]
    postprocessed_lines = []  # type: FormattedLines
    comment_offset = " " * INLINE_COMMENT_OFFSET

    for line_no, line in reversed(formatted_lines):
        if line_no is None:
            postprocessed_lines.append((line_no, line))
            continue
        comments = remaining_comments[line_no:]
        remaining_comments = remaining_comments[:line_no]
        if comments != []:
            new_line = comment_offset.join(
                [line] + [c for c in comments if c is not None]
            )
            postprocessed_lines.append((line_no, new_line))
        else:
            postprocessed_lines.append((line_no, line))

    return list(reversed(postprocessed_lines))


def _add_standalone_comments(
    formatted_lines: FormattedLines,
    standalone_comments: List[Optional[str]],
    indent_regex: re.Pattern,
) -> FormattedLines:
    remaining_comments = standalone_comments[:]
    postprocessed_lines = []  # type: FormattedLines

    for line_no, line in reversed(formatted_lines):
        if line_no is None:
            remaining_comments, comments = _split_at_comment(remaining_comments, line)
        else:
            comments = remaining_comments[line_no:]
            remaining_comments = remaining_comments[:line_no]
        if any(comment is not None for comment in comments):
            indent = _get_greater_indent(line, postprocessed_lines[-1][1], indent_regex)
            postprocessed_lines += [
                (None, f"{indent}{comment}")
                for comment in reversed(comments)
                if comment is not None
            ]
        postprocessed_lines.append((line_no, line))

    return list(reversed(postprocessed_lines))


def _split_at_comment(
    comments: List[Optional[str]], line: str
) -> Tuple[List[Optional[str]], List[Optional[str]]]:
    """Splits comments into those before and those after the comment from the given
    line. If the line is not a comment, there are none after it."""
    comment_from_line = line.strip()
    if comment_from_line != "":
        for i in range(len(comments) - 1, -1, -1):
            if comments[i] == comment_from_line:
                return comments[:i], comments[i + 1 :]
    return comments, []


def _get_greater_indent(line_a: str, line_b: str, indent_regex: re.Pattern):
    line_a_match = indent_regex.search(line_a)
    line_b_match = indent_regex.search(line_b)
    line_a_indent = "" if line_a_match is None else line_a_match.group(0)
    line_b_indent = "" if line_b_match is None else line_b_match.group(0)
    return line_a_indent if len(line_a_indent) > len(line_b_indent) else line_b_indent
