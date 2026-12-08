# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

`gdtoolkit`: Python tools for GDScript (Godot 4). It ships five console scripts (see `pyproject.toml`): `gdparse` (parser), `gdlint` (linter), `gdformat` (formatter), `gd2py` (GDScript→Python-ish conversion) and `gdradon` (cyclomatic complexity, built on `radon`). The `master` branch targets Godot 4. Godot 3 support lives in the 3.x releases.

## Commands

All CI checks run through tox (`.github/workflows/tests.yml` runs plain `tox` on several Python versions and operating systems). Tool versions are pinned in `tox.ini`:

```
pip install -e .                 # dev install (provides gdlint/gdformat/... entry points)
tox                              # py3 tests + lint + format + mypy
tox -e py3                       # pytest -m "not generated"
tox -e lint                      # pylint (pylintrc) + flake8 (max complexity 20)
tox -e format                    # black --check
tox -e mypy                      # mypy with MYPYPATH=stubs (local lark stubs)
```

Running tests directly:

```
pytest -m "not generated"                                    # what CI runs
pytest tests/formatter/test_input_output_pairs.py -k assert  # one formatter pair
pytest tests/linter/test_name_checks.py::test_function_name_ok
```

Code style: black (use the version pinned in `tox.ini`, since other versions format differently). The line length limit is set in `tox.ini`/`pylintrc`. To fix formatting, run that black version on the paths listed in the `format` env.

## Architecture

**Parser (`gdtoolkit/parser/`)**: the base layer that every tool uses. `gdscript.lark` is the Lark grammar for GDScript. `GDScriptIndenter` handles INDENT/DEDENT tokens. `comments.lark` is a separate grammar whose only job is to pull out comments, because the main grammar discards them. `parser.parse(code, gather_metadata=True)` returns a Lark `Tree` with line/column information, and the linter and formatter both need that information. Compiled parsers are pickled to a per-version user cache directory. Tests turn that cache off (an autouse fixture in `tests/conftest.py`). Most new language features start with a grammar change. The rule names in the grammar (`func_def`, `class_def`, `if_stmt`, the `asless_*` variants, …) are matched as strings throughout the linter and formatter.

**Common (`gdtoolkit/common/`)**: `ast.py` wraps the Lark tree in a lightweight AST (`Class`, `Function`, `Statement`, `Annotation`). The class checks in the linter and some of the formatter use it. `utils.py` has helpers for finding tokens and reading line/column positions.

**Linter (`gdtoolkit/linter/`)**: `DEFAULT_CONFIG` in `__init__.py` defines every check name and its default value (naming regexes, limits, `class-definitions-order`). `lint_code()` runs each `*_checks.py` module's `lint(parse_tree, config)` and gathers the `Problem` objects they return. A check runs unless its name is in `config["disable"]`. The `__init__` code then applies inline suppressions, which are the `# gdlint: ignore=`, `# gdlint: disable=` and `# gdlint: enable=` comments. To add a check, add it to `DEFAULT_CONFIG`, implement it in the matching checks module, and add tests.

**Formatter (`gdtoolkit/formatter/`)**: `format_code()` in `formatter.py` builds a `Context` (indent style, max line length, the original source lines, and the comments it gathered) and then calls `format_block` on the top-level statements. Statements are dispatched to `class_statement.py`, `function_statement.py`, `var_statement.py` and the other statement modules. Expressions go through `expression.py`, which first tries to fit the expression on one line (`expression_to_str.py`) and otherwise splits it across lines. The formatter emits `(source_line_no, text)` pairs. Standalone and inline comments are added back in a post-processing pass, keyed on those source line numbers. `safety_checks.py` (`check_formatting_safety`) checks three things: the parse tree is the same after formatting (modulo `LoosenTreeTransformer` normalizations), formatting the output again changes nothing, and no comments are lost. Every formatter test runs these checks. `gdformat` runs them only when `safety_checks: true` is set in `gdformatrc` (the default is `None`, i.e. off) and `--fast` is not passed.

## Tests

- **Formatter**: tests are data-driven from `tests/formatter/input-output-pairs/<name>.in.gd` / `<name>.out.gd`. To add a case, add a pair of files. `EXCEPTIONS` in `test_input_output_pairs.py` lists known-broken cases. Each case also runs the safety checks.
- **Linter**: tests use `simple_ok_check` / `simple_nok_check` from `tests/linter/common.py`. `simple_nok_check` asserts that exactly one problem with the given name is reported on the expected line, and that nothing is reported when that check is disabled.
- **Parser**: tests parse `tests/valid-gd-scripts/` (expected to succeed) and `tests/invalid-gd-scripts/` (expected to fail).
- **Real Godot**: tests marked `godot_check_only` run the scripts through a real Godot (the binary named by `GODOT_SERVER` in `tests/common.py`, run with `--headless --check-only`). They are skipped when that binary is not on PATH. `tests/potential-godot-bugs/` holds scripts that Godot itself handles questionably.
- **Generated**: tests marked `generated` use hypothesis. They are slow and CI excludes them.

## Conventions

- Code comments start with a capital letter and end with a period (`.`).
- Commit messages are short and imperative, and reference the issue: `Fix ..., fixes #NNN`.
- User-visible changes go in `CHANGELOG.md`. Version bumps ("Advance version for 'master'") edit `version` in `pyproject.toml`.
