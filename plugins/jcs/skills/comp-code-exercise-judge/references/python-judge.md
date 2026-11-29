
# Python Judge Reference (Juniora — via Quera judge API)

> **Juniora context:** Juniora code exercises (**تمرین کدی**) are graded through **Quera's judge API**. You build the judge as an **LMS class in Quera** with the layout below, then the Juniora تمرین references the judge by the **6-digit problem id** from the Quera URL (e.g. `.../problems/238258`). The exercise language is set to **`I/O Python`**. The judge format and files are identical to Quera's — this reference still applies in full. (BlockPy exercises are graded inside the BlockPy editor instead.)
>
> Keep the reference solution and tests **simple and kid-appropriate** (the audience is ۹–۱۶). Per-test Persian descriptions should read like a friendly hint, خطاب «تو» where natural.

## ZIP layout

```
python_judge/
├── test/
│   ├── __init__.py
│   ├── test.py            ← main graded tests
│   └── sample_test.py     ← sample tests (shipped with initial project)
├── main.py                ← user-editable file (empty/skeleton in initial project)
├── solution.py            ← reference solution (kept out of initial project via .qsolution)
├── tester_config.json
├── valid_files
├── .qtest
├── .qsampletest
├── .qsolution
└── requirements.txt
```

The `test/` directory must live at the project root and contain `__init__.py`.

The entry filename does **not** have to be `main.py` — it can be anything (e.g. `Ex.py`), as long as `solution_signature`, `single_file_path`, and `valid_files` all agree on that exact name.

## Required files

### `.qtest`

```
test/test.py
```

Path to the main test file.

### `.qsampletest`

```
test/sample_test.py
```

Path to the sample test file.

### `.qsolution`

```
solution.py
```

Path(s) to file(s) that contain reference-solution code and **must not** appear in the initial project. Without this, your reference solution leaks to users.

`solution.py` still ships **inside the judge ZIP** you upload — `.qsolution` doesn't mean deleting the file, it means listing its name so Quera's platform strips it out of what it hands to the student. Deleting it from the ZIP instead breaks the mechanism (nothing left to hide) and removes your own archived reference answer.

### `valid_files`

The user-editable files, gitignore-style:

```
main.py
```

Or, for multi-file problems:

```
src/*.py
```

### `tester_config.json`

```json
{
  "version": 2,
  "python_version": 3.12,
  "solution_signature": "main.py",
  "can_submit_single_file": true,
  "single_file_path": "main.py",
  "number_of_tests": 4,
  "packages": [
    {
      "name": "ساختار اولیه",
      "score": 10,
      "tests": ["test_class_defined"],
      "aggregator": "min"
    },
    {
      "name": "متد add",
      "score": 45,
      "tests": ["test_add_basic", "test_add_edge_cases"],
      "aggregator": "sum"
    },
    {
      "name": "متد remove",
      "score": 45,
      "tests": ["test_remove_basic", "test_remove_edge_cases"],
      "aggregator": "sum"
    }
  ]
}
```

### `requirements.txt`

Only third-party packages. Skip stdlib. Pin versions:

```
numpy==1.26.4
pandas==2.2.2
openpyxl==3.1.2
```

If the exercise ships its own lightweight local stand-ins for a package (e.g. a deterministic pure-Python `pandas.py`/`sklearn.py` sitting next to the entry file so the exercise runs without real third-party deps or external data files), leave `requirements.txt` empty — there's nothing third-party to pin.

## Test file patterns

### `unittest` style (preferred for clear naming and grouping)

```python
# test/test.py
import unittest
from main import Scooter

class ScooterTests(unittest.TestCase):
    def test_class_defined(self):
        try:
            s = Scooter(speed=5, battery=50)
        except Exception:
            self.fail("کلاس Scooter باید با دو آرگومان speed و battery قابل ساخت باشد.")
        self.assertEqual(s.speed, 5, "فیلد speed باید برابر مقدار ورودی باشد.")
        self.assertEqual(s.battery, 50, "فیلد battery باید برابر مقدار ورودی باشد.")

    def test_add_basic(self):
        s = Scooter(speed=5, battery=20)
        try:
            s.charge(10)
        except Exception as e:
            self.fail(f"فراخوانی متد charge با ورودی صحیح نباید خطا بدهد. خطا: {e}")
        self.assertEqual(s.battery, 30, "متد charge باید شارژ باتری را به اندازهٔ ورودی افزایش دهد.")
    # ...

if __name__ == "__main__":
    unittest.main()
```

### `pytest` style (terser, but needs the package list to track function names)

```python
# test/test.py
from main import Scooter

def test_class_defined():
    s = Scooter(speed=5, battery=50)
    assert s.speed == 5, "فیلد speed باید برابر مقدار ورودی باشد."
    assert s.battery == 50, "فیلد battery باید برابر مقدار ورودی باشد."

def test_add_basic():
    s = Scooter(speed=5, battery=20)
    s.charge(10)
    assert s.battery == 30, "متد charge باید شارژ باتری را به اندازهٔ ورودی افزایش دهد."
```

When using pytest, ensure the runner is configured. Add to the judge ZIP if needed:

```ini
# pytest.ini
[pytest]
testpaths = test
python_files = test*.py
```

### Script-style entry file (no functions/classes to import)

Some exercises (data loading/ML pipelines, step-by-step scripts) don't define a function or class — the entry file is a top-level script that runs start-to-finish, prints things, and leaves variables (`X`, `model`, `results`, `best`, ...) in its module namespace.

Test it with a **plain `import`**, not by hand-rolling `open()` + `compile()` + `exec()` with manually computed `sys.path`. `python -m unittest test.test` (Quera's own invocation) already puts the project root on `sys.path`, so a normal `import <entry>` resolves correctly with zero path guessing:

```python
# test/test.py — entry file is Ex.py (a script, not a module of functions/classes)
import contextlib
import importlib.util
import io
import unittest

# Located via find_spec so the "no leftover blanks" check works even if
# the import below fails (e.g. a blank literally raises NameError).
_spec = importlib.util.find_spec("Ex")
if _spec is not None and _spec.origin:
    with open(_spec.origin, encoding="utf-8") as _f:
        SOURCE = _f.read()
else:
    SOURCE = ""

_stdout_buf = io.StringIO()
IMPORT_ERROR = None
Ex = None
try:
    with contextlib.redirect_stdout(_stdout_buf):
        import Ex
except Exception as exc:  # noqa: BLE001 - هر خطایی از اجرای فایل باید گزارش شود
    IMPORT_ERROR = f"{type(exc).__name__}: {exc}"

STDOUT = _stdout_buf.getvalue()


class MainTests(unittest.TestCase):
    def test_no_blanks_remaining(self):
        self.assertNotIn("____", SOURCE, "هنوز جای خالی باقی مانده.")

    def test_ran_without_error(self):
        self.assertIsNone(IMPORT_ERROR, f"کد باید بدون خطا اجرا شود. خطا: {IMPORT_ERROR}")

    def test_some_variable(self):
        X = getattr(Ex, "X", None)
        self.assertIsNotNone(X, "متغیر X تعریف نشده است.")
        # ... assertions on X
```

**Why not hand-roll it:** an earlier version of this pattern did `sys.path.insert(0, HERE)` + `open(MAIN_PATH)` + `compile()` + `exec()`, with `HERE` computed as `os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`, and that `open()` call sat *outside* any `try/except`, as did the whole `setUpClass` call site. On Quera's actual grading sandbox the computed path didn't line up with where the entry file actually was, so `open()` raised, the exception escaped the helper function uncaught, `setUpClass` crashed before assigning any `cls.*` attribute, and **every single test method** failed with a confusing `AttributeError: 'MainTests' object has no attribute 'namespace'` — completely hiding the real problem. A plain top-level `import` avoids the whole path-computation guesswork (Python's own import machinery + the platform's own `sys.path` setup handles it), and wrapping only the `import` statement in `try/except` means a real failure (missing file, `NameError` from a leftover blank, anything) shows up as a normal, readable assertion failure instead of crashing the test class.

If you must still execute a file by path for some reason (rare), never let file I/O or path setup sit outside a `try/except` that the caller (`setUpClass`) also lacks — one uncaught exception there takes down every test in the class with a misleading error.

## Hiding the reference solution

The user must not see `solution.py`. Two layers:

1. Add `solution.py` to `.qsolution` — Quera excludes it from the initial project. The file itself still ships inside the judge ZIP; only the *initial project handed to the student* has it stripped.
2. Don't `import solution` in tests that ship with the initial project (i.e., don't import it from `sample_test.py`).

Importing `solution` from `test.py` is fine — that file is not shipped to the user.

## Sample test file

`sample_test.py` is the file the user runs locally before submitting. It should:

- Test the happy path of every function/class (or, for a script-style entry file, the happy path of the whole script: no leftover blanks, runs without error, key output lines present).
- Be fast and not require network/files outside the project.
- Not duplicate adversarial cases from `test.py` (otherwise the user just solves `sample_test.py` and ships).
- Import from `main` only, never from `solution`.

```python
# test/sample_test.py
import unittest
from main import Scooter

class SampleTests(unittest.TestCase):
    def test_create(self):
        s = Scooter(speed=5, battery=50)
        self.assertEqual(s.speed, 5)
        self.assertEqual(s.battery, 50)

    def test_charge(self):
        s = Scooter(speed=5, battery=20)
        s.charge(10)
        self.assertEqual(s.battery, 30)

if __name__ == "__main__":
    unittest.main()
```

## Verifying the judge

From the project root:

```bash
# Positive test
cp solution.py main.py
pip install -r requirements.txt --break-system-packages
python -m unittest test.test -v
# Expect: all tests pass

# Negative test
echo "" > main.py
python -m unittest test.test -v
# Expect: all (or almost all) tests fail
```

Or with pytest:

```bash
cp solution.py main.py
python -m pytest test/test.py -v
```

Run `test/test.py` and `test/sample_test.py` as **separate processes**, not combined in one `unittest` invocation — that's how Quera actually invokes `.qtest` vs `.qsampletest`, and combining them in one process can make the second one silently reuse the first's cached module import (empty captured stdout) instead of re-running the entry file.

If verifying inside a cloud-synced folder (OneDrive, Dropbox, etc.), be aware rapid parallel `cp`/`mv` across a synced tree can race with the sync client and transiently duplicate or misname files (e.g. a stray `name (2).py`). Prefer verifying in a plain local/temp directory outside the synced folder, and always diff the real project files against a known-good source afterward if you did work inside the synced tree.

## Python version

Use the most recent stable on Quera (currently 3.12). Match:

- `tester_config.json` → `"python_version": 3.12`
- Code uses 3.12 idioms: match statements where they help, `|` union types, f-strings, walrus where appropriate, `dataclasses`, no `OrderedDict` for ordering (dicts ordered since 3.7).

Avoid deprecated patterns:

- `asyncio.get_event_loop()` outside `if __name__ == "__main__"` → use `asyncio.run()`.
- `imp` module → use `importlib`.
- `collections.OrderedDict` for plain ordering → use `dict`.
- `typing.List`, `typing.Dict` → use `list`, `dict` (PEP 585) for Python ≥ 3.9.

## Common Python judge bugs

| Bug | Fix |
| :-: | :-: |
| `from main import X` fails because user named the file differently | The user must respect `solution_signature`. The problem text should say "فایل `main.py` را تکمیل کنید". |
| Tests pass with empty `main.py` because they catch broad `Exception` | Don't `try: ... except: pass` around the call site of the user's function — let it raise. |
| Float comparison flakes | Use `assertAlmostEqual(x, y, places=6)` for floats. |
| Dict ordering test fails on old Python | Quera uses 3.10+, so ordering is fine, but don't write tests that depend on it for randomly-built dicts. |
| Test imports `solution.py` accidentally | Run with `solution.py` removed (negative test). Tests must import from `main`. |
| Every test in the class fails with `AttributeError: '...TestCase' object has no attribute 'namespace'` (or similar) | `setUpClass` (or module-level setup) raised before assigning its result — usually from hand-rolled `open()`/`exec()` + manually computed `sys.path` sitting outside any `try/except`. Switch to a plain `import <entry>` guarded in `try/except` (see "Script-style entry file" above); never leave file I/O or path setup uncaught above a `setUpClass` that also has no `try/except`. |
