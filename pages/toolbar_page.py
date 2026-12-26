"""
Page objects for VEXcode's top toolbar and the windows it opens.

Structure (confirmed live, 2026-12-23):
  - Button:        button.toolbar_btn with an .icon_caption (Slot: a
                   .dropdownmenu_label); enabled = has the class "active"
                   (there's no disabled / aria-disabled attribute)
  - Slot list:     #slot_menu.active .option, 1-8; current one in .slot_number
  - Brain panel:   .dropdownmenu_options.active
  - Tutorials:     .scene_wrapper with .tut_thumb_btn cards and a .back_btn;
                   a card opens .tutorial_window (Shrink / Close, <video>)
  - Share:         .vca_lightbox.active .prompt_window -- 3 fields, Cancel,
                   Download; then .share_alert_window "Success!"
  - Feedback:      a panel on the right, open while it has the class "active"
  - Edit menu:     #edit_menu (Python / C++ projects only, instead of the
                   Undo / Redo buttons)

Windows are found by class or id, never by their words, so the same page
objects work in every language.
"""
import re
import time

import pytest
from playwright.sync_api import Page, expect

from pages import save_mock
from pages.base_page import BasePage
from sign_in import open_page
from sites import EDIT_ITEMS, SiteConfig


def wait_until(check, timeout: float = 5.0, interval: float = 0.1, message: str = ""):
    """Call `check()` until it returns something truthy, or fail after
    `timeout` seconds. Returns that value."""
    end = time.monotonic() + timeout
    while True:
        last = check()
        if last:
            return last
        if time.monotonic() > end:
            raise AssertionError(message or f"Timed out after {timeout}s (last value: {last!r})")
        time.sleep(interval)


class Toolbar(BasePage):
    # caption -> CSS class, for buttons that have their own. By class, not
    # words, so they're found in every language.
    CLASSES = {
        "Tutorials": ".tool_tutorial", "Slot": ".slots", "Controller": ".controller_button",
        "Brain": ".brain_button", "Robot": ".brain_button", "Download": ".tool_download", "Build": ".tool_build",
        "Share": ".tool_share", "Feedback": ".tool_feedback",
    }

    def button(self, name: str):
        if name == "Stop":       # Step (GO, 123) has the same class; Stop is always last
            return self.page.locator("button.toolbar_btn.tool_pause").last
        if name in self.CLASSES:
            return self.page.locator(f"button.toolbar_btn{self.CLASSES[name]}")
        if name in ("Undo", "Redo"):     # same class; Undo is always first
            return self.page.locator("button.tool_edit").nth(0 if name == "Undo" else 1)
        return self.page.locator("button.toolbar_btn:visible").filter(
            has=self.page.locator(".icon_caption", has_text=re.compile(rf"^\s*{re.escape(name)}\s*$", re.I)))

    def captions(self) -> list:
        """The words under the toolbar buttons, left to right."""
        return self.page.evaluate("""() => [...document.querySelectorAll('.topmenu button.toolbar_btn')]
            .filter(b => b.getClientRects().length)
            .map(b => b.querySelector('.icon_caption, .dropdownmenu_label'))
            .filter(Boolean).map(c => [c.getBoundingClientRect().left, c.textContent.trim()])
            .sort((a, b) => a[0] - b[0]).map(p => p[1])""")

    def is_enabled(self, name: str) -> bool:
        return "active" in (self.button(name).get_attribute("class") or "").split()

    def expect_state(self, **state):
        """expect_state(Undo=True, Redo=False)"""
        wait_until(lambda: {n: self.is_enabled(n) for n in state} == state, 5,
                   message=f"Expected enabled={state}, got { {n: self.is_enabled(n) for n in state} }")

    def click(self, name: str):
        assert self.is_enabled(name), f"Toolbar {name} is disabled"
        self.highlight_and_click(self.button(name), pause_ms=200)
        self.page.wait_for_timeout(300)

    def try_click_disabled(self, name: str):
        """Click where a disabled button is, as a user would."""
        b = self.button(name).bounding_box()
        self.page.mouse.click(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        self.page.wait_for_timeout(500)

    def right_edge(self) -> float:
        """Right edge of the last button (px) -- compare with the window."""
        return self.page.evaluate("""() => Math.max(...[...document.querySelectorAll('.topmenu button.toolbar_btn')]
            .filter(b => b.getClientRects().length).map(b => b.getBoundingClientRect().right))""")


class SlotList(BasePage):
    @property
    def root(self):
        return self.page.locator("#slot_menu.active")

    @property
    def options(self):
        return self.root.locator(".option")

    def current(self) -> str:
        return self.page.locator(".slot_number").inner_text().strip()

    def choose(self, number: str):
        self.options.filter(has_text=re.compile(rf"^\s*{number}\s*$")).click()
        expect(self.page.locator(".slot_number")).to_have_text(number, timeout=5000)


class BrainPanel(BasePage):
    @property
    def root(self):
        return self.page.locator(".dropdownmenu_options.active:not(#slot_menu):visible")


class Tutorials(BasePage):
    @property
    def screen(self):
        return self.page.locator(".scene_wrapper:has(.tut_thumb_btn)")

    @property
    def cards(self):
        return self.page.locator(".tut_thumb_btn")

    @property
    def window(self):
        return self.page.locator(".tutorial_window")

    @property
    def video(self):
        return self.window.locator("video")

    @property
    def _window_buttons(self):
        return self.window.locator(".handle button")    # Tutorials, Shrink/Expand, Close

    @property
    def size_button(self):
        return self._window_buttons.nth(1)

    def back(self):
        self.page.locator(".scene_wrapper button.back_btn:visible").first.click()
        expect(self.cards.first).to_be_hidden(timeout=5000)

    def open_card(self, n: int = 0):
        self.cards.nth(n).click()
        expect(self.window).to_be_visible(timeout=5000)

    def close_window(self):
        self._window_buttons.last.click()
        expect(self.window).to_be_hidden(timeout=5000)

    def video_refused(self) -> bool:
        """True if the site refused the video file (Cloudflare answers 403 to
        an automated browser -- seen on V5, 2026-12-23; people get it)."""
        self.page.wait_for_timeout(3000)
        return self.video.evaluate("v => v.networkState === 3 && v.readyState === 0")   # NO_SOURCE

    def play(self):
        """Click the picture, like a user. (The browser's own video controls
        aren't in the page, so the Play triangle can't be found directly.)"""
        self.video.click()

    def playing_time(self) -> float:
        return self.video.evaluate("v => v.paused ? 0 : v.currentTime")


class ShareDialog(BasePage):
    @property
    def root(self):
        return self.page.locator(".vca_lightbox.active .prompt_window")

    @property
    def title(self):
        return self.root.locator(".promptTitle")

    @property
    def name(self):
        return self.root.locator("input").nth(0)

    @property
    def assignment(self):
        return self.root.locator("input").nth(1)

    @property
    def notes(self):
        return self.root.locator("textarea")

    @property
    def success(self):
        return self.page.locator(".share_alert_window")

    def fill(self, name: str, assignment: str, notes: str):
        self.name.fill(name)
        self.assignment.fill(assignment)
        self.notes.fill(notes)

    def cancel(self):
        self.root.locator("button.accessible_grey").click()
        expect(self.root).to_be_hidden(timeout=5000)

    def download(self):
        """Click Download and wait for the PDF ("This may take a minute")."""
        with self.page.expect_download(timeout=120000) as d:
            self.root.locator("button.blue").click()
        return d.value

    def finish(self):
        self.success.locator("button").click()
        expect(self.success).to_be_hidden(timeout=5000)


class FeedbackForm(BasePage):
    """Nothing here clicks SEND except send(), which only the tests marked
    sends_feedback use."""

    @property
    def root(self):
        # The inner panel; it keeps its place in the page when closed, only
        # the "active" class goes.
        return self.page.locator("div.active:has(h3.feedbackHeader)").last

    def is_open(self) -> bool:
        return self.page.locator("div.active:has(h3.feedbackHeader)").count() > 0

    @property
    def heading(self):
        return self.page.locator("h3.feedbackHeader")

    @property
    def faces(self):
        return self.page.locator("h3.feedbackHeader + ul li")

    def select_face(self, n: int):
        """0 happy, 1 sad. The other face is hidden while one is selected, so
        clear the choice first (click it again), like a user does."""
        for i in range(2):
            if i != n and re.search(r"(^|\s)selected", self.faces.nth(i).get_attribute("class") or ""):
                self.faces.nth(i).click()
        self.faces.nth(n).click()

    @property
    def message(self):
        return self.root.locator("textarea[name=message]")

    @property
    def include_email(self):
        return self.root.locator("#includeEmail")

    @property
    def email(self):
        return self.root.locator("input[name=emailAddress]")

    @property
    def diagnostics(self):
        return self.root.locator("#debugInfo")

    @property
    def send_button(self):
        return self.root.locator(".showContent > button")

    @property
    def privacy_link(self):
        return self.root.locator("a.footerBtns")

    @property
    def success_screen(self):
        return self.page.locator(".showSuccessScreen")

    def expect_open(self):
        expect(self.root).to_be_visible(timeout=5000)

    def close(self):
        self.root.locator("div.close:has(svg.closeBtn)").click()
        wait_until(lambda: not self.is_open(), 5, message="The Feedback panel didn't close")

    def send(self):
        self.send_button.click()


class CodeEditor(BasePage):
    """The Python / C++ editor (Monaco)."""
    COMMENT = {"python": "# ", "cpp": "// "}

    @property
    def lines(self):
        return self.page.locator(".monaco-editor .view-lines").first

    def text(self) -> str:
        """The lines on screen, top to bottom (Monaco keeps them in the page
        in another order, and draws spaces as no-break spaces)."""
        return self.page.evaluate("""() => [...document.querySelectorAll('.monaco-editor .view-lines .view-line')]
            .map(l => [parseFloat(l.style.top), l.textContent.replace(/\\u00a0/g, ' ')])
            .sort((a, b) => a[0] - b[0]).map(p => p[1]).join('\\n')""")

    def last_line(self) -> str:
        """The last line that isn't empty."""
        return [l for l in self.text().split("\n") if l.strip()][-1].strip()

    def expect_last_line(self, line: str, why: str = ""):
        wait_until(lambda: self.last_line() == line, 5, message=f"{why} Last line is {self.last_line()!r}, expected {line!r}")

    def font_size(self) -> float:
        return self.page.locator(".monaco-editor .view-line").first.evaluate("l => parseFloat(getComputedStyle(l).fontSize)")

    def delete_last_line(self):
        self.lines.click()
        for keys in ("Control+End", "Shift+Home", "Delete"):
            self.page.keyboard.press(keys)

    def type_at_end(self, line: str):
        self.lines.click()
        self.page.keyboard.press("Control+End")
        self.page.keyboard.type("\n" + line)
        wait_until(lambda: line in self.text(), 5, message=f"{line!r} didn't appear in the editor")
        self.page.wait_for_timeout(500)


class EditMenu(BasePage):
    @property
    def button(self):
        return self.page.locator("#dropdown_menu_edit_menu button")

    @property
    def root(self):
        return self.page.locator("#edit_menu.active")

    def open(self):
        self.button.click()
        expect(self.root).to_be_visible(timeout=5000)

    def items(self) -> list:
        return self.root.evaluate("""m => [...m.querySelectorAll('.option .label')]
            .map(l => (l.querySelector('p') || l).textContent.trim())""")

    def choose(self, item: str):
        """By position in EDIT_ITEMS, so it works in every language."""
        self.open()
        self.root.locator(":scope > .option").nth(EDIT_ITEMS.index(item)).click()
        self.page.wait_for_timeout(500)

    def choose_comment(self, item: str):
        """Edit > Comments > Add / Remove / Toggle Line Comment."""
        self.choose("Comments")
        self.root.locator(".submenu .option").nth(("Add", "Remove", "Toggle").index(item)).click()
        self.page.wait_for_timeout(500)


class FindBox(BasePage):
    """The editor's own Find / Replace box (top right of the code)."""

    @property
    def root(self):
        return self.page.locator(".find-widget.visible")

    @property
    def find_field(self):
        return self.root.locator("[aria-label=Find]:is(textarea, input)")

    @property
    def replace_field(self):
        return self.root.locator("[aria-label=Replace]:is(textarea, input)")

    def count(self) -> str:
        """e.g. "1 of 2" or "No results"."""
        return self.root.locator(".matchesCount").inner_text().strip()

    def expect_count(self, text: str):
        expect(self.root.locator(".matchesCount")).to_have_text(text, timeout=5000)

    def highlighted(self) -> int:
        return self.page.locator(".monaco-editor .findMatch, .monaco-editor .currentFindMatch").count()


class ProjectNameBox(BasePage):
    """The box under the project name: a name, Cancel and Save."""

    @property
    def root(self):
        return self.page.locator("#project_name_field.active")

    @property
    def field(self):
        return self.root.locator("input")

    @property
    def cancel_button(self):
        return self.root.locator(".controls button").first

    @property
    def save_button(self):
        return self.root.locator(".controls button").last

    def open(self):
        self.page.locator(".project_name_wrapper").click()
        expect(self.root).to_be_visible(timeout=5000)

    def can_save(self) -> bool:
        return "active" in (self.save_button.get_attribute("class") or "").split()


class VEXcode(BasePage):
    """The app: loading, languages, projects and the Blocks workspace."""

    def __init__(self, page: Page, site: SiteConfig):
        super().__init__(page)
        self.site = site
        self._attach(page)

    def _attach(self, page: Page):
        self.page = page
        self.toolbar = Toolbar(page)
        self.slots = SlotList(page)
        self.brain_panel = BrainPanel(page)
        self.tutorials = Tutorials(page)
        self.share = ShareDialog(page)
        self.feedback = FeedbackForm(page)
        self.editor = CodeEditor(page)
        self.edit_menu = EditMenu(page)
        self.find_box = FindBox(page)
        self.name_box = ProjectNameBox(page)

    # --- Loading ---------------------------------------------------------
    def open(self, url: str = "/"):
        save_mock.install(self.page)
        open_page(self.page, url)
        return self._wait_until_ready()

    def _wait_until_ready(self):
        self.wait_until_loaded()
        # A fresh browser always gets the What's New popup, sometimes many
        # seconds late. VEXcode writes "<product>version" to local storage
        # when it shows it; wait for that and let the auto-close handler shut
        # it, so it can't cover something mid-test.
        try:
            self.page.wait_for_function(
                "() => Object.keys(localStorage).some(k => /version$/i.test(k))", timeout=30000)
            expect(self.whats_new_popup).to_be_hidden(timeout=15000)
        except Exception:
            pass
        self.page.wait_for_function("() => window.Blockly && Blockly.getMainWorkspace()", timeout=30000)
        self.page.wait_for_timeout(500)
        return self

    def reopen(self):
        """Open VEXcode again in a new tab of the same browser and close the
        old one. Saved settings carry over; an unsaved project doesn't. If
        Cloudflare asks for its security check, the test is skipped, never
        worked around."""
        url, old = self.page.url.split("#")[0], self.page
        self._attach(self.page.context.new_page())
        save_mock.install(self.page)
        self.page.goto(url, timeout=60000)
        check = self.page.get_by_role("heading", name="Performing security verification")
        expect(check.or_(self.page.get_by_text("File", exact=True)).first).to_be_visible(timeout=60000)
        if check.is_visible():
            pytest.skip("Cloudflare asked for its security check on the second visit. A test must not get "
                        "around that -- check this case by hand")
        self._wait_until_ready()
        old.close()

    def expect_nothing_open(self):
        expect(self.page.locator(".vca_lightbox.active:visible")).to_have_count(0, timeout=5000)

    # --- Languages -------------------------------------------------------
    @property
    def notice(self):
        """The one-time "languages in preview" notice."""
        return self.page.locator(".vca_lightbox.active .alert_window_2")

    def language_codes(self) -> list:
        return self.page.locator("div.language_selector select option").evaluate_all("o => o.map(x => x.value)")

    def language(self) -> str:
        return self.page.locator("div.language_selector select").input_value()

    def set_language(self, code: str, close_notice: bool = True):
        # The list lies invisibly over the globe button, hence force.
        self.page.locator("div.language_selector select").select_option(code, force=True)
        if not close_notice:
            return
        try:
            self.notice.wait_for(state="visible", timeout=2500)
        except Exception:
            return    # English, and a few others, show no notice
        self.close_notice()

    def close_notice(self):
        self.notice.locator("button.action_btn").click()
        expect(self.notice).to_be_hidden(timeout=5000)
        self.page.wait_for_timeout(300)

    # --- Projects --------------------------------------------------------
    def project_name(self) -> str:
        return self.page.locator(".project_name_wrapper .tic > div").first.inner_text().strip()

    def save(self):
        """Ctrl+S; the Windows save window is replaced by a fake."""
        self.page.keyboard.press("Control+s")
        wait_until(lambda: any(f["content"] for f in save_mock.get_saved_files(self.page)), 10,
                   message="Ctrl+S saved nothing")

    def _file_menu(self, text: str):
        self.page.locator("#top_menu_file_button").click()
        self.page.locator("#file_menu .option").filter(has_text=text).first.click()

    def start_text_project(self, language: str):
        """File > New Text Project, following the product's own steps."""
        self._file_menu("New Text Project")
        dialog = self.page.locator(".prompt_window")
        if self.site.language_dialog:
            dialog.get_by_role("button", name={"python": "Python", "cpp": "C++"}[language], exact=True).click()
        if self.site.project_type_choice:
            dialog.get_by_role("button", name=self.site.project_type_choice, exact=True).click()
        expect(self.page.locator(".monaco-editor").first).to_be_visible(timeout=15000)
        self.page.wait_for_timeout(1000)

    def start_blocks_project(self):
        self._file_menu("New Blocks Project")
        if self.site.project_type_choice:
            self.page.locator(".prompt_window").get_by_role(
                "button", name=self.site.project_type_choice, exact=True).click()
        expect(self.toolbar.button("Undo")).to_be_visible(timeout=15000)
        self.page.wait_for_function("() => Blockly.getMainWorkspace().getAllBlocks(false).length > 0", timeout=15000)

    # --- Build (text projects) -------------------------------------------
    def build(self):
        """Click Build, answer "No" to "Would you like to save your
        project?", and wait until it has finished."""
        self.toolbar.click("Build")
        box = self.page.locator(".vca_lightbox.active")
        expect(box).to_be_visible(timeout=5000)
        box.get_by_text("No", exact=True).click()
        try:
            wait_until(lambda: not self.toolbar.is_enabled("Build"), 3)
        except AssertionError:
            pass      # already finished
        wait_until(lambda: self.toolbar.is_enabled("Build"), 90, message="Build didn't finish in 90 s")
        self.page.wait_for_timeout(1000)

    @property
    def message_box(self):
        """An alert with one OK button, e.g. "A compilation error..."."""
        return self.page.locator(".vca_lightbox.active .alert_window_2")

    def problem_counts(self) -> dict:
        """{"warnings": n, "errors": n} from the Errors tab under the code."""
        numbers = self.page.evaluate("""() => {
            const tabs = [...document.querySelectorAll('div, button, span')]
                .filter(e => e.getClientRects().length && /^\\s*\\D+\\s*\\d+\\s*\\d+\\s*$/.test(e.textContent)
                             && /Errors/.test(e.textContent));
            if (!tabs.length) return null;
            const walk = document.createTreeWalker(tabs[tabs.length - 1], NodeFilter.SHOW_TEXT), out = [];
            while (walk.nextNode()) if (/^\\s*\\d+\\s*$/.test(walk.currentNode.data)) out.push(walk.currentNode.data);
            return out;
        }""")
        assert numbers and len(numbers) == 2, f"Can't read the Errors tab: {numbers}"
        warnings, errors = numbers
        return {"warnings": int(warnings), "errors": int(errors)}

    # --- Blocks workspace -------------------------------------------------
    def blocks(self) -> list:
        """Every block: [{id, type, x, y}] in workspace coordinates."""
        return self.page.evaluate("""() => Blockly.getMainWorkspace().getAllBlocks(true).map(b => {
            const p = b.getRelativeToSurfaceXY();
            return {id: b.id, type: b.type, x: Math.round(p.x), y: Math.round(p.y)};
        })""")

    def block_ids(self) -> set:
        return {b["id"] for b in self.blocks()}

    def wait_blocks(self, ids: set, message: str):
        wait_until(lambda: self.block_ids() == ids, 5, message=message)

    def _workspace_area(self) -> dict:
        """The part of the workspace not covered by the toolbox (px)."""
        return self.page.evaluate("""() => {
            const w = document.querySelector('.blocklySvg').getBoundingClientRect();
            const f = document.querySelector('.blocklyFlyout').getBoundingClientRect();
            const rtl = Blockly.getMainWorkspace().RTL;
            return rtl ? {left: w.left, right: Math.min(w.right, f.left), top: w.top, bottom: w.bottom}
                       : {left: Math.max(w.left, f.right), right: w.right, top: w.top, bottom: w.bottom};
        }""")

    def is_right_to_left(self) -> bool:
        return self.page.evaluate("() => !!Blockly.getMainWorkspace().RTL")

    def hidden_blocks(self) -> list:
        """Top-level blocks lying (even partly) behind the toolbox or off
        screen: [{type, left, right}] with the free area for the message."""
        area = self._workspace_area()
        rects = self.page.evaluate("""() => Blockly.getMainWorkspace().getTopBlocks(true).map(b => {
            const r = b.getSvgRoot().getBoundingClientRect();
            return {type: b.type, left: Math.round(r.left), right: Math.round(r.right)};
        })""")
        return [{**r, "visible_from": round(area["left"]), "visible_to": round(area["right"])}
                for r in rects if r["left"] < area["left"] - 2 or r["right"] > area["right"] + 2]

    def drag_block_in(self, spot=(0.5, 0.35), nth: int = 0) -> str:
        """Drag the `nth` visible stack block from the toolbox to `spot`
        (fractions of the free workspace) with the mouse. Returns its id.
        (Creating it through Blockly's API would skip the undo history.)"""
        before = self.block_ids()
        found = self.page.evaluate("""() => {
            const area = document.querySelector('.blocklyFlyout').getBoundingClientRect();
            return Blockly.getMainWorkspace().getFlyout().getWorkspace().getTopBlocks(true)
                .filter(b => b.previousConnection && !b.outputConnection)
                .map(b => b.getSvgRoot().getBoundingClientRect())
                .filter(r => r.top >= area.top && r.bottom <= area.bottom && r.width > 0)
                .map(r => ({x: r.left + 8, y: r.top + Math.min(12, r.height / 2)}));
        }""")
        assert found, "Test setup: no draggable block visible in the toolbox"
        src, a = found[nth % len(found)], self._workspace_area()
        x = a["left"] + 20 + (a["right"] - a["left"] - 100) * spot[0]
        y = a["top"] + 20 + (a["bottom"] - a["top"] - 60) * spot[1]
        self.page.mouse.move(src["x"], src["y"])
        self.page.mouse.down()
        self.page.mouse.move(src["x"] + 40, src["y"] + 10, steps=5)
        self.page.mouse.move(x, y, steps=15)
        self.page.mouse.up()
        wait_until(lambda: self.block_ids() - before, 5, message="Dragging from the toolbox didn't add a block")
        self.page.wait_for_timeout(300)
        new = self.block_ids() - before
        return self.page.evaluate("(ids) => Blockly.getMainWorkspace().getTopBlocks(true)"
                                  ".map(b => b.id).find(id => ids.includes(id))", list(new))
