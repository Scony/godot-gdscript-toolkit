import re

import pytest
import hypothesis.extra.lark
from hypothesis import settings, given, HealthCheck, strategies as st
from lark import Lark

from gdtoolkit.parser import parser
from gdtoolkit.formatter import format_code, check_formatting_safety

MAX_LINE_LENGTH = 100

with open("gdtoolkit/parser/gdscript.lark", "r", encoding="utf-8") as handle:
    gdscript_grammar = handle.read()
    simplified_gdscript_grammar = gdscript_grammar.replace(".2", "")
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        '["+"] atom',
        '["+"] " " atom " "',
    )
    # Hypothesis does not support the \p syntax.
    simplified_gdscript_grammar = re.sub(
        r"NAME:.*$",
        r"%import common.CNAME -> NAME",
        simplified_gdscript_grammar,
        flags=re.MULTILINE,
    )
    print(simplified_gdscript_grammar)
    for keyword in [
        "as",
        "not",
        "await",
        "and",
        "else",
        "if",
        "or",
        "in",
        "is",
        "is not",
    ]:
        simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
            f'"{keyword}"', f'" {keyword} "'
        )
    # Whitespaces are not ignored, so type hints need to be surrounded by them.
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        "TYPE_HINT:", "XTYPE_HINT:"
    )
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        "%ignore WS_INLINE", 'TYPE_HINT: " " XTYPE_HINT " "'
    )
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        "%ignore COMMENT", ""
    )
    # Formatter drops trailing commas in calls in some contexts (on purpose).
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        '_call_arglist: "(" [type_cast ("," type_cast)* [trailing_comma]] ")"',
        '_call_arglist: "(" [type_cast ("," type_cast)*] ")"',
    )
    # Lambdas require indentation which cannot be generated reliably.
    simplified_gdscript_grammar = simplified_gdscript_grammar.replace(
        "     | lambda\n", ""
    )
    gdscript_lark = Lark(simplified_gdscript_grammar, regex=True)


# Indenter tokens are only declared in the grammar, so must be provided.
expression_strategy = hypothesis.extra.lark.from_lark(
    gdscript_lark,
    start="expr",
    explicit={"_INDENT": st.just(""), "_DEDENT": st.just("")},
)


def format_and_check_safety(input_code):
    formatted_code = format_code(input_code, max_line_length=MAX_LINE_LENGTH)
    check_formatting_safety(input_code, formatted_code, MAX_LINE_LENGTH)


@pytest.mark.generated
@settings(
    deadline=None,
    suppress_health_check=(HealthCheck.filter_too_much, HealthCheck.too_slow),
    max_examples=500,
)
@given(expression_strategy)  # type: ignore
def test_expression_parsing(expression):
    print(expression)
    gdscript_code = "func foo():{}\n".format(expression)
    parser.parse(gdscript_code)  # Just checking if not throwing.


@pytest.mark.generated
@settings(
    deadline=None,
    suppress_health_check=(HealthCheck.filter_too_much, HealthCheck.too_slow),
    max_examples=500,
)
@given(expression_strategy)  # type: ignore
def test_expression_formatting(expression):
    print(expression)
    gdscript_code = "func foo():{}\n".format(expression)
    format_and_check_safety(gdscript_code)
