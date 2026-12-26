"""Share in a Blocks project. TB-19..TB-24, TB-43, TB-44.
Share only downloads a PDF -- it sends nothing."""
import datetime

import pytest
from playwright.sync_api import expect

from pages.pdf import pdf_image_count, pdf_text

pytestmark = [pytest.mark.blocks, pytest.mark.share]

NAME, ASSIGNMENT, NOTES = "Test Student", "Toolbar check", "Checking the share PDF"


def test_tb19_share_dialog(app):
    """TB-19: Name, Assignment and Notes, all empty; Cancel and Download on."""
    app.toolbar.click("Share")
    expect(app.share.title).to_have_text("Share Project")
    expect(app.share.root.locator(".input_label")).to_have_text(["Name", "Assignment", "Notes"])
    for field in (app.share.name, app.share.assignment, app.share.notes):
        expect(field).to_have_value("")
    buttons = app.share.root.locator(".controls button")
    expect(buttons).to_have_text(["Cancel", "Download"])
    assert all("active" in c.split() for c in buttons.evaluate_all("b => b.map(x => x.className)"))


def test_tb20_cancel(app):
    """TB-20: Cancel closes the dialog, and nothing is downloaded."""
    downloads = []
    app.page.on("download", downloads.append)
    before = app.blocks()
    app.toolbar.click("Share")
    app.share.fill(NAME, ASSIGNMENT, NOTES)
    app.share.cancel()
    app.page.wait_for_timeout(1500)
    assert not downloads
    assert app.blocks() == before


def test_tb21_click_outside_closes(app):
    """TB-21: clicking outside the dialog closes it."""
    app.toolbar.click("Share")
    expect(app.share.root).to_be_visible()
    app.page.mouse.click(300, 800)
    expect(app.share.root).to_be_hidden(timeout=5000)


def test_tb22_tb23_download_and_continue(app, tmp_path):
    """TB-22: fill in and Download -> a PDF named after the fields.
    TB-23: "Success!" appears; Continue closes it."""
    app.toolbar.click("Share")
    app.share.fill(NAME, ASSIGNMENT, NOTES)
    pdf = app.share.download()
    assert pdf.suggested_filename == f"{NAME} - {ASSIGNMENT}.pdf"
    expect(app.share.success).to_contain_text("Success!")
    app.share.finish()
    app.expect_nothing_open()


def test_tb24_pdf_contents(app, tmp_path):
    """TB-24: the PDF has every field, the project's name and type, today's
    date, and pictures of the blocks."""
    app.drag_block_in()
    app.toolbar.click("Share")
    app.share.fill(NAME, ASSIGNMENT, NOTES)
    app.share.download().save_as(tmp_path / "share.pdf")
    text = pdf_text(tmp_path / "share.pdf")
    today = datetime.date.today()
    for line in (f"Student Name: {NAME}", f"Assignment: {ASSIGNMENT}", f"Notes: {NOTES}",
                 f"Project Name: {app.project_name()}", "Project Type: Blocks",
                 f"Date: {today:%a %b %d %Y}"):
        assert line in text, f"{line!r} isn't in the PDF:\n{text}"
    assert pdf_image_count(tmp_path / "share.pdf") > 0, "No picture of the blocks in the PDF"


def test_tb43_share_with_empty_fields(app, tmp_path):
    """TB-43: leave every field empty -> a PDF is still downloaded."""
    app.toolbar.click("Share")
    app.share.download().save_as(tmp_path / "share.pdf")
    expect(app.share.success).to_be_visible()
    assert "Project Type: Blocks" in pdf_text(tmp_path / "share.pdf")


@pytest.mark.localization
@pytest.mark.known_bug("Arabic / Japanese text comes out as wrong letters in the Share PDF", sites=None)
@pytest.mark.parametrize("code, name", [("ar", "طالب"), ("ja", "学生")])
def test_tb44_pdf_in_other_alphabets(app, tmp_path, code, name):
    """TB-44: Arabic / Japanese text typed into Share is readable in the PDF.
    (V5 4.68: it isn't, and neither are the PDF's own labels. The PDF only
    has fonts for Western letters.)"""
    app.set_language(code)
    app.toolbar.click("Share")
    app.share.fill(name, name, name)
    app.share.download().save_as(tmp_path / "share.pdf")
    text = pdf_text(tmp_path / "share.pdf")
    assert name in text or name[::-1] in text, f"{name!r} can't be read in the PDF:\n{text}"
