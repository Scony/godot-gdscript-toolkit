from gdtoolkit.parser import parser
from gdtoolkit.common.ast import AbstractSyntaxTree


def test_toplevel():
    code = """func foo():
    pass
    """
    parse_tree = parser.parse(code, gather_metadata=True)
    ast = AbstractSyntaxTree(parse_tree)
    assert len(ast.all_functions) == 1
    function = ast.all_functions[0]
    assert function.name == "foo"
    assert len(function.all_sub_statements) == 1


def test_all_sub_statements_of_function():
    code = """func foo():
    pass
    if true:
        pass
        if true:
            return
        elif true:
            return
        else:
            return
    while true:
        if true:
            return
    for f in range(10):
        if true:
            return
    var x
    match(x):
        1:
            pass
    """
    parse_tree = parser.parse(code, gather_metadata=True)
    ast = AbstractSyntaxTree(parse_tree)
    assert len(ast.all_functions) == 1
    function = ast.all_functions[0]
    assert len(function.all_sub_statements) == 16
    assert function.all_sub_statements[0].kind == 'pass_stmt'
    assert function.all_sub_statements[1].kind == 'if_stmt'
    assert function.all_sub_statements[2].kind == 'pass_stmt'
    assert function.all_sub_statements[3].kind == 'if_stmt'
    assert function.all_sub_statements[4].kind == 'return_stmt'
    assert function.all_sub_statements[5].kind == 'return_stmt'
    assert function.all_sub_statements[6].kind == 'return_stmt'
    assert function.all_sub_statements[7].kind == 'while_stmt'
    assert function.all_sub_statements[8].kind == 'if_stmt'
    assert function.all_sub_statements[9].kind == 'return_stmt'
    assert function.all_sub_statements[10].kind == 'for_stmt'
    assert function.all_sub_statements[11].kind == 'if_stmt'
    assert function.all_sub_statements[12].kind == 'return_stmt'
    assert function.all_sub_statements[13].kind == 'func_var_stmt'
    assert function.all_sub_statements[14].kind == 'match_stmt'
    assert function.all_sub_statements[15].kind == 'pass_stmt'


def test_static_func_in_ast():
    code = """@warning_ignore("unused_parameter")
static func alpha(a: int, b = 1, ...rest) -> int:
    if a > 0:
        return a
    return b


static func inline_fn(): return 1


class Inner:
    static func beta(x):
        return x
"""
    parse_tree = parser.parse(code, gather_metadata=True)
    ast = AbstractSyntaxTree(parse_tree)
    assert [f.name for f in ast.root_class.functions] == ["alpha", "inline_fn"]
    assert [f.name for f in ast.all_functions] == ["alpha", "inline_fn", "beta"]

    static_func = ast.root_class.functions[0]
    assert static_func.kind == "static_func_def"
    assert [p.name for p in static_func.parameters] == ["a", "b", "rest"]
    assert [p.variadic for p in static_func.parameters] == [False, False, True]
    assert static_func.lark_node.meta.line == 2
    assert static_func.lark_node.meta.column == 1
    assert [s.kind for s in static_func.sub_statements] == ["if_stmt", "return_stmt"]
    assert [s.kind for s in static_func.all_sub_statements] == [
        "if_stmt",
        "return_stmt",
        "return_stmt",
    ]
    assert [s.kind for s in ast.root_class.statements[0].sub_statements] == [
        "if_stmt",
        "return_stmt",
    ]

    inline_static_func = ast.root_class.functions[1]
    assert inline_static_func.kind == "static_func_def"
    assert [s.kind for s in inline_static_func.all_sub_statements] == ["return_stmt"]

    inner = ast.root_class.sub_classes[0]
    assert [f.name for f in inner.functions] == ["beta"]
    inner_static_func = inner.functions[0]
    assert inner_static_func.kind == "static_func_def"
    assert [p.name for p in inner_static_func.parameters] == ["x"]
    assert [s.kind for s in inner_static_func.all_sub_statements] == ["return_stmt"]
