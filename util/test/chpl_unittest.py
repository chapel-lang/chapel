#!/usr/bin/env python3

from __future__ import annotations

import os
import shlex
import shutil
import subprocess
import sys
import time
import traceback
import unittest
from contextlib import ExitStack
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Mapping, Optional, Sequence, Union

import sub_test

CHPL_TEST_TIMEOUT = int(os.getenv("CHPL_TEST_TIMEOUT", "300"))


@dataclass
class Context:
    compiler: Path
    chpl_home: Path
    test_dir: Path
    local_dir: str
    module: str
    _chplenv: Optional[Dict[str, str]] = field(default=None, repr=False)

    @property
    def chplenv(self) -> Dict[str, str]:
        if self._chplenv is None:
            self._chplenv = sub_test.get_chplenv()
        return self._chplenv


ctx: Optional[Context] = None
_cleanups: List[Callable[[], None]] = []


def _create_context(compiler: Optional[str]) -> Context:
    chpl_home = os.environ.get("CHPL_HOME")
    if chpl_home:
        home = Path(chpl_home).resolve()
    elif compiler:
        home = Path(
            sub_test.get_chpl_home(sub_test.get_chpl_base(compiler))
        ).resolve()
    else:
        raise RuntimeError(
            "CHPL_HOME must be set when running unittest modules"
        )

    if compiler is None:
        subdir_script = home / "util" / "chplenv" / "chpl_bin_subdir.py"
        subdir = subprocess.check_output(
            [sys.executable, str(subdir_script), "--host"],
            encoding="utf-8",
            stderr=subprocess.STDOUT,
        ).strip()
        compiler = str(home / "bin" / subdir / "chpl")

    test_root = sub_test.get_test_dir(str(home))
    test_dir = Path.cwd().resolve()
    local_dir = sub_test.get_local_dir(test_root)
    sub_test.utildir = os.environ.get("CHPL_TEST_UTIL_DIR", str(home / "util"))
    return Context(
        compiler=Path(compiler),
        chpl_home=home,
        test_dir=test_dir,
        local_dir=local_dir,
        module=Path(sys.argv[0]).stem,
    )


def _require_context() -> Context:
    if ctx is None:
        raise RuntimeError("chpl_unittest.main() must be called first")
    return ctx


def run(
    cmd: Union[str, Sequence[Union[str, os.PathLike]]],
    *,
    env: Optional[Mapping[str, Optional[str]]] = None,
    cwd: Optional[Union[str, os.PathLike]] = None,
    check: bool = True,
    timeout: Optional[int] = CHPL_TEST_TIMEOUT,
) -> str:
    """Run a command, replacing the inherited environment when env is supplied."""
    args = (
        shlex.split(cmd) if isinstance(cmd, str) else [str(arg) for arg in cmd]
    )
    process_env = (
        None
        if env is None
        else {name: value for name, value in env.items() if value is not None}
    )
    completed = subprocess.run(
        args,
        cwd=cwd,
        env=process_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=timeout,
        check=False,
    )
    if check and completed.returncode:
        raise subprocess.CalledProcessError(
            completed.returncode, args, output=completed.stdout
        )
    return completed.stdout


def add_cleanup(fn: Callable[[], None]) -> None:
    _require_context()
    _cleanups.append(fn)


def _remove(path: Path) -> None:
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def compile(
    src: Union[str, os.PathLike],
    *opts: str,
    library: bool = False,
    output: Optional[Union[str, os.PathLike]] = None,
) -> str:
    context = _require_context()
    source = Path(src)
    command = [str(context.compiler), str(source)]
    if library:
        command.append("--library")
    command.extend(opts)
    if output is not None:
        command.extend(["-o", str(output)])

    executable = Path(output) if output is not None else source.with_suffix("")
    outputs = [executable]
    if library:
        outputs.append(context.test_dir / "lib")
    else:
        outputs.append(Path(str(executable) + "_real"))
    for path in outputs:
        add_cleanup(lambda path=path: _remove(path))
    return run(command, cwd=context.test_dir)


def make(*targets: str) -> str:
    context = _require_context()
    env = sub_test.get_process_env({"CHPL_COMPILER": str(context.compiler)})

    def clean():
        run(["make", "clean"], env=env, cwd=context.test_dir)

    add_cleanup(clean)
    return run(["make"] + list(targets), env=env, cwd=context.test_dir)


def compileline(flag: str) -> str:
    context = _require_context()
    command = context.chpl_home / "util" / "config" / "compileline"
    return run([str(command), flag], cwd=context.test_dir)


def skip_if(cond: bool, reason: str) -> None:
    if cond:
        raise unittest.SkipTest(reason)


def skip_unless_chplenv(**requirements: Sequence[str]) -> None:
    values = _require_context().chplenv
    for name, allowed in requirements.items():
        actual = values.get(name)
        if actual not in allowed:
            expected = ", ".join(allowed)
            raise unittest.SkipTest(
                "{}={} (requires one of: {})".format(name, actual, expected)
            )


class ChapelTestCase(unittest.TestCase):
    env_set: Dict[str, str] = {}
    env_unset: Sequence[str] = ()
    path_prepend: Sequence[str] = ()

    def setUp(self) -> None:
        context = _require_context()
        self.env = os.environ.copy()
        for name in self.env_unset:
            self.env.pop(name, None)
        self.env.update(self.env_set)
        if self.path_prepend:
            paths = [str(context.test_dir / item) for item in self.path_prepend]
            old_path = self.env.get("PATH", "")
            if old_path:
                paths.append(old_path)
            self.env["PATH"] = os.pathsep.join(paths)
        super().setUp()

    def run_cmd(self, cmd, check: bool = True) -> str:
        context = _require_context()
        return run(
            cmd,
            env=self.env,
            cwd=context.test_dir,
            check=check,
        )


class StartTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._start_times = {}
        self._started = set()
        self._failed = set()
        self._skipped = set()

    def _test_name(self, test) -> str:
        context = _require_context()
        return "/".join(
            [
                context.local_dir,
                context.module,
                type(test).__name__,
                test._testMethodName,
            ]
        )

    def _fixture_name(self, test) -> str:
        context = _require_context()
        description = getattr(test, "description", str(test))
        fixture = description.split(" ", 1)[0]
        if "Class" in fixture:
            class_name = description.rsplit("(", 1)[-1].rstrip(")")
            class_name = class_name.rsplit(".", 1)[-1]
            parts = [context.local_dir, context.module, class_name, fixture]
        else:
            parts = [context.local_dir, context.module, fixture]
        return "/".join(parts)

    def _write_traceback(self, err) -> None:
        self.stream.write("".join(traceback.format_exception(*err)))
        self.stream.flush()

    def _report_fixture_error(self, test, err) -> None:
        name = self._fixture_name(test)
        self.stream.write("[test: {}]\n".format(name))
        self._write_traceback(err)
        self.stream.write("[Error matching unittest {}]\n".format(name))
        sub_test.printEndOfTestMsg(name, 0)

    def startTest(self, test) -> None:
        unittest.TestResult.startTest(self, test)
        name = self._test_name(test)
        test_id = id(test)
        self._failed.discard(test_id)
        self._skipped.discard(test_id)
        self._started.add(test_id)
        self._start_times[test_id] = time.time()
        self.stream.write("[test: {}]\n".format(name))
        self.stream.flush()

    def stopTest(self, test) -> None:
        test_id = id(test)
        if test_id in self._started:
            if test_id not in self._skipped:
                name = self._test_name(test)
                result = "Error" if test_id in self._failed else "Success"
                self.stream.write(
                    "[{} matching unittest {}]\n".format(result, name)
                )
                sub_test.printEndOfTestMsg(
                    name, time.time() - self._start_times[test_id]
                )
            self._started.discard(test_id)
            self._start_times.pop(test_id, None)
            self._skipped.discard(test_id)
        unittest.TestResult.stopTest(self, test)

    def addSuccess(self, test) -> None:
        unittest.TestResult.addSuccess(self, test)

    def addFailure(self, test, err) -> None:
        unittest.TestResult.addFailure(self, test, err)
        if id(test) in self._started:
            self._failed.add(id(test))
            self._write_traceback(err)
        else:
            self._report_fixture_error(test, err)

    def addError(self, test, err) -> None:
        unittest.TestResult.addError(self, test, err)
        if id(test) in self._started:
            self._failed.add(id(test))
            self._write_traceback(err)
        else:
            self._report_fixture_error(test, err)

    def addSubTest(self, test, subtest, err) -> None:
        unittest.TestResult.addSubTest(self, test, subtest, err)
        if err is not None:
            self._failed.add(id(test))
            self._write_traceback(err)

    def addSkip(self, test, reason) -> None:
        unittest.TestResult.addSkip(self, test, reason)
        if id(test) in self._started:
            name = self._test_name(test)
            self._skipped.add(id(test))
        else:
            name = self._fixture_name(test)
            self.stream.write("[test: {}]\n".format(name))
        self.stream.write("[Skipping test {}: {}]\n".format(name, reason))
        self.stream.flush()

    def addExpectedFailure(self, test, err) -> None:
        unittest.TestResult.addExpectedFailure(self, test, err)

    def addUnexpectedSuccess(self, test) -> None:
        unittest.TestResult.addUnexpectedSuccess(self, test)
        self._failed.add(id(test))

    def printErrors(self) -> None:
        pass


class StartTestRunner(unittest.TextTestRunner):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("resultclass", StartTestResult)
        super().__init__(*args, **kwargs)


def main() -> None:
    global ctx
    args = list(sys.argv[1:])
    compiler = None
    if args and not args[0].startswith("-"):
        compiler = args.pop(0)
    ctx = _create_context(compiler)
    _cleanups.clear()

    try:
        unittest.main(
            module="__main__",
            argv=[sys.argv[0]] + args,
            exit=False,
            testRunner=StartTestRunner,
            verbosity=2,
        )
    finally:
        with ExitStack() as cleanups:
            for cleanup in _cleanups:
                cleanups.callback(cleanup)
