from gdtoolkit.gd2py import convert_code_with_line_mapping


def _mapping_of(gdscript_code):
    python_code, line_mapping = convert_code_with_line_mapping(gdscript_code)
    python_lines = python_code.splitlines()
    assert len(python_lines) == len(line_mapping)
    return [
        (python_line.strip(), (position.line, position.column))
        for python_line, position in zip(python_lines, line_mapping)
    ]


def test_empty_code_has_empty_mapping():
    assert convert_code_with_line_mapping("") == ("", [])


def test_lines_skipped_in_conversion_are_accounted_for():
    code = """extends Node

# Comment.
@export var name = "World"


func _ready():
    print("Hello, %s!" % name)
"""
    assert _mapping_of(code) == [
        ("pass", (1, 0)),
        ("name = 1", (4, 8)),
        ("def _ready():", (7, 0)),
        ("1", (8, 4)),
    ]


def test_static_func_is_mapped_to_static_keyword():
    code = """static func foo():
	pass
"""
    assert _mapping_of(code) == [
        ("def foo():", (1, 0)),
        ("pass", (2, 1)),
    ]


def test_multiline_func_header_is_mapped_to_its_first_line():
    code = """func foo(
	a,
	b
):
	pass
"""
    assert _mapping_of(code) == [
        ("def foo():", (1, 0)),
        ("pass", (5, 1)),
    ]


def test_abstract_func_lines_are_mapped_to_func_line():
    code = """@abstract
class_name Foo

@abstract
func foo()
"""
    assert _mapping_of(code)[-2:] == [
        ("def foo():", (5, 0)),
        ("raise NotImplementedError('Abstract method not implemented')", (5, 0)),
    ]


def test_nested_statements_are_mapped_to_their_source_positions():
    code = """class Inner:
	func foo(x):
		if x:
			pass
		elif x:
			pass
		else:
			pass
		for i in range(3):
			while x: break
		match x:
			1:
				pass
			_ when x:
				pass
"""
    assert _mapping_of(code) == [
        ("class Inner:", (1, 0)),
        ("def foo():", (2, 1)),
        ("if 1:", (3, 2)),
        ("pass", (4, 3)),
        ("elif 1:", (5, 2)),
        ("pass", (6, 3)),
        ("else:", (7, 2)),
        ("pass", (8, 3)),
        ("for i in 1:", (9, 2)),
        ("while 1:", (10, 3)),
        ("break", (10, 12)),
        ("if 1:", (11, 2)),
        ("pass", (11, 2)),
        ("elif 1:", (12, 3)),
        ("pass", (13, 4)),
        ("elif 1:", (14, 3)),
        ("1", (14, 10)),
        ("pass", (15, 4)),
    ]
