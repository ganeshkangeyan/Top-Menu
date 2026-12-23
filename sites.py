"""
Per-site settings for the toolbar suite: which buttons each VEXcode product
has, in order, in a Blocks and in a Python / C++ project.

Captured from the live sites with no Brain connected, 2026-12-23
(V5 / IQ / EXP 4.68, GO / 123 4.67).
"""
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse

# The language list (globe button), the same on every product.
LANGUAGES = ("ar", "id", "cs", "de", "en", "es", "es-419", "fr", "ga", "ko", "it", "lv", "lt", "hu-HU", "nl",
             "ja", "th", "pl", "pt", "ru", "fi", "sv", "vi", "tr", "uk-UA", "zh-CN", "zh-TW", "hi", "ml")

SLOTS = tuple(str(n) for n in range(1, 9))

# Edit menu of a Python / C++ project (the same on every product).
EDIT_ITEMS = ("Undo", "Redo", "Cut", "Copy", "Paste", "Font Increase", "Font Decrease", "Comments",
              "Find", "Find Next", "Find Previous", "Replace")


@dataclass(frozen=True)
class SiteConfig:
    key: str                          # short id: v5 / 123 / go / exp / iq
    product: str                      # e.g. "VEXcode V5"
    blocks_buttons: tuple             # captioned toolbar buttons, left to right
    text_buttons: tuple = ()          # the same in a Python / C++ project
    text_languages: tuple = ()        # "python", "cpp"
    language_dialog: bool = True      # New Text Project asks Python or C++
    project_type_choice: Optional[str] = None   # EXP also asks for a project type

    language_notice: bool = True      # "languages in preview" after changing language

    # Disabled while no Brain is connected.
    RUN_BUTTONS = ("Download", "Start", "Run", "Step", "Stop")

    def has(self, feature: str) -> bool:
        if feature == "text":
            return bool(self.text_languages)
        if feature in ("python", "cpp"):
            return feature in self.text_languages
        if feature == "language_notice":
            return self.language_notice
        if feature == "build":                       # compile a text project
            return "Build" in self.text_buttons
        return feature.capitalize() in self.blocks_buttons   # slot, builds, step

    @property
    def file_key(self) -> str:
        """Start of the file extension: .v5python, .gopython, ..."""
        return self.key

    def run_buttons(self, text: bool = False) -> tuple:
        return tuple(b for b in (self.text_buttons if text else self.blocks_buttons) if b in self.RUN_BUTTONS)

    @property
    def brain_button(self) -> str:
        return "Robot" if "Robot" in self.blocks_buttons else "Brain"


_LEFT = ("Tutorials", "Undo", "Redo", "Slot", "Controller", "Brain", "Download")
_LEFT_TEXT = ("Tutorials", "Slot", "Controller", "Brain", "Build")
_RIGHT = ("Stop", "Share", "Feedback")

SITES = {
    "codev5.vex.com": SiteConfig("v5", "VEXcode V5", (*_LEFT, "Start", *_RIGHT),
                                 (*_LEFT_TEXT, "Start", *_RIGHT), ("python", "cpp")),
    "code123.vex.com": SiteConfig("123", "VEXcode 123",
                                  ("Tutorials", "Undo", "Redo", "Robot", "Start", "Step", *_RIGHT)),
    "codego.vex.com": SiteConfig("go", "VEXcode GO",
                                 ("Tutorials", "Builds", "Undo", "Redo", "Brain", "Start", "Step", *_RIGHT),
                                 ("Tutorials", "Builds", "Brain", "Start", *_RIGHT), ("python",),
                                 language_dialog=False),
    "codeexp.vex.com": SiteConfig("exp", "VEXcode EXP", (*_LEFT, "Run", *_RIGHT),
                                  (*_LEFT_TEXT, "Run", *_RIGHT), ("python", "cpp"),
                                  project_type_choice="EXP Brain"),
    "codeiq.vex.com": SiteConfig("iq", "VEXcode IQ", (*_LEFT, "Start", *_RIGHT),
                                 (*_LEFT_TEXT, "Start", *_RIGHT), ("python", "cpp"),
                                 language_notice=False),      # none shown, 2026-12-24
}


def site_by_name(name: str) -> SiteConfig:
    """Look a site up by its short key ("v5", "123", "go", "exp", "iq")
    or its production host ("codev5.vex.com")."""
    name = name.strip().lower()
    for host, cfg in SITES.items():
        if name in (cfg.key, host):
            return cfg
    raise KeyError(f"Unknown site {name!r}. Use one of: {', '.join(c.key for c in SITES.values())}.")


def site_for_url(url: str, override: Optional[str] = None) -> SiteConfig:
    """Settings for the site at `url`. `override` (--site / VEX_SITE) names
    the product directly, for a test build whose URL doesn't show it;
    otherwise the product's production host or any subdomain of it
    (staging.codev5.vex.com) is recognised."""
    if override:
        return site_by_name(override)
    host = urlparse(url).hostname or ""
    for known, cfg in SITES.items():
        if host == known or host.endswith("." + known):
            return cfg
    keys = "|".join(c.key for c in SITES.values())
    raise KeyError(f"Can't tell which VEXcode product {host!r} is. For a test build, pass "
                   f"--site=<{keys}> (or set VEX_SITE).")
