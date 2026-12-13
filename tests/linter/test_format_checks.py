import pytest

from gdtoolkit.linter import lint_code, DEFAULT_CONFIG

from .common import simple_ok_check, simple_nok_check


def test_max_file_lines_ok():
    code = "\n".join(["pass"] * 1000)
    simple_ok_check(code)


def test_max_file_lines_nok():
    code = "\n".join(["pass"] * 1001)
    simple_nok_check(code, "max-file-lines", 1001)


# fmt: off
@pytest.mark.parametrize('code', [
"""
#xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
""",
"""
func foo():
	if true:
		if true:
			var _x = 1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1
""",
])
def test_max_line_length_ok(code):
    simple_ok_check(code)


# pylint: disable=line-too-long
@pytest.mark.parametrize('code', [
"""
#xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
""",
])
def test_max_line_length_nok(code):
    simple_nok_check(code, 'max-line-length')


@pytest.mark.parametrize('code', [
"""
func foo():
	if true:
		if true:
			var _x = 1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1+1
""",
])
def test_max_line_length_w_tabs_as_8_nok(code):
    config = DEFAULT_CONFIG.copy()
    config.update({"tab-characters": 8})
    outcome = lint_code(code, config)
    assert len(outcome) == 1
    assert outcome[0].name == 'max-line-length'
    assert outcome[0].line == 5



@pytest.mark.parametrize('code', [
"""
func foo():
    var _x


""",
"""
func foo():
    pass
""",
"""
func foo():
	x.bar()
""",
])
def test_trailing_ws_ok(code):
    simple_ok_check(code)


# pylint: disable=trailing-whitespace
@pytest.mark.parametrize('code', [
"""func foo():
    pass 
""",
"""func foo():
    pass   
""",
"""func foo():
    pass	
""",
"""func foo():
    pass 	  
""",
])
def test_trailing_ws_nok(code):
    simple_nok_check(code, 'trailing-whitespace')


@pytest.mark.parametrize('code', [
"""
func foo():
    pass
""",
"""
func foo():
	pass
""",
"""
var test := \"\"\"
	Hello World
	  this is a message
	\"\"\"
""",
"""
func foo():
	print(r\'\'\'
	  a
    	b\'\'\')
""",
"""
func foo():
	print("
	  a
    	b")
""",
])
def test_mixed_tabs_and_spaces_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""
class X:
    func foo():
    	pass
""",
"""
class X:
	func foo():
	    pass
""",
])
def test_mixed_tabs_and_spaces_nok(code):
    simple_nok_check(code, 'mixed-tabs-and-spaces', line=4)


def test_trailing_ws_option_ignores_only_blank_lines():
    code = "func foo():\n\tprint(1)\n\t\n\tprint(2) \n"
    config = DEFAULT_CONFIG.copy()
    config["trailing-whitespace"] = "ignore-blank-lines"

    def reports(settings):
        return [
            problem.line
            for problem in lint_code(code, settings)
            if problem.name == "trailing-whitespace"
        ]

    assert reports(DEFAULT_CONFIG) == [3, 4]
    assert reports(config) == [4]
