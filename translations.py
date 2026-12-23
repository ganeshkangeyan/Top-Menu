"""
Toolbar words that are the same as in English in some languages.

TM-33 / TT-30 fail when a word that isn't listed here is still in English, so
a label that loses its translation is noticed. Being listed doesn't mean the
translation is right: words marked "ask" look like missing translations and
need a translator's (VEX's) answer.
"""
SAME_AS_ENGLISH = {
    "cs": ("Robot", "Slot", "Start"),
    "de": ("Slot", "Start"),
    "es": ("Robot",),
    "es-419": ("Robot",),
    "fi": ("Stop",),
    "fr": ("Robot",),
    "ga": ("Stop",),
    "hu-HU": ("Robot", "Stop",),
    "id": ("Robot",),
    "it": ("Robot", "Feedback",),
    "lt": ("Stop",),
    "nl": ("Robot", "Download", "Stop", "Feedback"),
    "pl": ("Robot", "Start",),
    "pt": ("Feedback",),
    "ru": ("Brain",),              # ask: not even in Russian letters
    "sv": ("Robot", "Start", "Feedback"),
    "tr": ("Robot",),
}


def untranslated(code: str, english: tuple, shown: list) -> list:
    """Words in `shown` that equal the English word in the same place and
    aren't listed above."""
    return [w for e, w in zip(english, shown)
            if w.lower() == e.lower() and e not in SAME_AS_ENGLISH.get(code, ())]
