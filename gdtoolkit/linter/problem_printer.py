import os
import sys
import hashlib
import pathlib
from collections import Counter
from typing import List

from .problem import Problem


def print_problem(problem: Problem, file_path: str) -> None:  # TODO: colors
    print(
        "{}:{}: Error: {} ({})".format(
            file_path,
            problem.line,
            problem.description,
            problem.name,
        ),
        file=sys.stderr,
    )


def problems_to_gitlab_issues(problems: List[Problem], file_path: str) -> List[dict]:
    """Converts problems to GitLab Code Quality issues (Code Climate subset), see:
    https://docs.gitlab.com/ee/ci/testing/code_quality.html#implement-a-custom-tool
    """
    path = _gitlab_path(file_path)
    occurrences: Counter = Counter()
    issues = []
    for problem in problems:
        # Line numbers are left out so that fingerprints survive code shifts.
        key = "{}:{}:{}".format(path, problem.name, problem.description)
        occurrences[key] += 1
        fingerprint = hashlib.md5(
            "{}:{}".format(key, occurrences[key]).encode("utf-8"),
            usedforsecurity=False,
        ).hexdigest()
        issues.append(
            {
                "description": problem.description,
                "check_name": problem.name,
                "fingerprint": fingerprint,
                "severity": "major",
                "location": {"path": path, "lines": {"begin": problem.line}},
            }
        )
    return issues


def _gitlab_path(file_path: str) -> str:
    # GitLab expects POSIX paths relative to the repository root (i.e. cwd).
    path = os.path.normpath(file_path)
    if os.path.isabs(path):
        try:
            relative_path = os.path.relpath(path)
        except ValueError:  # Different drive on Windows.
            relative_path = os.pardir
        if not relative_path.startswith(os.pardir):
            path = relative_path
    return pathlib.PurePath(path).as_posix()
