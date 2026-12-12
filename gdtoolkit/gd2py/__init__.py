from functools import partial
from typing import List, Callable, Dict, NamedTuple, Tuple

from lark import Tree

from ..common.types import Node
from ..parser import parser
from ..formatter.context import Context


class SourcePosition(NamedTuple):
    line: int
    column: int


ConvertedLine = Tuple[SourcePosition, str]


def convert_code(gdscript_code: str) -> str:
    python_code, _ = convert_code_with_line_mapping(gdscript_code)
    return python_code


def convert_code_with_line_mapping(
    gdscript_code: str,
) -> Tuple[str, List[SourcePosition]]:
    """Converts GDScript code to Python code and returns it along with
    the GDScript source position (1-based line, 0-based column)
    of every emitted Python line."""
    parse_tree = parser.parse(
        gdscript_code, gather_metadata=True
    )  # TODO: is metadata needed?
    context = Context(
        single_indent_size=1,
        single_indent_string="\t",
        previously_processed_line_number=-1,
        max_line_length=-1,
        gdscript_code_lines=[],
        standalone_comments=[],
        inline_comments=[],
    )  # TODO: create custom (small) context
    converted_lines = _convert_block(parse_tree.children, context)
    python_code = "\n".join([line for _, line in converted_lines] + [""])
    return python_code, [position for position, _ in converted_lines]


def _convert_block(statements: List[Tree], context: Context) -> List[ConvertedLine]:
    converted_lines = []  # type: List[ConvertedLine]
    for statement in statements:
        converted_lines += _convert_statement(statement, context)
    return converted_lines


def _convert_statement(statement: Tree, context: Context) -> List[ConvertedLine]:
    handlers = {
        # class statements:
        "annotation": _ignore,
        "pass_stmt": lambda s, c: _line(s, c, "pass"),
        "class_var_stmt": _convert_first_child_as_statement,
        "static_class_var_stmt": _convert_first_child_as_statement,
        "class_var_empty": lambda s, c: _line(s, c, f"{s.children[0].value} = None"),
        "class_var_assigned": _convert_var_statement_with_expression,
        "class_var_typed": lambda s, c: _line(s, c, f"{s.children[0].value} = None"),
        "class_var_typed_assgnd": _convert_var_statement_with_expression,
        "class_var_inf": _convert_var_statement_with_expression,
        "extends_stmt": _pass,
        "class_def": _convert_class_def,
        "func_def": _convert_func_def,
        "enum_stmt": _pass,  # TODO: implement
        "classname_stmt": _pass,
        "property_body_def": _pass,
        "classname_extends_stmt": _pass,
        "signal_stmt": _pass,
        "const_stmt": lambda s, c: _line(
            s,
            c,
            "{} = {}".format(
                s.children[0].children[0].value,
                _convert_expression_to_str(s.children[-1]),
            ),
        ),
        "static_func_def": _convert_first_child_as_statement,
        "abstract_func_def": _convert_abstract_func_def,
        "docstr_stmt": _pass,
        # func statements:
        "func_var_stmt": _convert_first_child_as_statement,
        "func_var_empty": lambda s, c: _line(s, c, f"{s.children[0].value} = None"),
        "func_var_assigned": _convert_var_statement_with_expression,
        "func_var_typed": lambda s, c: _line(s, c, f"{s.children[0].value} = None"),
        "func_var_typed_assgnd": _convert_var_statement_with_expression,
        "func_var_inf": _convert_var_statement_with_expression,
        "expr_stmt": _convert_first_child_as_statement,
        "expr": lambda s, c: _line(s, c, _convert_expression_to_str(s.children[0])),
        "return_stmt": lambda s, c: _line(
            s,
            c,
            "return"
            + (
                f" {_convert_expression_to_str(s.children[0])}"
                if len(s.children) > 0
                else ""
            ),
        ),
        "break_stmt": lambda s, c: _line(s, c, "break"),
        "breakpoint_stmt": lambda s, c: _line(s, c, "breakpoint"),
        "continue_stmt": lambda s, c: _line(s, c, "continue"),
        "if_stmt": lambda s, c: _convert_block(s.children, c),
        "if_branch": partial(_convert_branch_with_expression, "if"),
        "elif_branch": partial(_convert_branch_with_expression, "elif"),
        "else_branch": lambda s, c: _line(s, c, "else:")
        + _convert_block(s.children, c.create_child_context(-1)),
        "while_stmt": partial(_convert_branch_with_expression, "while"),
        "for_stmt": lambda s, c: _line(
            s,
            c,
            "for {} in {}:".format(
                s.children[0].value, _convert_expression_to_str(s.children[1])
            ),
        )
        + _convert_block(s.children[2:], c.create_child_context(-1)),
        "for_stmt_typed": lambda s, c: _line(
            s,
            c,
            "for {} in {}:".format(
                s.children[0].value, _convert_expression_to_str(s.children[2])
            ),
        )
        + _convert_block(s.children[3:], c.create_child_context(-2)),
        "match_stmt": _convert_match_statement,
        "match_branch": partial(_convert_branch_with_expression, "elif"),
        "guarded_match_branch": partial(_convert_branch_with_expression, "elif"),
    }  # type: Dict[str, Callable]
    return handlers[statement.data](statement, context)


def _source_position(statement: Tree) -> SourcePosition:
    return SourcePosition(statement.meta.line, statement.meta.column - 1)


def _line(statement: Tree, context: Context, text: str) -> List[ConvertedLine]:
    return [(_source_position(statement), f"{context.indent_string}{text}")]


def _ignore(_statement: Node, _context: Context) -> List[ConvertedLine]:
    return []


def _pass(statement: Tree, context: Context) -> List[ConvertedLine]:
    return _line(statement, context, "pass")


def _convert_first_child_as_statement(
    statement: Tree, context: Context
) -> List[ConvertedLine]:
    converted_lines = _convert_statement(statement.children[0], context)
    if len(converted_lines) == 0:
        return converted_lines
    # The wrapper may start before its child (e.g. 'static func'), so the first
    # line is attributed to the wrapper.
    _, first_line = converted_lines[0]
    return [(_source_position(statement), first_line)] + converted_lines[1:]


def _convert_var_statement_with_expression(
    statement: Tree, context: Context
) -> List[ConvertedLine]:
    return _line(
        statement,
        context,
        "{} = {}".format(
            statement.children[0].value,
            _convert_expression_to_str(statement.children[-1]),
        ),
    )


def _convert_class_def(statement: Tree, context: Context) -> List[ConvertedLine]:
    return _line(
        statement, context, f"class {statement.children[0].value}:"
    ) + _convert_block(statement.children[1:], context.create_child_context(-1))


def _convert_func_def(statement: Tree, context: Context) -> List[ConvertedLine]:
    # TODO: handle func args
    return _line(
        statement, context, f"def {statement.children[0].children[0].value}():"
    ) + _convert_block(statement.children[1:], context.create_child_context(-1))


def _convert_abstract_func_def(
    statement: Tree, context: Context
) -> List[ConvertedLine]:
    # Abstract functions don't have a body, so we create a function that raises NotImplementedError
    func_name = statement.children[0].children[0].value
    return _line(statement, context, f"def {func_name}():") + _line(
        statement,
        context,
        "    raise NotImplementedError('Abstract method not implemented')",
    )


def _convert_branch_with_expression(
    prefix: str, statement: Tree, context: Context
) -> List[ConvertedLine]:
    return _line(
        statement,
        context,
        "{} {}:".format(prefix, _convert_expression_to_str(statement.children[0])),
    ) + _convert_block(statement.children[1:], context.create_child_context(-1))


def _convert_match_statement(statement: Tree, context: Context) -> List[ConvertedLine]:
    # TODO: proper implementation
    return (
        _line(
            statement,
            context,
            "if {}:".format(_convert_expression_to_str(statement.children[0])),
        )
        + _line(statement, context.create_child_context(-1), "pass")
        + _convert_block(statement.children[1:], context)
    )


def _convert_expression_to_str(_expression: Node) -> str:
    # TODO: handle
    return "1"
