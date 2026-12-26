"""VEXcode's languages, Blocks project. TB-32..TB-39."""
import pytest
from playwright.sync_api import expect

from sites import LANGUAGES
from translations import untranslated

pytestmark = [pytest.mark.blocks, pytest.mark.localization]


def test_tb32_language_list(app):
    """TB-32: 29 languages; English is selected."""
    assert app.language_codes() == list(LANGUAGES)
    assert app.language() == "en"


@pytest.mark.timeout(1200)
def test_tb33_every_language_is_translated(app):
    """TB-33: in each language the toolbar, Share and Feedback are not in
    English. Words already known to be the same are in translations.py."""
    problems = []
    app.toolbar.click("Share")
    share_en = app.share.title.inner_text()
    app.share.cancel()
    heading_en = app.feedback.heading.text_content()
    for code in LANGUAGES:
        if code == "en":
            continue
        app.set_language(code)
        app.page.wait_for_timeout(300)
        words = app.toolbar.captions()
        assert len(words) == len(app.site.blocks_buttons), f"{code}: buttons are missing: {words}"
        problems += [f"{code}: toolbar {w!r}" for w in untranslated(code, app.site.blocks_buttons, words)]
        app.toolbar.click("Share")
        if app.share.title.inner_text() == share_en:
            problems.append(f"{code}: Share title {share_en!r}")
        app.share.cancel()
        if app.feedback.heading.text_content() == heading_en:
            problems.append(f"{code}: Feedback heading {heading_en!r}")
    assert not problems, "Still in English:\n" + "\n".join(problems)


@pytest.mark.requires("language_notice")
def test_tb34_preview_notice(app):
    """TB-34: a "preview" language shows a notice; OK closes it."""
    app.set_language("de", close_notice=False)
    expect(app.notice).to_be_visible(timeout=5000)
    app.close_notice()
    app.expect_nothing_open()


def test_tb35_language_keeps_project(app):
    """TB-35: changing language doesn't change blocks, slot or name."""
    app.drag_block_in()
    if app.site.has("slot"):
        app.toolbar.click("Slot")
        app.slots.choose("4")
    before = ([(b["id"], b["type"]) for b in app.blocks()], app.project_name())
    for code in ("de", "ja", "en"):
        app.set_language(code)
        assert ([(b["id"], b["type"]) for b in app.blocks()], app.project_name()) == before, f"Changed by {code}"
        if app.site.has("slot"):
            assert app.slots.current() == "4", f"The slot was changed by {code}"


@pytest.mark.known_bug("After Arabic and back to English, the blocks are hidden behind the toolbox", sites=None)
def test_tb36_blocks_visible_after_arabic(app):
    """TB-36: Arabic turns the workspace right-to-left; back in English the
    blocks can still be seen."""
    if app.hidden_blocks():
        pytest.skip("Test setup: a block is hidden before starting")
    app.set_language("ar")
    if not app.is_right_to_left():
        pytest.fail("Arabic didn't turn the workspace right-to-left")
    app.set_language("en")
    app.page.wait_for_timeout(1000)
    assert not app.hidden_blocks(), f"Hidden behind the toolbox: {app.hidden_blocks()}"


@pytest.mark.known_bug("VEXcode opens in English again (to confirm with VEX: is this intended?)", sites=None)
def test_tb37_language_is_kept(app):
    """TB-37: choose German, open VEXcode again -> still German."""
    app.set_language("de")
    app.page.wait_for_timeout(1500)
    app.reopen()
    assert app.language() == "de", f"VEXcode opened in {app.language()!r}"


def _too_wide(app, codes):
    app.page.set_viewport_size({"width": 1366, "height": 768})
    out = []
    for code in codes:
        app.set_language(code)
        app.page.wait_for_timeout(300)
        if app.toolbar.right_edge() > 1366:
            out.append(f"{code}: {app.toolbar.right_edge():.0f} px")
    return out


@pytest.mark.timeout(900)
def test_tb38_toolbar_fits_small_screen(app):
    """TB-38: on a 1366-wide screen every button fits (all but Malayalam)."""
    wide = _too_wide(app, [c for c in LANGUAGES if c != "ml"])
    assert not wide, f"The toolbar runs off a 1366 px screen: {wide}"


@pytest.mark.known_bug("The Malayalam toolbar runs off the right of a 1366 px screen", sites=None)
def test_tb38_toolbar_fits_small_screen_malayalam(app):
    """TB-38 for Malayalam, the widest language."""
    wide = _too_wide(app, ["ml"])
    assert not wide, f"The toolbar runs off a 1366 px screen: {wide}"


def test_tb39_buttons_work_in_german(app):
    """TB-39: Undo, Redo, Slot and Tutorials work in another language."""
    app.set_language("de")
    before = app.block_ids()
    app.drag_block_in()
    after = app.block_ids()
    app.toolbar.click("Undo")
    app.wait_blocks(before, "Undo doesn't work in German")
    app.toolbar.click("Redo")
    app.wait_blocks(after, "Redo doesn't work in German")
    if app.site.has("slot"):
        app.toolbar.click("Slot")
        app.slots.choose("3")
    app.toolbar.click("Tutorials")
    expect(app.tutorials.cards.first).to_be_visible()
    app.tutorials.back()
