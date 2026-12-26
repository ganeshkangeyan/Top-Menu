"""
Shared fixtures for the VEXcode toolbar suite.

Headed Chromium by default (Cloudflare in front of the VEXcode sites blocks
headless Chrome -- see README). The same tests run on every product:
--base-url picks the site, sites.py holds what differs.

FEEDBACK IS NEVER SENT BY DEFAULT. VEXcode's Feedback form has no test mode:
SEND goes to VEX's team. Two locks:
  1. Tests that click SEND (marker sends_feedback) are skipped unless
     VEX_SEND_FEEDBACK=1.
  2. The browser can't find the feedback server at all (its address is
     mapped to "not found"), and a test that tries to reach it fails.
With VEX_SEND_FEEDBACK=1 both locks are open, so only the sends_feedback
tests run; everything else is skipped.
"""
import base64
import os
import re
from pathlib import Path

import pytest

from pages.toolbar_page import VEXcode
from sign_in import context_args
from sites import SiteConfig, site_for_url

# The live server is prodfeedback.vexcode.cloud. A browser switch, so nothing on
# any page can reach it.
BLOCK_FEEDBACK_SERVER = "--host-resolver-rules=MAP *feedback*.vexcode.cloud ~NOTFOUND"
KINDS = ("blocks", "python", "cpp")
SETTINGS_FILE = Path(__file__).parent / "local_settings.env"   # not in Git


def _setting(name: str) -> str:
    """An environment variable, or a NAME=value line in local_settings.env."""
    if os.environ.get(name):
        return os.environ[name].strip()
    if SETTINGS_FILE.exists():
        for line in SETTINGS_FILE.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == name:
                return value.strip()
    return ""


def _sending_allowed() -> bool:
    # Environment only: a forgotten line in a file must not send feedback.
    return os.environ.get("VEX_SEND_FEEDBACK", "").strip() == "1"


# --- Browser / context ------------------------------------------------------

@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args, pytestconfig):
    # VEX_SLOWMO (default 500 ms) lets a person follow a run; use
    # VEX_SLOWMO=1 for unattended runs.
    slow_mo = pytestconfig.getoption("--slowmo") or int(os.environ.get("VEX_SLOWMO", 500))
    headless = os.environ.get("VEX_HEADLESS", "0").lower() in ("1", "true", "yes")
    args = list(browser_type_launch_args.get("args", []))
    if not _sending_allowed():
        args.append(BLOCK_FEEDBACK_SERVER)
    return {**browser_type_launch_args, "headless": headless, "slow_mo": slow_mo, "args": args}


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    # Clipboard: Edit > Paste reads it; without permission the browser asks.
    return {**browser_context_args, "viewport": {"width": 1600, "height": 900},
            "permissions": ["clipboard-read", "clipboard-write"]}


@pytest.fixture
def context(new_context, base_url):
    return new_context(**context_args(base_url))     # signs in to protected test sites


# --- Options -----------------------------------------------------------------

def pytest_addoption(parser):
    parser.addoption(
        "--site", action="store", default=None,
        help="Which VEXcode product the site under test is: v5, 123, go, exp or iq. "
             "Falls back to VEX_SITE. Only needed for a test build whose URL doesn't show it.",
    )
    parser.addoption(
        "--project", action="store", default=None,
        help="Project types to test: blocks, python, cpp or a comma list. Falls back to VEX_PROJECT.",
    )
    parser.addoption(
        "--cases", action="store", default=None,
        help="Run only these case IDs, e.g. TB-05,TT-15 (see TEST_CASES.md). Falls back to VEX_CASES.",
    )
    parser.addoption(
        "--skip-cases", action="store", default=None,
        help="Leave these case IDs out. Falls back to VEX_SKIP_CASES.",
    )


def _list_option(config, name: str) -> list:
    raw = config.getoption(f"--{name}") or os.environ.get("VEX_" + name.upper().replace("-", "_")) or ""
    return [x.strip() for x in raw.split(",") if x.strip()]


def _case_ids(item) -> set:
    """The case IDs in the test's name: test_tb22_tb23_download -> TB-22, TB-23."""
    ids = re.match(r"test_((?:[a-z]{2}\d+[a-z]?_)*)", item.function.__name__).group(1)
    return {f"{i[:2]}-{i[2:]}".upper() for i in ids.split("_") if i}


def pytest_collection_modifyitems(config, items):
    kinds = [k.lower() for k in _list_option(config, "project") if k.lower() != "all"]
    only = {c.upper() for c in _list_option(config, "cases")}
    skip = {c.upper() for c in _list_option(config, "skip-cases")}
    if set(kinds) - set(KINDS):
        raise pytest.UsageError(f"--project: use {', '.join(KINDS)} -- not {', '.join(set(kinds) - set(KINDS))}")
    ids = {item: _case_ids(item) for item in items}
    unknown = (only | skip) - set().union(*ids.values()) if items else set()
    if unknown:
        raise pytest.UsageError(f"No test has the case ID {', '.join(sorted(unknown))} (see TEST_CASES.md)")
    keep = [i for i in items
            if (not kinds or any(i.get_closest_marker(k) for k in kinds))
            and (not only or ids[i] & only) and not ids[i] & skip]
    config.hook.pytest_deselected(items=[i for i in items if i not in set(keep)])
    items[:] = keep


@pytest.fixture
def site(base_url, pytestconfig) -> SiteConfig:
    override = pytestconfig.getoption("--site") or os.environ.get("VEX_SITE")
    return site_for_url(base_url, override)


@pytest.fixture(autouse=True)
def _apply_markers(request, site):
    """requires(...), sends_feedback and known_bug(...)."""
    node = request.node
    for m in node.iter_markers("requires"):
        for feature in m.args:
            if not site.has(feature):
                pytest.skip(f"{site.product} has no {feature}")
    sends = node.get_closest_marker("sends_feedback")
    if _sending_allowed() and not sends:
        pytest.skip("VEX_SEND_FEEDBACK=1: only the tests that send feedback run")
    if sends and not _sending_allowed():
        pytest.skip("Clicks SEND on the live Feedback form -- switched off (see README, 'Sending real feedback')")
    for m in node.iter_markers("known_bug"):
        if m.kwargs.get("sites") is None or site.key in m.kwargs["sites"]:
            node.add_marker(pytest.mark.xfail(reason=m.args[0], strict=True, raises=AssertionError))


# --- App fixtures --------------------------------------------------------------

@pytest.fixture
def feedback_lock(context, request):
    """Fails a test that tries to reach the feedback server (lock 2 keeps the
    message from arriving)."""
    attempts = []
    context.on("request", lambda r: attempts.append(f"{r.method} {r.url}") if "feedback" in r.url.split("/")[2] else None)
    yield attempts
    if not request.node.get_closest_marker("sends_feedback"):
        assert not attempts, f"This test tried to send feedback to VEX (blocked): {attempts}"


@pytest.fixture
def app(page, site, feedback_lock) -> VEXcode:
    """VEXcode on a fresh Blocks project. Every test gets a new browser
    context, so nothing carries over to the next test."""
    return VEXcode(page, site).open()


@pytest.fixture(params=[pytest.param("python", marks=[pytest.mark.python, pytest.mark.requires("python")]),
                        pytest.param("cpp", marks=[pytest.mark.cpp, pytest.mark.requires("cpp")])])
def text_language(request) -> str:
    return request.param


@pytest.fixture
def text_app(text_language, app) -> VEXcode:
    """VEXcode on a fresh Python / C++ project."""
    app.start_text_project(text_language)
    return app


@pytest.fixture
def feedback_email() -> str:
    email = _setting("VEX_FEEDBACK_EMAIL")
    if not email:
        pytest.fail("Set VEX_FEEDBACK_EMAIL (or put it in local_settings.env) before sending real feedback")
    return email


# --- Screenshot on failure (pytest-html) -----------------------------------------

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when not in ("setup", "call") or not report.failed:
        return
    app, page = item.funcargs.get("app"), item.funcargs.get("page")
    page = app.page if app else page          # reopen() moves to a new tab
    pytest_html = item.config.pluginmanager.getplugin("html")
    if page is None or pytest_html is None:
        return
    try:
        shot = base64.b64encode(page.screenshot(full_page=True)).decode("ascii")
    except Exception:
        return
    extras = getattr(report, "extras", [])
    extras.append(pytest_html.extras.image(shot, mime_type="image/png"))
    report.extras = extras
