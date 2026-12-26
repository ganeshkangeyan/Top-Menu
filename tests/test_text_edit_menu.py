"""
Toolbar and Edit menu in a Python / C++ project. TT-01..TT-14, TT-34.
Text projects have no Undo / Redo buttons: both are in the Edit menu.
"TP" = the case in Testpad script 711 "Text Editor".
"""
import pytest
from playwright.sync_api import expect

from sites import EDIT_ITEMS

pytestmark = [pytest.mark.text, pytest.mark.edit_menu]


@pytest.fixture
def note(text_app, text_language):
    """A comment line typed at the end of the code: (words, whole line)."""
    words = "toolbar check toolbar"
    line = text_app.editor.COMMENT[text_language] + words
    text_app.editor.type_at_end(line)
    return words, line


def test_tt01_toolbar_buttons(text_app):
    """TT-01: Edit appears, Undo / Redo go, and Download becomes Build."""
    assert text_app.toolbar.captions() == list(text_app.site.text_buttons)
    expect(text_app.edit_menu.button).to_be_visible()


def test_tt02_edit_menu_items(text_app):
    """TT-02: the Edit menu has its 12 items, in order."""
    text_app.edit_menu.open()
    assert text_app.edit_menu.items() == list(EDIT_ITEMS)


def test_tt03_edit_undo_redo(text_app, note):
    """TT-03: Edit > Undo takes the typed line away; Edit > Redo brings it
    back. (Blocks: TB-02, TB-03)"""
    text_app.edit_menu.choose("Undo")
    assert note[1] not in text_app.editor.text(), "Undo didn't remove the typed line"
    text_app.edit_menu.choose("Redo")
    text_app.editor.expect_last_line(note[1], "Redo didn't bring the line back.")


def test_tt04_undo_redo_keys(text_app, note):
    """TT-04: Ctrl+Z and Ctrl+Y do the same."""
    text_app.editor.lines.click()
    text_app.page.keyboard.press("Control+z")
    text_app.page.wait_for_timeout(500)
    assert note[1] not in text_app.editor.text(), "Ctrl+Z didn't undo"
    text_app.page.keyboard.press("Control+y")
    text_app.editor.expect_last_line(note[1], "Ctrl+Y didn't redo.")


@pytest.mark.clipboard
def test_tt05_cut_and_paste(text_app, note):
    """TT-05 (TP Edit Menu > Cut, Paste): Cut takes the line; Paste puts it
    back."""
    text_app.edit_menu.choose("Cut")
    assert note[1] not in text_app.editor.text(), "Cut left the line there"
    text_app.edit_menu.choose("Paste")
    text_app.editor.expect_last_line(note[1], "Paste didn't put the line back.")


@pytest.mark.clipboard
def test_tt06_copy_and_paste(text_app, note):
    """TT-06 (TP Edit Menu > Copy): Copy leaves the line; Paste adds a
    second one."""
    text_app.edit_menu.choose("Copy")
    assert text_app.editor.text().count(note[1]) == 1
    text_app.edit_menu.choose("Paste")
    assert text_app.editor.text().count(note[1]) == 2, "Copy + Paste didn't add the line again"


@pytest.mark.clipboard
def test_tt07_cut_copy_paste_keys(text_app, note):
    """TT-07 (TP Edit Menu > key board shortcuts): Ctrl+X, Ctrl+C, Ctrl+V."""
    def press(keys):
        text_app.page.keyboard.press(keys)
        text_app.page.wait_for_timeout(500)
    count = lambda: text_app.editor.text().count(note[1])
    press("Control+x")
    assert count() == 0, "Ctrl+X left the line there"
    press("Control+v")
    assert count() == 1, "Ctrl+V didn't paste"
    press("ArrowUp")
    press("Control+c")
    press("Control+v")
    assert count() == 2, "Ctrl+C + Ctrl+V didn't add the line again"


def test_tt08_font_increase_decrease(text_app):
    """TT-08 (TP Adjust Font): the text gets bigger, then smaller again."""
    start = text_app.editor.font_size()
    text_app.edit_menu.choose("Font Increase")
    assert text_app.editor.font_size() > start
    text_app.edit_menu.choose("Font Decrease")
    assert text_app.editor.font_size() == start


def test_tt09_font_keys(text_app):
    """TT-09 (TP Adjust Font > shortcuts): Ctrl+Up / Ctrl+Down."""
    start = text_app.editor.font_size()
    text_app.editor.lines.click()
    text_app.page.keyboard.press("Control+ArrowUp")
    text_app.page.wait_for_timeout(500)
    assert text_app.editor.font_size() > start, "Ctrl+Up didn't make the text bigger"
    text_app.page.keyboard.press("Control+ArrowDown")
    text_app.page.wait_for_timeout(500)
    assert text_app.editor.font_size() == start, "Ctrl+Down didn't make the text smaller"


def test_tt10_font_size_is_kept(text_app, text_language):
    """TT-10 (TP Adjust Font > Refresh): the size is still there after
    opening VEXcode again."""
    for _ in range(3):
        text_app.edit_menu.choose("Font Increase")
    size = text_app.editor.font_size()
    text_app.page.wait_for_timeout(1500)
    text_app.reopen()
    if not text_app.page.locator(".monaco-editor").first.is_visible():
        text_app.start_text_project(text_language)
    assert text_app.editor.font_size() == size


def test_tt11_add_and_remove_comment(text_app, note):
    """TT-11 (TP Comments): Remove Line Comment takes the # or // away; Add
    Line Comment puts it back."""
    words, line = note
    text_app.edit_menu.choose_comment("Remove")
    text_app.editor.expect_last_line(words, "Remove Line Comment:")
    text_app.edit_menu.choose_comment("Add")
    text_app.editor.expect_last_line(line, "Add Line Comment:")


def test_tt12_toggle_comment(text_app, note):
    """TT-12 (TP Comments): Toggle removes the comment, then adds it."""
    words, line = note
    text_app.edit_menu.choose_comment("Toggle")
    text_app.editor.expect_last_line(words, "Toggle (off):")
    text_app.edit_menu.choose_comment("Toggle")
    text_app.editor.expect_last_line(line, "Toggle (on):")


def test_tt13_find_next_previous(text_app, note):
    """TT-13 (TP Find / Find Next / Find Previous): every match is
    highlighted, and one at a time is selected."""
    text_app.edit_menu.choose("Find")
    text_app.find_box.find_field.fill("toolbar")
    text_app.page.wait_for_timeout(500)
    assert text_app.find_box.count().endswith("of 2"), text_app.find_box.count()
    assert text_app.find_box.highlighted() == 2
    first = text_app.find_box.count()
    text_app.edit_menu.choose("Find Next")
    assert text_app.find_box.count() != first, "Find Next didn't move to the other match"
    text_app.edit_menu.choose("Find Previous")
    text_app.find_box.expect_count(first)


def test_tt14_replace(text_app, note, text_language):
    """TT-14 (TP Replace): each Enter replaces one match."""
    text_app.edit_menu.choose("Replace")
    text_app.find_box.find_field.fill("toolbar")
    text_app.find_box.replace_field.fill("menu")
    text_app.page.wait_for_timeout(300)
    text_app.page.keyboard.press("Enter")
    text_app.page.wait_for_timeout(500)
    assert text_app.editor.last_line().count("menu") == 1, "One Enter should replace one match"
    text_app.page.keyboard.press("Enter")
    text_app.editor.expect_last_line(text_app.editor.COMMENT[text_language] + "menu check menu", "Replace:")


def test_tt34_blocks_project_brings_buttons_back(text_app):
    """TT-34: a new Blocks project -> Undo / Redo are back, Edit is gone."""
    text_app.start_blocks_project()
    assert text_app.toolbar.captions() == list(text_app.site.blocks_buttons)
    expect(text_app.edit_menu.button).to_be_hidden()
