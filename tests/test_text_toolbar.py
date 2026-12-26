"""
The rest of the toolbar in a Python / C++ project: Slot, project name, Build,
Start / Stop, Share, Feedback, languages, Tutorials. TT-15..TT-33.
"TP" = the section in Testpad script 711 "Text Editor".
"""
import datetime
import re

import pytest
from playwright.sync_api import expect

from pages import save_mock
from pages.pdf import pdf_text
from pages.toolbar_page import wait_until
from sites import LANGUAGES, SLOTS
from translations import untranslated

pytestmark = pytest.mark.text

VIDEO_REFUSED = ("The window opens and closes, but the site refuses the video to an automated browser "
                 "(Cloudflare 403) -- check by hand that it plays")
MESSAGE = "This is for testing the share functionality"


@pytest.fixture
def note(text_app, text_language):
    line = text_app.editor.COMMENT[text_language] + "toolbar check"
    text_app.editor.type_at_end(line)
    return line


# --- Slot (TP Top Menu Slot) -------------------------------------------------

@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tt15_every_slot_can_be_selected(text_app):
    """TT-15: Slot lists 1-8, and the chosen one shows in the toolbar."""
    text_app.toolbar.click("Slot")
    expect(text_app.slots.options).to_have_text(list(SLOTS))
    text_app.toolbar.click("Slot")
    for number in reversed(SLOTS):
        text_app.toolbar.click("Slot")
        text_app.slots.choose(number)


@pytest.mark.slot
@pytest.mark.requires("slot")
def test_tt16_clicking_slot_again_closes_list(text_app):
    """TT-16: click Slot twice -> the list closes."""
    text_app.toolbar.click("Slot")
    expect(text_app.slots.options.first).to_be_visible()
    text_app.toolbar.click("Slot")
    expect(text_app.slots.options.first).to_be_hidden()


# --- Project name (TP Rename Project) -------------------------------------------

@pytest.mark.project_name
def test_tt17_rename_cancel(text_app):
    """TT-17: Save is disabled until the name changes; Cancel keeps it."""
    old = text_app.project_name()
    text_app.name_box.open()
    assert not text_app.name_box.can_save(), "Save is enabled before anything was changed"
    text_app.name_box.field.fill("Not this name")
    text_app.name_box.cancel_button.click()
    expect(text_app.name_box.root).to_be_hidden()
    assert text_app.project_name() == old


@pytest.mark.project_name
def test_tt18_rename_and_save(text_app, text_language):
    """TT-18: a new name + Save -> saved under that name. (The Windows save
    window is replaced by a fake: pages/save_mock.py.)"""
    extension = f".{text_app.site.file_key}{text_language}"
    text_app.name_box.open()
    text_app.name_box.field.fill("Toolbar rename")
    assert text_app.name_box.can_save()
    save_mock.set_filename(text_app.page, "Toolbar rename" + extension)
    text_app.name_box.save_button.click()
    wait_until(lambda: save_mock.get_saved_files(text_app.page), 10, message="Nothing was saved")
    assert save_mock.get_calls(text_app.page)[0].get("suggestedName") == "Toolbar rename" + extension
    expect(text_app.page.locator(".project_saving_status")).to_have_text("Saved", timeout=10000)
    assert text_app.project_name() == "Toolbar rename"


# --- Build (TP Build) and Start / Stop (TP Start/ Stop) ---------------------------

@pytest.mark.build
@pytest.mark.requires("build")
def test_tt19_build_good_code(text_app, note):
    """TT-19: Build works with no Brain connected: it switches off, then on
    again, and finds no errors."""
    text_app.build()
    text_app.expect_nothing_open()
    assert text_app.problem_counts()["errors"] == 0


@pytest.mark.build
@pytest.mark.requires("build")
def test_tt20_build_bad_code_then_fix(text_app):
    """TT-20: wrong code -> "A compilation error has occured..."; OK closes
    it and the Errors tab counts them. Remove the code -> Build is clean."""
    text_app.editor.type_at_end("this is ( not code")
    text_app.build()
    expect(text_app.message_box).to_contain_text(re.compile("compilation error", re.I), timeout=15000)
    text_app.message_box.locator("button").click()
    text_app.expect_nothing_open()
    assert text_app.problem_counts()["errors"] > 0, "The Errors tab shows no errors"
    text_app.editor.delete_last_line()
    text_app.build()
    text_app.expect_nothing_open()
    assert text_app.problem_counts()["errors"] == 0, "Still errors after removing the wrong code"


@pytest.mark.not_connected
def test_tt21_start_stop_disabled(text_app, note):
    """TT-21: no Brain -> Start / Run and Stop are disabled, and clicking
    them does nothing."""
    state = {b: False for b in text_app.site.run_buttons(text=True)}
    text_app.toolbar.expect_state(**state)
    for b in state:
        text_app.toolbar.try_click_disabled(b)
    text_app.toolbar.expect_state(**state)
    text_app.expect_nothing_open()


@pytest.mark.not_connected
def test_tt22_brain_panel_shows_not_connected(text_app):
    """TT-22: the Brain panel offers to connect."""
    text_app.toolbar.click("Brain")
    expect(text_app.brain_panel.root).to_contain_text(re.compile("connect", re.I))


# --- Share (TP Share) ------------------------------------------------------------

@pytest.mark.share
def test_tt23_share_dialog_and_cancel(text_app, note):
    """TT-23: Name, Assignment, Notes, Cancel, Download; Cancel goes back
    to the same code."""
    text_app.toolbar.click("Share")
    expect(text_app.share.title).to_have_text("Share Project")
    expect(text_app.share.root.locator(".input_label")).to_have_text(["Name", "Assignment", "Notes"])
    expect(text_app.share.root.locator(".controls button")).to_have_text(["Cancel", "Download"])
    text_app.share.cancel()
    text_app.editor.expect_last_line(note)


@pytest.mark.share
def test_tt24_click_outside_closes(text_app):
    """TT-24: clicking an empty area closes the dialog."""
    text_app.toolbar.click("Share")
    expect(text_app.share.root).to_be_visible()
    text_app.page.mouse.click(300, 800)
    expect(text_app.share.root).to_be_hidden(timeout=5000)


@pytest.mark.share
def test_tt25_pdf_has_type_fields_and_all_code(text_app, text_language, note, tmp_path):
    """TT-25: the PDF says Python or C++, has every field, today's date and
    all the code -- checked by the first and last lines; "Success!" and
    Continue."""
    text_app.toolbar.click("Share")
    text_app.share.fill("Test Student", "Toolbar check", "Checking the share PDF")
    pdf = text_app.share.download()
    assert pdf.suggested_filename == "Test Student - Toolbar check.pdf"
    pdf.save_as(tmp_path / "share.pdf")
    expect(text_app.share.success).to_contain_text("Success!")
    text_app.share.finish()
    text = pdf_text(tmp_path / "share.pdf")
    first = {"python": "#region VEXcode Generated Robot Configuration",
             "cpp": "#pragma region VEXcode Generated Robot Configuration"}[text_language]
    for line in ("Student Name: Test Student", "Assignment: Toolbar check", "Notes: Checking the share PDF",
                 f"Project Type: { {'python': 'Python', 'cpp': 'C++'}[text_language] }",
                 f"Date: {datetime.date.today():%a %b %d %Y}", first, note):
        assert line in text, f"{line!r} isn't in the PDF:\n{text}"


# --- Feedback (TP Feedback) --------------------------------------------------------

@pytest.mark.feedback
def test_tt26_feedback_form(text_app, note):
    """TT-26: faces, message, email and diagnostics boxes work; X goes back
    to the same code. Nothing is sent."""
    text_app.toolbar.click("Feedback")
    form = text_app.feedback
    form.expect_open()
    for face, question in ((0, "Tell us what you liked"), (1, "Tell us what you disliked")):
        form.select_face(face)
        expect(form.root).to_contain_text(question)
    form.message.fill(MESSAGE)
    form.include_email.uncheck()
    expect(form.email).to_be_hidden()
    form.include_email.check()
    form.email.fill("tester@example.com")
    form.diagnostics.uncheck()
    form.diagnostics.check()
    expect(form.send_button).to_be_enabled()
    form.close()
    text_app.editor.expect_last_line(note)


@pytest.mark.feedback
def test_tt27_privacy_policy(text_app):
    """TT-27: Privacy Policy opens VEX's policy in a new tab."""
    text_app.toolbar.click("Feedback")
    with text_app.page.context.expect_page() as tab:
        text_app.feedback.privacy_link.click()
    expect(tab.value).to_have_url(re.compile(r"^https://www\.vexrobotics\.com/.*privacy-policy"), timeout=30000)


@pytest.mark.feedback
@pytest.mark.sends_feedback
def test_tt28_send_real_feedback(text_app, text_language, feedback_email):
    """TT-28: SENDS ONE REAL MESSAGE TO VEX from a text project (like
    TB-30)."""
    text_app.toolbar.click("Feedback")
    form = text_app.feedback
    form.select_face(0)
    form.message.fill(MESSAGE)
    form.email.fill(feedback_email)
    with text_app.page.expect_response(re.compile(r"vexcode\.cloud/api/slack"), timeout=60000) as reply:
        form.send()
    sent = reply.value.request.post_data or ""
    assert MESSAGE in sent and feedback_email in sent, "The message or email isn't in what was sent"
    assert reply.value.ok, f"The feedback server answered {reply.value.status}"
    expect(form.success_screen).to_contain_text("Your feedback was sent.")


# --- Languages (TP Translations) -----------------------------------------------------

@pytest.mark.localization
def test_tt29_language_keeps_code_and_slot(text_app, note):
    """TT-29: changing language (Arabic too) doesn't change the code, its
    direction or the slot, and the code can still be seen in English."""
    before = text_app.editor.text()
    left = text_app.editor.lines.bounding_box()["x"]
    if text_app.site.has("slot"):
        text_app.toolbar.click("Slot")
        text_app.slots.choose("4")
    for code in ("ar", "de", "ja", "en"):
        text_app.set_language(code)
        text_app.page.wait_for_timeout(500)
        assert text_app.editor.text() == before, f"The code was changed by {code}"
        if text_app.site.has("slot"):
            assert text_app.slots.current() == "4", f"The slot was changed by {code}"
    assert abs(text_app.editor.lines.bounding_box()["x"] - left) < 5, "The code isn't where it was"


@pytest.mark.localization
@pytest.mark.timeout(900)
def test_tt30_every_language_translated_and_fits(text_app):
    """TT-30: all 29 languages are listed; each one translates the toolbar
    and the Edit button, and every button fits a 1366-wide screen."""
    assert text_app.language_codes() == list(LANGUAGES)
    text_app.page.set_viewport_size({"width": 1366, "height": 768})
    problems = []
    for code in LANGUAGES:
        if code == "en":
            continue
        text_app.set_language(code)
        text_app.page.wait_for_timeout(300)
        words = text_app.toolbar.captions() + [text_app.edit_menu.button.inner_text().strip()]
        problems += [f"{code}: {w!r} is still in English"
                     for w in untranslated(code, (*text_app.site.text_buttons, "Edit"), words)]
        if text_app.toolbar.right_edge() > 1366:
            problems.append(f"{code}: runs off the screen ({text_app.toolbar.right_edge():.0f} px)")
    assert not problems, "\n".join(problems)


# --- Tutorials (TP Tutorials) ----------------------------------------------------------

@pytest.mark.tutorials
def test_tt31_tutorials_and_back(text_app, note):
    """TT-31: the list opens; Back goes back to the same code."""
    text_app.toolbar.click("Tutorials")
    expect(text_app.tutorials.cards.first).to_be_visible()
    text_app.tutorials.back()
    text_app.editor.expect_last_line(note)


@pytest.mark.tutorials
def test_tt32_tutorial_plays_and_closes(text_app):
    """TT-32: a tutorial's video plays; Close removes the window."""
    text_app.toolbar.click("Tutorials")
    text_app.tutorials.open_card(0)
    expect(text_app.tutorials.video).to_be_visible()
    refused = text_app.tutorials.video_refused()
    if refused:
        text_app.tutorials.close_window()
        pytest.skip(VIDEO_REFUSED)
    text_app.tutorials.play()
    wait_until(lambda: text_app.tutorials.playing_time() > 1, 20, message="The tutorial video didn't play")
    text_app.tutorials.close_window()


# --- Builds (GO only) --------------------------------------------------------------------

@pytest.mark.product_buttons
@pytest.mark.requires("builds")
def test_tt33_go_builds_opens_vex_page(text_app):
    """TT-33: GO's Builds opens a VEX page in a new tab."""
    with text_app.page.context.expect_page() as tab:
        text_app.toolbar.click("Builds")
    expect(tab.value).to_have_url(re.compile(r"^https://([\w-]+\.)*vex(robotics)?\.com/"), timeout=30000)
