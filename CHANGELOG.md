# Changelog

## [master]

### Changed
 - Fixed `gdformat -` and `gdparse -` reading stdin using the locale encoding instead of UTF-8, which corrupted non-ASCII characters
 - Fixed `gdparse -p` and `gdparse -v` printing with the locale encoding instead of UTF-8, which failed on characters it cannot represent
 - Fixed `gdformat -` not preserving line endings (LF became CRLF on Windows, CRLF became LF elsewhere)

## [4.8.0] 2026-12-13

### Added
 - Added `unused-variable` linter check
 - Added `--format gitlab` option to `gdlint` for emitting GitLab Code Quality reports
 - Added `# gdformat: off` and `# gdformat: on` comments for disabling formatting (#52)

### Changed
 - Dropped support for Python versions older than 3.11
 - Dropped the unneeded `setuptools` runtime dependency
 - `excluded_directories` now also applies to files passed directly to `gdlint` and `gdformat` (#395)
 - Moved packaging metadata to `pyproject.toml`
 - Fixed formatter crash on bare `return` in lambdas
 - Allowed leading underscore in function variable names (`function-variable-name` linter check)
 - Allowed snake_case names for preloaded function variables, e.g. preloaded scenes (`function-preload-variable-name` linter check) (#418)
 - Fixed race condition when creating the parser cache directory concurrently
 - Fixed parsing of `@abstract` functions ending with a semicolon
 - Fixed parsing of single- and double-quoted strings spanning multiple lines (#365)
 - Fixed parsing of unary plus before calls and other complex expressions, and formatter dropping unary plus (#354)
 - Fixed formatter duplicating comments when using custom indentation (#380)
 - Fixed formatter duplicating comments into split dictionary values (#417, #432)
 - Fixed formatter allowing annotated lines one character over the line length limit (#419)
 - Fixed linter ignoring `static func` in `function-arguments-number`, `max-returns` and `max-public-methods` checks (#425)
 - Fixed `gdformat` converting LF line endings to CRLF on Windows (#414)
 - Fixed `gdradon cc` reporting line numbers of the intermediate Python code instead of GDScript source positions (#421)
 - Fixed formatter moving or duplicating standalone comments placed before closing brackets and in multiline lambda headers (#143)
 - Fixed `mixed-tabs-and-spaces` linter check reporting lines inside multiline strings (#276)
 - Fixed `# gdlint: disable=` having no effect after the first `# gdlint: enable=` of the same check (#416)

## [4.5.0] 2025-10-09

### Added
 - Added support for @abstract functions
 - Added support for variadic functions

### Changed
 - Fixed formatting of `@warning_ignore_start` and `@warning_ignore_restore`
 - Fixed formatting of `shadowed_variable*` ignore annotations
 - Fixed formatting of `@warning_ignore` annotations in functions
 - Fixed linter bug involving get/set functions

## [4.3.4] 2025-06-29

### Changed
 - Fixed linter problem reports when global scope is used
 - Fixed formatting of certain `@warning_ignore` annotations

## [4.3.3] 2024-11-02

### Changed
 - Fixed false-positive `expression-not-assigned` linter check on lambdas
 - Fixed erroneous DedentError raised in case of inline lambdas

## [4.3.2] 2024-10-20

### Added
 - Added support for multi-statement lambdas (#191)
 - Added support for typed dictionaries (#322)

### Changed
 - Removed `private-method-call` linter check due to false positives when calling `super._foo()`
 - Fixed support for `get_node` syntax to accommodate for `$/(...)`
 - Fixed `gd2py` and `gdradon` to support latest GDScript
 - Changed formatting of some uni-statement lambdas
 - Changed formatting of multi-statement, inline lambdas
 - Changed formatting of dot-chains containing a lambda(s)
 - Changed linter check `class-definitions-order` in a way that static class variables are recommended to be placed just after constants

## [4.3.1] 2024-08-24

### Added
 - Added support for `is not` type test

## [4.3.0] 2024-08-18

### Added
 - Added `gdformatrc` configuration file to `gdformat`
 - Added support for Allman-style enum definitions to parser
 - Added support for string-based unique node names
 - Added support for properties in `gd2py`
 - Added support for `get():` property syntax
 - Added support for multiline arrays and dictionaries in `match` statement branches
 - Added support for guarded `match` branches

### Changed
 - Fixed support for `breakpoint` statement in formatter
 - Fixed nested unique name (`%`)

## [4.2.2] 2023-12-11

### Changed
 - Fixed support for r-strings

## [4.2.1] 2023-12-10

### Added
 - Added support for multiline patterns within `match` statement branches
 - Added support for r-strings

## [4.2.0] 2023-11-30

### Added
 - Added support for `breakpoint` statement
 - Added support for function-level annotations
 - Added support for typed `for` loop iterator (#241)
 - Added the `--use-spaces=<int>` option to `gdformat` so that space-based indentations can be used instead of tab-based ones

### Changed
 - Fixed `max-public-methods` linter check disabling (#222)
 - Default regex for names of constants now allows underscore as a prefix to denote private constants (#223)
 - Fixed parsing of files without newline at the end of file ending with comment (#237)
 - Fixed linter support for docstrings (#233)
 - Fixed linter support for trailing comma in function's args list (#206)
 - Fixed linter support for static variables and classnames bundled with `extends` (#242)
 - Enforced function statement annotations to be formatted to separate lines (#252)

## [4.1.0] 2023-07-06

### Added
 - Added support for `not in` operator
 - Added support for `static` class variables

### Changed
 - Improved exceptions formatting

## [4.0.1] 2023-04-22

### Added
 - Added support for user-defined types in type hints
 - Added support for annotations with empty argument list (e.g. `@onready()`)
 - Added support for power operator `**`

### Changed
 - Fixed `max-returns` check's message
 - Fixed formatting of `static` functions

## [4.0.0] 2023-03-01

### Added
 - Added new GDScript `2.0` constructs to the core testcases
 - Added support for `await`
 - Added support for typed arrays
 - Added support for annotations
 - Added support for unique node names
 - Added support for property etters
 - Added support for inline-lambdas
 - Added support for func-level constants
 - Added support for typed signal arguments

### Changed
 - Removed support for legacy (Godot `3.x`) GDScript from core testcases
 - Updated `lark` dependency to the latest release - `1.1.5`
 - Improved `subscr_expr`/`getattr`/`getattr_call` chains formatting

## [3.4.0] 2022-04-21

### Added
 - Added `no-elif-return` linter check
 - Added `no-else-return` linter check
 - Added `gd2py` (GDScript-to-python) converter tool
 - Added `gdradon` code metrics tool

### Changed
 - Worked around a lark error impacting pretty print in frontends
 - Fixed lack of trailing comma handler in some corner cases
 - Fixed lack of support for plus prefixed expressions
 - Fixed lack of support for `Vector2/3()` in `match` patterns
 - Fixed formatter's corner case in `func()`

## [3.3.1] 2021-09-15

### Added
 - Added support for `export onready var` statement on `class` level
 - Added support for `mastersync` and `puppetsync` functions
 - Added support for standalone comments in expressions (except for few corner-cases)
 - Added `--diff` option to `gdformat` which acts the same as `--check`, but with additional difference printing
 - Added support for single line pattern formatting (forced for now)
 - Added `--fast` option to `gdformat` to skip safety checks (thus being faster)

### Changed
 - Fixed exception handling in `gdparse`, `gdlint`, and `gdformat`
 - Fixed adding newlines around non-standard functions like `static func`, `master func` etc.
 - Fixed if-stmt-related corner case where formatting dropped a colon
 - Changed formatter to keep going despite failures

## [3.3.0] 2021-08-31

### Added
 - Added support for `pass` statement on `class` level
 - Added a possibility to disable linter checks in range from e.g. `# gdlint: disable=function-name` to `# gdlint: enable=function-name`
 - Added support for `puppet var`
 - Added string formatting according to `GDScript style guide` (`'x'` -> `"x"`, `'"'` -> `'"'`, `"'"` -> `"'"`, `'"\''` -> `"\"'"`)
 - Added linter option `tab-characters` that allows treating tabs as multiple characters while calculating line length

### Changed
 - Fixed comment persistence check
 - Improved comments handling
 - Improved utf-8 support
 - Fixed type cast (e.g. `1 as String`) to always be in one line (this is forced by Godot's bug)

## [3.2.8] 2020-09-15

### Added
 - Added support for legacy (godot `3.1`) parentheses-less `assert` (e.g. `assert 1 == 1`)
 - Added support for recursive file finding in `gdlint` (e.g. `gdlint dir1/ dir2/`)
 - Added pre-commit hooks which can be consumed by `pre-commit` project
 - Added a possibility to ignore linter checks in place (e.g. `# gdlint: ignore=function-name` inline or in the line before)
 - Added support for underscored numeric literals such as `1_000_000`, `1_000.000`, and `0xff_99_00`

### Changed
 - Introduced a workaround for Godot's `preload` bug
 - Improved formatter to remove trailing whitespaces also from comments
 - Added missing `class_name (...) extends (...)` statement support in grammar and formatter
 - Fixed false positive `TreeInvariantViolation` for `neg_expr`
 - `var x = load('some.tres')` is allowed since it may be custom resource instance loading

## [3.2.7] 2020-05-08

### Changed
 - Added missing expression operators (`^=`, `>>=`, and `<<=`)

## [3.2.6] 2020-04-05

### Changed
 - Improved comment parsing time by a tiny chunk
 - Improved formatting time due to loosen grammar removal
 - Improved formatting time due to grammar caching
 - Improved formatting time due to parse tree reuse in safety checks
 - Fixed bug in grammar causing func suite to consume statements from outer scope
 - Enum doesn't add trailing comma unless it was in place from the very beginning
 - Level-0 standalone comments are not indented anymore

## [3.2.5] 2020-02-09

### Changed
 - Formatting strings with hash inside
 - Fixed getattr call formatting bug
 - Fixed 'extends' formatting bug

## [3.2.4] 2020-02-06

### Changed
 - Fixed parent block comments in if-elif-else
 - Fixed parentheses handling in formatter
 - Improved formatter's dedent lookup
 - Fixed 'extends' bug in grammar
 - Fixed grammar - types allow dots now

## [3.2.3] 2020-02-04

### Changed
 - Type inference in grammar
 - Improved linter exec user experience
 - Fixed linter hanging on config file not present

## [3.2.2] 2020-02-03

### Changed
 - Missing grammar file added

## [3.2.1] 2020-02-02

### Changed
 - Package metadata

## [3.2.0] 2020-02-02

### Added
 - Grammar
 - Parser (`gdparse`)
 - Linter (`gdlint`) with some basic checks
 - Formatter (`gdformat`) which should work for most of real-life scenarios
