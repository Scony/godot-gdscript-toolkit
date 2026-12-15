from collections import Counter
from types import MappingProxyType
from typing import Dict, List, Set

from lark import Tree, Token

from ..common.utils import find_name_token_among_children, get_line, get_column
from ..formatter.expression_utils import remove_outer_parentheses, is_trailing_comma

from .problem import Problem


def lint(parse_tree: Tree, config: MappingProxyType) -> List[Problem]:
    disable = config["disable"]
    checks_to_run_w_tree = [
        (
            "unnecessary-pass",
            _unnecessary_pass_check,
        ),
        (
            "expression-not-assigned",
            _expression_not_assigned_check,
        ),
        (
            "duplicated-load",
            _duplicated_load_check,
        ),
        (
            "unused-argument",
            _unused_argument_check,
        ),
        (
            "unused-variable",
            _unused_variable_check,
        ),
        (
            "comparison-with-itself",
            _comparison_with_itself_check,
        ),
    ]
    problem_clusters = (
        x[1](parse_tree) if x[0] not in disable else [] for x in checks_to_run_w_tree
    )
    problems = [problem for cluster in problem_clusters for problem in cluster]
    return problems


def _unnecessary_pass_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    for node in parse_tree.iter_subtrees():
        if isinstance(node, Tree):
            pass_stmts = _find_stmts_among_children(tree=node, suffix="pass_stmt")
            all_stmts = _find_stmts_among_children(tree=node, suffix="_stmt")
            if len(pass_stmts) < len(all_stmts):
                for pass_stmt in pass_stmts:
                    problems.append(
                        Problem(
                            name="unnecessary-pass",
                            description='"pass" statement not necessary',
                            line=get_line(pass_stmt),
                            column=get_column(pass_stmt),
                        )
                    )
    return problems


def _expression_not_assigned_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    for expr_stmt in parse_tree.find_data("expr_stmt"):
        expr = expr_stmt.children[0]
        actual_expression = remove_outer_parentheses(expr.children[0])
        if not isinstance(actual_expression, Tree) or actual_expression.data not in [
            "assnmnt_expr",
            "await_expr",
            "standalone_call",
            "getattr_call",
            "string",
            "lambda",
        ]:
            problems.append(
                Problem(
                    name="expression-not-assigned",
                    description=(
                        "expression is not asigned, and hence it can be removed"
                    ),
                    line=get_line(actual_expression),
                    column=get_column(actual_expression),
                )
            )
    return problems


def _duplicated_load_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    loaded_strings: Set[str] = set()
    for call in sorted(
        parse_tree.find_data("standalone_call"), key=lambda rule: rule.meta.line
    ):
        name_token = call.children[0]
        callee_name = name_token.value
        if (
            callee_name in ["load", "preload"]
            and len(call.children) > 1
            and isinstance(call.children[1], Tree)
            and call.children[1].data == "string"
        ):
            string_rule = call.children[1]
            loaded_string = string_rule.children[0].value
            if loaded_string in loaded_strings:
                problems.append(
                    Problem(
                        name="duplicated-load",
                        description="duplicated loading of {}".format(loaded_string),
                        line=get_line(string_rule),
                        column=get_column(string_rule),
                    )
                )
            else:
                loaded_strings.add(loaded_string)
    return problems


# pylint: disable=too-many-locals
def _unused_argument_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    for func_def in parse_tree.find_data("func_def"):
        func_header = func_def.children[0]
        if (
            len(func_header.children) > 1
            and isinstance(func_header.children[1], Tree)
            and func_header.children[1].data == "func_args"
        ):
            argument_definitions = {}  # type: Dict[str, int]
            argument_tokens = {}
            func_args = func_header.children[1]
            for func_arg in [r for r in func_args.children if not is_trailing_comma(r)]:
                arg_name_token = find_name_token_among_children(
                    func_arg
                    if func_arg.data != "func_arg_variadic"
                    else func_arg.children[0]
                )
                arg_name = arg_name_token.value  # type: ignore
                argument_definitions[arg_name] = (
                    argument_definitions.get(arg_name, 0) + 1
                )
                argument_tokens[arg_name] = arg_name_token
            name_occurrences = _count_name_occurrences(func_def)
            for argument, argument_definitions_number in argument_definitions.items():
                if argument_definitions_number == name_occurrences[
                    argument
                ] and not argument.startswith("_"):
                    problems.append(
                        Problem(
                            name="unused-argument",
                            description="unused function argument '{}'".format(
                                argument
                            ),
                            line=get_line(argument_tokens[argument]),  # type: ignore
                            column=get_column(argument_tokens[argument]),  # type: ignore
                        )
                    )
    return problems


def _unused_variable_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    for scope in parse_tree.iter_subtrees():
        if scope.data not in _VARIABLE_SCOPES:
            continue
        variable_tokens = [
            find_name_token_among_children(func_var_stmt.children[0])
            for func_var_stmt in _find_func_var_stmts_in_scope(scope)
        ]
        name_occurrences = _count_name_occurrences(scope)
        variable_definitions = {}  # type: Dict[str, int]
        for token in variable_tokens:
            variable_definitions[token.value] = (  # type: ignore
                variable_definitions.get(token.value, 0) + 1  # type: ignore
            )
        for token in variable_tokens:
            name = token.value  # type: ignore
            if name.startswith("_"):
                continue
            if variable_definitions[name] == name_occurrences[name]:
                problems.append(
                    Problem(
                        name="unused-variable",
                        description="unused variable '{}'".format(name),
                        line=get_line(token),  # type: ignore
                        column=get_column(token),  # type: ignore
                    )
                )
    return problems


def _count_name_occurrences(scope: Tree) -> Counter[str]:
    return Counter(
        child.value
        for node in scope.iter_subtrees()
        for index, child in enumerate(node.children)
        if isinstance(child, Token)
        and (
            child.type == "NAME"
            or (child.type in ("GET", "SET") and _is_get_or_set_reference(node, index))
        )
    )


def _is_get_or_set_reference(parent: Tree, index: int) -> bool:
    # In a member access, only the receiver can refer to a local name.
    if parent.data == "getattr":
        return index == 0
    # The first token in these rules is the accessor keyword or built-in call.
    return index != 0 or parent.data not in (
        "property_custom_setter",
        "property_custom_getter",
        "property_delegate_set",
        "property_delegate_get",
        "standalone_call",
    )


_VARIABLE_SCOPES = [
    "func_def",
    "lambda",
    "property_custom_setter",
    "property_custom_getter",
]


def _find_func_var_stmts_in_scope(scope: Tree) -> List[Tree]:
    # Variables declared in nested scopes (e.g. lambdas) are not included.
    func_var_stmts = []
    to_visit = list(scope.children)
    while len(to_visit) > 0:
        node = to_visit.pop()
        if not isinstance(node, Tree) or node.data in _VARIABLE_SCOPES:
            continue
        if node.data == "func_var_stmt":
            func_var_stmts.append(node)
        to_visit += node.children
    return func_var_stmts


def _comparison_with_itself_check(parse_tree: Tree) -> List[Problem]:
    problems = []
    for comparison in parse_tree.find_data("comparison"):
        assert len(comparison.children) == 3
        if comparison.children[0] == comparison.children[2]:
            problems.append(
                Problem(
                    name="comparison-with-itself",
                    description="Redundant comparison",
                    line=get_line(comparison),
                    column=get_column(comparison),
                )
            )
    return problems


def _find_stmts_among_children(tree: Tree, suffix: str) -> List[Tree]:
    stmts = []
    for child in tree.children:
        if isinstance(child, Tree):
            name = child.data
            if name.endswith(suffix):
                stmts.append(child)
    return stmts
