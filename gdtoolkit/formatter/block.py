from types import MappingProxyType
from typing import List, Callable

from lark import Tree

from ..common.utils import get_line, get_column, get_end_line, get_end_column
from .types import Outcome, FormattedLines
from .context import Context
from .constants import (
    TAB_INDENT_SIZE,
    DEFAULT_SURROUNDING_EMPTY_LINES_TABLE as DEFAULT_SURROUNDINGS_TABLE,
)
from .annotation import (
    is_non_standalone_annotation,
    prepend_annotations_to_formatted_line,
    is_abstract_annotation_for_statement,
)


def format_block(
    statements: List[Tree],
    statement_formatter: Callable,
    context: Context,
    surrounding_empty_lines_table: MappingProxyType = DEFAULT_SURROUNDINGS_TABLE,
) -> Outcome:
    def is_non_standalone_annotation_at_given_scope(statement):
        if is_non_standalone_annotation(statement):
            if (
                statement_formatter.__name__ == "format_func_statement"
                and statement.children[0].value == "warning_ignore"
            ):
                return False
            return True
        return False

    previous_statement_name = None
    formatted_lines = []  # type: FormattedLines
    previously_processed_line_number = context.previously_processed_line_number

    for i, statement in enumerate(statements):
        # Check if this is an abstract annotation followed by an abstract function or class_name
        next_statement = statements[i + 1] if i + 1 < len(statements) else None
        is_abstract_for_statement = (
            next_statement is not None
            and is_abstract_annotation_for_statement(statement, next_statement)
        )

        if (
            is_non_standalone_annotation_at_given_scope(statement)
            or is_abstract_for_statement
        ):
            context.annotations.append(statement)
            if len(context.annotations) > 1:
                continue

        blank_lines = reconstruct_blank_lines_in_range(
            previously_processed_line_number, get_line(statement), context
        )
        if previous_statement_name is None:
            blank_lines = _remove_empty_strings_from_begin(blank_lines)
        else:
            blank_lines = _add_extra_blanks_due_to_previous_statement(
                blank_lines,
                previous_statement_name,  # type: ignore
                surrounding_empty_lines_table,
            )
            blank_lines = _add_extra_blanks_due_to_next_statement(
                blank_lines, statement.data, surrounding_empty_lines_table
            )

        # Handle first annotation case
        if (
            is_non_standalone_annotation_at_given_scope(statement)
            or is_abstract_for_statement
        ) and len(context.annotations) == 1:
            formatted_lines += blank_lines
            continue

        if len(context.annotations) == 0:
            formatted_lines += blank_lines

        lines, previously_processed_line_number = statement_formatter(
            statement, context
        )
        if len(context.annotations) > 0:
            lines = prepend_annotations_to_formatted_line(lines[0], context) + lines[1:]
        formatted_lines += lines
        previous_statement_name = statement.data

    # Handle end of block
    dedent_line_number = _find_dedent_line_number(
        previously_processed_line_number, statements, context
    )
    formatted_lines += _remove_empty_strings_from_end(
        reconstruct_blank_lines_in_range(
            previously_processed_line_number, dedent_line_number, context
        )
    )
    return (formatted_lines, dedent_line_number - 1)


def reconstruct_blank_lines_in_range(
    begin: int, end: int, context: Context
) -> FormattedLines:
    comments_in_range = context.standalone_comments[begin + 1 : end]
    reconstructed_lines = []
    for line_no, comment in zip(range(begin + 1, end), comments_in_range):
        if comment is not None:
            prefix = (
                context.indent_string
                if not context.gdscript_code_lines[line_no].startswith("#")
                else ""
            )
            reconstructed_lines.append(prefix + comment)
        else:
            reconstructed_lines.append("")
    reconstructed_lines = _squeeze_lines(reconstructed_lines)
    return list(zip([None for _ in range(begin + 1, end)], reconstructed_lines))


def _find_dedent_line_number(
    previously_processed_line_number: int, statements: List[Tree], context: Context
) -> int:
    if (
        previously_processed_line_number == len(context.gdscript_code_lines) - 1
        or context.indent == 0
    ):
        return len(context.gdscript_code_lines)
    if _is_followed_by_code_in_the_same_line(
        statements[-1], previously_processed_line_number, context
    ):
        return previously_processed_line_number + 1
    block_indent = _get_block_source_indent(statements, context)
    line_no = previously_processed_line_number + 1
    for line in context.gdscript_code_lines[previously_processed_line_number + 1 :]:
        if line.strip() != "" and _get_source_indent(line) < block_indent:
            break
        line_no += 1
    for line in context.gdscript_code_lines[line_no - 1 :: -1]:
        if line.strip() == "":
            line_no -= 1
        else:
            break
    return line_no


def _is_followed_by_code_in_the_same_line(
    statement: Tree, last_line_number: int, context: Context
) -> bool:
    # Only a lambda body can be followed by code, e.g. by the next call argument.
    # Any comment below that line is not a part of the body then.
    end_column = get_end_column(statement)
    if get_end_line(statement) != last_line_number or end_column is None:
        return False  # The statement includes the newline after it.
    last_line = context.gdscript_code_lines[last_line_number]
    rest_of_line = last_line[end_column - 1 :].lstrip("; \t")
    return rest_of_line != "" and not rest_of_line.startswith("#")


def _get_block_source_indent(statements: List[Tree], context: Context) -> int:
    # The indentation is taken from the source code because it may differ from
    # the one used for output (e.g. when formatting a file indented with spaces
    # using a different number of spaces or tabs).
    first_statement_line = context.gdscript_code_lines[get_line(statements[0])]
    first_statement_indent = _get_source_indent(first_statement_line)
    if first_statement_line[: get_column(statements[0]) - 1].strip() == "":
        return first_statement_indent
    # The block starts in the middle of a line (e.g. "if x: pass" or an inline
    # lambda) so any subsequent line indented no deeper than that line ends it.
    return first_statement_indent + 1


def _get_source_indent(line: str) -> int:
    # Tabs are expanded so that lines indented differently (e.g. comments
    # indented with spaces in a file indented with tabs) can be compared.
    whitespace_prefix = line[: len(line) - len(line.lstrip())]
    return len(whitespace_prefix.expandtabs(TAB_INDENT_SIZE))


def _add_extra_blanks_due_to_previous_statement(
    blank_lines: FormattedLines,
    previous_statement_name: str,
    surrounding_empty_lines_table: MappingProxyType,
) -> FormattedLines:
    # assumption: there is no sequence of empty lines longer than 1 (in blank lines)
    forced_blanks_num = surrounding_empty_lines_table.get(previous_statement_name)
    if forced_blanks_num is None:
        return blank_lines
    lines_to_prepend = forced_blanks_num
    lines_to_prepend -= 1 if len(blank_lines) > 0 and blank_lines[0][1] == "" else 0
    empty_line = [(None, "")]  # type: FormattedLines
    return lines_to_prepend * empty_line + blank_lines


def _add_extra_blanks_due_to_next_statement(
    blank_lines: FormattedLines,
    next_statement_name: str,
    surrounding_empty_lines_table: MappingProxyType,
) -> FormattedLines:
    # assumption: there is no sequence of empty lines longer than 2 (in blank lines)
    forced_blanks_num = surrounding_empty_lines_table.get(next_statement_name)
    if forced_blanks_num is None:
        return blank_lines
    first_empty_line_ix_from_end = _find_first_empty_line_ix_from_end(blank_lines)
    empty_lines_already_in_place = 1 if first_empty_line_ix_from_end > -1 else 0
    empty_lines_already_in_place += (
        1
        if first_empty_line_ix_from_end > 0
        and blank_lines[first_empty_line_ix_from_end - 1][1] == ""
        else 0
    )
    lines_to_inject = forced_blanks_num
    lines_to_inject -= empty_lines_already_in_place
    empty_line = [(None, "")]  # type: FormattedLines
    if first_empty_line_ix_from_end == -1:
        return lines_to_inject * empty_line + blank_lines
    return (
        blank_lines[:first_empty_line_ix_from_end]
        + lines_to_inject * empty_line
        + blank_lines[first_empty_line_ix_from_end:]
    )


def _find_first_empty_line_ix_from_end(blank_lines: FormattedLines) -> int:
    for line_no, (_, line) in reversed(list(enumerate(blank_lines))):
        if line == "":
            return line_no
    return -1


def _squeeze_lines(lines: List[str]) -> List[str]:
    squeezed_lines = []
    previous_line = None
    for line in lines:
        if line != "" or previous_line != "":
            squeezed_lines.append(line)
        previous_line = line
    return squeezed_lines


def _remove_empty_strings_from_begin(lst: FormattedLines) -> FormattedLines:
    for i, (_, line) in enumerate(lst):
        if line != "":
            return lst[i:]
    return []


def _remove_empty_strings_from_end(lst: FormattedLines) -> FormattedLines:
    return list(reversed(_remove_empty_strings_from_begin(list(reversed(lst)))))
