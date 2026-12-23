"""
Feedback in a Blocks project. TM-25..TM-31, TM-40..TM-42.

Nothing is sent to VEX, except by the tests marked sends_feedback -- and
those are skipped unless VEX_SEND_FEEDBACK=1 (see README).
"""
import re

import pytest
from playwright.sync_api import expect

pytestmark = [pytest.mark.blocks, pytest.mark.feedback]

MESSAGE = "This is for testing the share functionality"
HAPPY, SAD = 0, 1


@pytest.fixture
def form(app):
    app.toolbar.click("Feedback")
    app.feedback.expect_open()
    return app.feedback


def test_tm25_opens_with_send_disabled(form):
    """TM-25: an empty form; both boxes ticked; SEND disabled."""
    expect(form.faces).to_have_count(2)
    expect(form.message).to_have_value("")
    expect(form.email).to_have_value("")
    expect(form.include_email).to_be_checked()
    expect(form.diagnostics).to_be_checked()
    expect(form.send_button).to_be_disabled()


def test_tm26_change_face(form):
    """TM-26: happy, then sad, then happy -> one is selected at a time, and
    the question follows it."""
    for face, question in ((HAPPY, "Tell us what you liked"), (SAD, "Tell us what you disliked"),
                           (HAPPY, "Tell us what you liked")):
        form.select_face(face)
        expect(form.faces.nth(face)).to_have_class(re.compile(r"(^|\s)selected(\s|$)"))
        expect(form.faces.nth(1 - face)).to_have_class(re.compile("notSelected"))
        expect(form.root).to_contain_text(question)


def test_tm27_send_needs_message_and_email(form):
    """TM-27: SEND needs a message, and an email while that box is ticked."""
    form.select_face(HAPPY)
    expect(form.send_button).to_be_disabled()
    form.message.fill(MESSAGE)
    expect(form.send_button).to_be_disabled()
    form.include_email.uncheck()
    expect(form.email).to_be_hidden()
    expect(form.send_button).to_be_enabled()
    form.message.fill("   ")
    expect(form.send_button).to_be_disabled()


def test_tm28_diagnostic_box(form):
    """TM-28: the diagnostic data box can be unticked and ticked."""
    form.diagnostics.uncheck()
    expect(form.diagnostics).not_to_be_checked()
    form.diagnostics.check()
    expect(form.diagnostics).to_be_checked()


def test_tm29_privacy_policy(app, form):
    """TM-29: Privacy Policy opens VEX's policy in a new tab."""
    with app.page.context.expect_page() as tab:
        form.privacy_link.click()
    expect(tab.value).to_have_url(re.compile(r"^https://www\.vexrobotics\.com/.*privacy-policy"), timeout=30000)


@pytest.mark.sends_feedback
def test_tm30_send_real_feedback(app, form, feedback_email):
    """TM-30: SENDS ONE REAL MESSAGE TO VEX. It has the message and your
    email, the server accepts it, and "Your feedback was sent" appears."""
    form.select_face(HAPPY)
    form.message.fill(MESSAGE)
    form.email.fill(feedback_email)
    with app.page.expect_response(re.compile(r"vexcode\.cloud/api/slack"), timeout=60000) as reply:
        form.send()
    sent = reply.value.request.post_data or ""
    assert MESSAGE in sent, "The message isn't in what was sent"
    assert feedback_email in sent, "The email address isn't in what was sent"
    assert reply.value.ok, f"The feedback server answered {reply.value.status}"
    expect(form.success_screen).to_contain_text("Your feedback was sent.")


def test_tm31_x_closes(app, form):
    """TM-31: X closes the panel, and the project is unchanged."""
    before = app.blocks()
    form.message.fill(MESSAGE)
    form.close()
    assert app.blocks() == before
    app.drag_block_in()


@pytest.mark.known_bug("SEND is enabled for an email that isn't an email address", sites=None)
@pytest.mark.parametrize("email", ["abc", "abc@example"])
def test_tm40_wrong_email_keeps_send_disabled(form, email):
    """TM-40: a message with a wrong email -> SEND stays disabled."""
    form.message.fill(MESSAGE)
    form.email.fill(email)
    form.page.wait_for_timeout(500)
    assert form.send_button.is_disabled(), f"SEND is enabled with the email {email!r}"


def test_tm41_sad_face(form):
    """TM-41: sad face -> its own question, and SEND can be clicked once the
    form is filled in. (Closed without sending.)"""
    form.select_face(SAD)
    expect(form.root).to_contain_text("Tell us what you disliked")
    form.message.fill(MESSAGE)
    form.email.fill("tester@example.com")
    expect(form.send_button).to_be_enabled()
    form.close()


@pytest.mark.sends_feedback
def test_tm42_failed_send_is_reported(app, form):
    """TM-42: sending fails (no internet) -> an error, not "sent", and the
    message is kept. The browser is offline from before SEND until it closes,
    so nothing should leave.

    Expected to FAIL when it's first run: VEXcode 4.68's code handles a
    failed send exactly like a successful one (read in the code 2026-12-23,
    not run)."""
    form.message.fill(MESSAGE)
    form.include_email.uncheck()
    app.page.context.set_offline(True)
    form.send()
    app.page.wait_for_timeout(8000)
    assert not form.success_screen.is_visible(), "VEXcode says the feedback was sent, but it wasn't"
    expect(form.message).to_have_value(MESSAGE)
