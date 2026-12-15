import pytest

from .common import simple_ok_check, simple_nok_check


# fmt: off
@pytest.mark.parametrize('code', [
"""
func foo():
    var x
    x = 1
""",
"""
func foo():
    bar()
""",
"""
func foo():
    x.bar()
""",
"""
func foo():
    for x in [1]: break
""",
"""
func foo():
    for x in [1]: continue
""",
"""
func foo():
    '''docstr'''
""",
"""
func foo():
    await get_tree().create_timer(2.0).timeout
""",
"""
func foo():
    ('''docstr''')
""",
"""
func foo():
    breakpoint
""",
])
def test_expression_not_assigned_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""func foo():
    1 + 1
""",
"""func foo():
    true
""",
"""func foo():
    (true)
""",
])
def test_expression_not_assigned_nok(code):
    simple_nok_check(code, 'expression-not-assigned')


@pytest.mark.parametrize('code', [
"""
func foo():
    pass
""",
"""
func foo():
    var x = true
    if x:
        pass
""",
])
def test_unnecessary_pass_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""func foo():
    pass
    1 + 1
""",
"""func foo():
    if x: pass; 1+1
""",
])
def test_unnecessary_pass_nok(code):
    simple_nok_check(code, 'unnecessary-pass', disable=['expression-not-assigned'])


@pytest.mark.parametrize('code', [
"""
const B = preload('b')
var A = load('a')
func foo():
    var X = load('c')
    var Y = preload('d')
    print(X, Y)
""",
])
def test_duplicated_load_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""
const B = preload('b')
var A = load('a')
func foo():
    var X = load('a')
    print(X)
""",
"""
const B = preload('b')
var A = load('a')
func foo():
    var X = preload('a')
    print(X)
""",
])
def test_duplicated_load_nok(code):
    simple_nok_check(code, 'duplicated-load', line=5)


@pytest.mark.parametrize('code', [
"""
func foo(x):
    print(x)
""",
"""
func foo(get, set):
    return [get.value, set]
""",
"""
func foo(_x):
    pass
""",
])
def test_unused_argument_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""
func foo(x):
    pass
""",
"""
func foo(get):
    print(self.get("name"), get("name"))
""",
])
def test_unused_argument_nok(code):
    simple_nok_check(code, 'unused-argument')


@pytest.mark.parametrize('code', [
"""
func foo():
    var x = 1
    print(x)
""",
"""
func foo():
    var set := [1, 2]
    for item in set:
        print(item)
""",
"""
func foo():
    var x
    x = 1
""",
"""
func foo():
    var x: int = 1
    return x
""",
"""
func foo():
    var x := 1
    var f = func(): return x
    return f
""",
"""
func foo():
    var f = func():
        var y = 1
        return y
    return f
""",
"""
var x:
    get:
        var y = 1
        return y
""",
"""
func foo():
    if true:
        var x = 1
    var x = 2
    print(x)
""",
])
def test_unused_variable_ok(code):
    simple_ok_check(code)


def test_unused_variable_with_underscore_ok():
    code = """
func foo():
    var _x = 1
"""
    simple_ok_check(code)


@pytest.mark.parametrize('code,line', [
("""
func foo():
    var x
""", 3),
("""
func foo():
    var x = 1
""", 3),
("""
func foo():
    var x: int = 1
""", 3),
("""
func foo():
    var x := 1
""", 3),
("""
func foo():
    var x: int
""", 3),
("""
static func foo():
    var x = 1
""", 3),
("""
func foo():
    if true:
        var x = 1
    return 0
""", 4),
("""
func foo():
    var f = func():
        var y = 1
    return f
""", 4),
("""
var f = func():
    var y = 1
""", 3),
("""
var x:
    get:
        var y = 1
        return 0
""", 4),
("""
var x:
    set(value):
        var y = value
""", 4),
("""
var x:
    set(value):
        var set = value
""", 4),
])
def test_unused_variable_nok(code, line):
    simple_nok_check(code, 'unused-variable', line=line)


@pytest.mark.parametrize('code', [
"""
func foo():
    var x = 1
    if 1 == x:  # TODO: try handling such cases in the future
        return 1
    return 0
""",
])
def test_comparison_with_itself_ok(code):
    simple_ok_check(code)


@pytest.mark.parametrize('code', [
"""func foo():
    if 1 == 1:
        return 1
    return 0
""",
"""func foo(x):
    if x == x:
        return 1
    return 0
""",
"""func foo():
    if "a" == "a":
        return 1
    return 0
""",
"""func foo():
    if (x + 1) == (x + 1):
        return 1
    return 0
""",
])
def test_comparison_with_itself_nok(code):
    simple_nok_check(code, 'comparison-with-itself')
