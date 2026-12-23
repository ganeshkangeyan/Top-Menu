"""No Brain connected, Blocks project, and buttons only some products have.
TM-15..TM-18, TM-45, TM-46. Nothing here connects to a Brain."""
import re

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.blocks


@pytest.mark.not_connected
def test_tm15_brain_panel_shows_not_connected(app):
    """TM-15: the Brain (123: Robot) panel offers to connect."""
    app.toolbar.click(app.site.brain_button)
    expect(app.brain_panel.root).to_contain_text(re.compile("connect", re.I))
    app.toolbar.click(app.site.brain_button)
    expect(app.brain_panel.root).to_be_hidden()


@pytest.mark.not_connected
def test_tm16_run_buttons_disabled(app):
    """TM-16: Download, Start / Run, Step and Stop are disabled."""
    app.toolbar.expect_state(**{b: False for b in app.site.run_buttons()})


@pytest.mark.not_connected
def test_tm17_run_buttons_stay_disabled_with_blocks(app):
    """TM-17: still disabled after adding a block, and clicking does nothing."""
    app.drag_block_in()
    before = app.blocks()
    for b in app.site.run_buttons():
        app.toolbar.try_click_disabled(b)
    app.toolbar.expect_state(**{b: False for b in app.site.run_buttons()})
    app.expect_nothing_open()
    assert app.blocks() == before


@pytest.mark.not_connected
def test_tm18_start_stop_shortcuts_do_nothing(app):
    """TM-18: Ctrl+Enter (Start) and Ctrl+E (Stop) do nothing."""
    before = app.blocks()
    for keys in ("Control+Enter", "Control+e"):
        app.page.keyboard.press(keys)
        app.page.wait_for_timeout(700)
        app.expect_nothing_open()
    app.toolbar.expect_state(**{b: False for b in app.site.run_buttons()})
    assert app.blocks() == before


@pytest.mark.product_buttons
@pytest.mark.requires("builds")
def test_tm45_go_builds_opens_vex_page(app):
    """TM-45: Builds opens a VEX page in a new tab; the project stays open."""
    with app.page.context.expect_page() as tab:
        app.toolbar.click("Builds")
    expect(tab.value).to_have_url(re.compile(r"^https://([\w-]+\.)*vex(robotics)?\.com/"), timeout=30000)
    assert app.blocks()


@pytest.mark.product_buttons
@pytest.mark.not_connected
@pytest.mark.requires("step")
def test_tm46_step_disabled(app):
    """TM-46: GO and 123 also have Step; it's disabled."""
    app.toolbar.expect_state(Step=False)
    app.toolbar.try_click_disabled("Step")
    app.expect_nothing_open()
