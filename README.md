# VEXcode — top toolbar tests

Playwright + pytest tests for VEXcode's top toolbar, with **no Brain connected**:

- Undo / Redo, Slot, Tutorials, Share, Feedback, languages
- Download, Start / Run, Step, Stop and the Brain panel in the not-connected state
- Python / C++ projects: the Edit menu, project name and Build

The same tests run on VEXcode V5, IQ, EXP, GO and 123. Each product runs the cases it has buttons for. The cases are in [TEST_CASES.md](TEST_CASES.md). The File and Tools menus have their own suites.

## Setup (Windows)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m playwright install chromium
```

## Run

The tests run in a **visible** browser: Cloudflare in front of the VEXcode sites blocks headless Chrome.

```powershell
.venv\Scripts\python -m pytest                       # V5, slowed down so you can watch
```

```powershell
.venv\Scripts\python -m pytest --project=blocks      # only Blocks projects
```

```powershell
.venv\Scripts\python -m pytest --project=python      # blocks, python, cpp or a comma list
```

```powershell
.venv\Scripts\python -m pytest --cases=TB-05,TT-15   # only these cases; --skip-cases leaves cases out
```

```powershell
.venv\Scripts\python -m pytest -m "text and share"   # one area (areas are listed in pytest.ini)
```

```powershell
.venv\Scripts\python tools\run_ci.py --sites=v5,iq   # full speed, one report per product in reports\
```

`run_ci.py` and the Jenkins build page have the same choices: `--project`, `--cases` and `--skip-cases` (Jenkins: `PROJECT`, `CASES`, `SKIP_CASES`).

For another product use `--base-url=https://codeiq.vex.com/`. For a test build whose address doesn't show the product, add `--site=v5|123|go|exp|iq`.

**A test site that asks for a username and password** (such as `https://test-codeexp.vex.com/`): create `vexcode_test_sites.env` in your user folder (`C:\Users\<you>\`) with the two lines below. Runs from a terminal and from Jenkins on the same account use it. Never put it in Git.

```
VEX_SITE_USER=
VEX_SITE_PASSWORD=
```

## Sending real feedback

VEXcode's Feedback form has no test mode: SEND goes to VEX's team. So **no run sends anything** unless you switch it on:

- The tests that click SEND (TB-30, TB-42, TT-28) are skipped.
- The test browser can't reach the feedback server at all, and `test_feedback_lock.py` checks that.
- `tools/run_ci.py` and Jenkins can never send.

To send, first copy `local_settings.env.example` to `local_settings.env` and put your email address in it. Then, in PowerShell:

```powershell
$env:VEX_SEND_FEEDBACK = "1"
```

```powershell
.venv\Scripts\python -m pytest -k tb30
```

```powershell
Remove-Item Env:VEX_SEND_FEEDBACK
```

That sends **one real message** to VEX from your address. `-k tt28` sends one from a Python project and one from a C++ project.

## Reading the result

| Result | Meaning |
|---|---|
| failed | VEXcode did something wrong. The message says what; the report has a screenshot, and `test-results\` a trace (`.venv\Scripts\python -m playwright show-trace <path>\trace.zip`). |
| error | The page didn't load, or the setup broke. |
| skipped | The product doesn't have that button, sending is off, or Cloudflare stopped the browser. The reason is shown. |
| xfailed | A known VEX bug that is still there. `XPASS(strict)` means VEX fixed it: remove its `known_bug` marker. |
