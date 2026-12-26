"""Tutorials in a Blocks project. TB-09..TB-14."""
import pytest
from playwright.sync_api import expect

from pages.toolbar_page import wait_until

pytestmark = [pytest.mark.blocks, pytest.mark.tutorials]


@pytest.fixture
def first_tutorial(app):
    app.toolbar.click("Tutorials")
    app.tutorials.open_card(0)
    return app.tutorials


def test_tb09_tutorials_list_opens(app):
    """TB-09: Tutorials shows cards, each with a name."""
    app.toolbar.click("Tutorials")
    expect(app.tutorials.cards.first).to_be_visible()
    names = [n.strip() for n in app.tutorials.cards.all_inner_texts()]
    assert names and all(names), f"A tutorial has no name: {names}"
    assert len(set(names)) == len(names), f"A tutorial is listed twice: {names}"


def test_tb10_back_returns_to_project(app):
    """TB-10: Back -> the workspace again, with the same blocks."""
    app.drag_block_in()
    before = app.blocks()
    app.toolbar.click("Tutorials")
    expect(app.tutorials.cards.first).to_be_visible()
    app.tutorials.back()
    assert app.blocks() == before


def test_tb11_tutorial_opens_in_a_window(first_tutorial):
    """TB-11: click a tutorial -> a window with its video over the workspace."""
    expect(first_tutorial.video).to_be_visible()
    expect(first_tutorial.cards.first).to_be_hidden()


def test_tb12_video_plays(first_tutorial):
    """TB-12: click the video -> it plays."""
    if first_tutorial.video_refused():
        pytest.skip("The site refuses the video to an automated browser (Cloudflare 403) -- check by hand that it plays")
    assert first_tutorial.playing_time() == 0
    first_tutorial.play()
    wait_until(lambda: first_tutorial.playing_time() > 1, 20, message="The tutorial video didn't play")


def test_tb13_shrink_and_expand(first_tutorial):
    """TB-13: Shrink makes the window smaller; Expand puts it back."""
    height = lambda: first_tutorial.window.bounding_box()["height"]
    full = height()
    first_tutorial.size_button.click()
    wait_until(lambda: height() < full * 0.8, 5, message="Shrink didn't make the window smaller")
    first_tutorial.size_button.click()
    wait_until(lambda: abs(height() - full) < 5, 5, message="Expand didn't restore the window")


def test_tb14_close_tutorial(app, first_tutorial):
    """TB-14: Close -> the window is gone, and the workspace can be used."""
    first_tutorial.close_window()
    app.drag_block_in()
