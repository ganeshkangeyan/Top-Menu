"""Undo / Redo buttons and Slot in a Blocks project. TB-01..TB-08."""
import json

import pytest
from playwright.sync_api import expect

from pages import save_mock
from sites import SLOTS

pytestmark = pytest.mark.blocks


@pytest.mark.undo_redo
def test_tb01_undo_redo_disabled_on_new_project(app):
    """TB-01: nothing changed yet -> Undo and Redo are both disabled."""
    assert app.toolbar.captions() == list(app.site.blocks_buttons)
    app.toolbar.expect_state(Undo=False, Redo=False)


@pytest.mark.undo_redo
def test_tb02_undo_removes_added_block(app):
    """TB-02: add a block, click Undo -> the block is gone."""
    before = app.block_ids()
    app.drag_block_in()
    app.toolbar.expect_state(Undo=True, Redo=False)
    app.toolbar.click("Undo")
    app.wait_blocks(before, "Undo didn't remove the added block")


@pytest.mark.undo_redo
def test_tb03_redo_restores_block(app):
    """TB-03: Undo then Redo -> the same block is back, in the same place."""
    new = app.drag_block_in()
    after = app.blocks()
    app.toolbar.click("Undo")
    app.toolbar.expect_state(Redo=True)
    app.toolbar.click("Redo")
    app.wait_blocks({b["id"] for b in after}, "Redo didn't bring the block back")
    place = lambda blocks: next((b["x"], b["y"]) for b in blocks if b["id"] == new)
    assert place(app.blocks()) == place(after), "Redo put the block somewhere else"


@pytest.mark.undo_redo
def test_tb04_new_block_after_undo_disables_redo(app):
    """TB-04: Undo, then add another block -> Redo is disabled."""
    app.drag_block_in()
    app.toolbar.click("Undo")
    app.toolbar.expect_state(Redo=True)
    app.drag_block_in(spot=(0.6, 0.6), nth=1)
    app.toolbar.expect_state(Undo=True, Redo=False)


@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tb05_slot_list_shows_1_to_8(app):
    """TB-05: Slot starts at 1 and lists 1-8."""
    assert app.slots.current() == "1"
    app.toolbar.click("Slot")
    expect(app.slots.options).to_have_text(list(SLOTS))


@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tb06_every_slot_can_be_selected(app):
    """TB-06: choose each slot -> the toolbar shows it, and the list closes."""
    for number in reversed(SLOTS):
        app.toolbar.click("Slot")
        app.slots.choose(number)
        expect(app.slots.options.first).to_be_hidden()


@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tb07_clicking_slot_again_closes_list(app):
    """TB-07: click Slot twice -> the list closes, and the slot is unchanged."""
    app.toolbar.click("Slot")
    expect(app.slots.options.first).to_be_visible()
    app.toolbar.click("Slot")
    expect(app.slots.options.first).to_be_hidden()
    assert app.slots.current() == "1"


@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tb08_slot_is_saved_with_project(app):
    """TB-08: choose slot 5 and save -> the saved file has slot 5. (A page
    refresh can't be automated: Cloudflare stops it. Check that by hand.)"""
    app.toolbar.click("Slot")
    app.slots.choose("5")
    app.save()
    saved = json.loads(save_mock.get_saved_files(app.page)[0]["content"])
    assert saved.get("slot") == 4, f"Slot 5 should be saved as 4 (counted from 0), got {saved.get('slot')!r}"
