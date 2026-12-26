# Top toolbar — test cases

TB = toolbar, Blocks project. TT = toolbar, text project. (TB cases were called TM until 25 December 2026; the Tools menu suite has its own TM cases.)

No Brain is connected in any case. "All" = V5, IQ, EXP, GO and 123.

## Blocks projects (TB-01 to TB-47)

| ID | Test | Expected result | Products |
|---|---|---|---|
| TB-01 | New project | The product's own buttons show, in order; Undo and Redo are disabled | All |
| TB-02 | Add a block, Undo | The block is gone | All |
| TB-03 | Undo, Redo | The same block is back in the same place | All |
| TB-04 | Undo, then add another block | Redo is disabled | All |
| TB-05 | Open Slot | 1 to 8; slot 1 is chosen | V5, IQ, EXP |
| TB-06 | Choose each slot | The toolbar shows it; the list closes | V5, IQ, EXP |
| TB-07 | Click Slot twice | The list closes; the slot is unchanged | V5, IQ, EXP |
| TB-08 | Choose slot 5, save | The saved file has slot 5 | V5, IQ, EXP |
| TB-09 | Open Tutorials | Every tutorial has a name; none is listed twice | All |
| TB-10 | Tutorials > Back | The same blocks | All |
| TB-11 | Open a tutorial | A window with its video | All |
| TB-12 | Click the video | It plays | All |
| TB-13 | Shrink, Expand | The window gets smaller, then goes back | All |
| TB-14 | Close | The window is gone; the workspace works | All |
| TB-15 | Open the Brain (123: Robot) panel | It offers to connect | All |
| TB-16 | Download, Start / Run, Step, Stop | Disabled | All |
| TB-17 | Click them after adding a block | Still disabled; nothing happens | All |
| TB-18 | Ctrl+Enter, Ctrl+E | Nothing happens | All |
| TB-19 | Open Share | Name, Assignment, Notes; Cancel and Download enabled | All |
| TB-20 | Share > Cancel | Closed; nothing downloaded | All |
| TB-21 | Click outside Share | Closed | All |
| TB-22 | Fill in, Download | A PDF named after the fields | All |
| TB-23 | After the download | "Success!"; Continue closes it | All |
| TB-24 | Read the PDF | Fields, project name and type, today's date, picture of the blocks | All |
| TB-25 | Open Feedback | Empty form; SEND disabled | All |
| TB-26 | Change the face | One face at a time; the question follows it | All |
| TB-27 | Fill in step by step | SEND needs a message, and an email while that box is ticked | All |
| TB-28 | Diagnostic data box | Can be unticked and ticked | All |
| TB-29 | Privacy Policy | VEX's policy in a new tab | All |
| TB-30 | **SEND (switched off)** | The message and your email are sent and accepted | All |
| TB-31 | Feedback > X | Closed; the project is unchanged | All |
| TB-32 | Open the language list | 29 languages; English chosen | All |
| TB-33 | Choose each language | Toolbar, Share and Feedback are translated | All |
| TB-34 | Choose a preview language | A notice; OK closes it | V5, EXP, GO, 123 |
| TB-35 | Change language with blocks | Blocks, slot and name unchanged | All |
| TB-36 | English > Arabic > English | The blocks can still be seen | All |
| TB-37 | Choose German, open VEXcode again | Still German | All |
| TB-38 | Every language, 1366-wide screen | Every button fits | All |
| TB-39 | Undo, Redo, Slot, Tutorials in German | They work | All |
| TB-40 | Feedback with a wrong email | SEND stays disabled | All |
| TB-41 | Sad face | Its own question; SEND can be used (not clicked) | All |
| TB-42 | **SEND with no internet (switched off)** | An error, and the message is kept | All |
| TB-43 | Share with empty fields | A PDF is still downloaded | All |
| TB-44 | Arabic / Japanese text in Share | Readable in the PDF | All |
| TB-45 | Builds | A VEX page in a new tab | GO |
| TB-46 | Step | Disabled | GO, 123 |
| TB-47 | Try to reach the feedback server | Blocked, so no test can message VEX | All |

## Python and C++ projects (TT-01 to TT-34)

Each case runs in Python and in C++ on V5, IQ and EXP, and in Python on GO. 123 has no text projects.
"Testpad" is the section of script 711, "Text Editor".

| ID | Test | Expected result | Testpad | Same as Blocks |
|---|---|---|---|---|
| TT-01 | New text project | Edit appears; no Undo / Redo buttons; Build instead of Download | — | TB-01 |
| TT-02 | Open Edit | 12 items, in order | Edit Menu | Text only |
| TT-03 | Edit > Undo, Redo | The typed line goes, then comes back | — | TB-02, TB-03 |
| TT-04 | Ctrl+Z, Ctrl+Y | The same | — | — |
| TT-05 | Edit > Cut, Paste | The line goes, then comes back | Edit Menu | Text only |
| TT-06 | Edit > Copy, Paste | The line is there twice | Edit Menu | Text only |
| TT-07 | Ctrl+X, Ctrl+C, Ctrl+V | The same with keys | Edit Menu | Text only |
| TT-08 | Font Increase, Decrease | Bigger, then smaller | Edit Menu | Text only |
| TT-09 | Ctrl+Up, Ctrl+Down | The same with keys | Edit Menu | Text only |
| TT-10 | Change the font, open VEXcode again | The size is kept | Edit Menu | Text only |
| TT-11 | Comments > Remove, Add | `#` or `//` goes, then comes back | Edit Menu | Text only |
| TT-12 | Comments > Toggle, twice | Off, then on | Edit Menu | Text only |
| TT-13 | Find, Find Next, Find Previous | All matches highlighted; one selected at a time | Edit Menu | Text only |
| TT-14 | Replace | Each Enter replaces one | Edit Menu | Text only |
| TT-15 | Choose each slot (V5, IQ, EXP) | 1 to 8; the toolbar shows it | Top Menu Slot | TB-05, TB-06 |
| TT-16 | Click Slot twice (V5, IQ, EXP) | The list closes | Top Menu Slot | TB-07 |
| TT-17 | Rename > Cancel | Save disabled at first; the name is kept | Rename Project | Text only |
| TT-18 | Rename > Save | Saved under the new name | Rename Project | Text only |
| TT-19 | Build good code (V5, IQ, EXP) | The button goes off and on; 0 errors | Build | Text only |
| TT-20 | Build wrong code, then fix it (V5, IQ, EXP) | A message and errors in the Errors tab; then 0 errors | Build | Text only |
| TT-21 | Start / Run, Stop | Disabled | Start/ Stop | TB-16, TB-17 |
| TT-22 | Open the Brain panel | It offers to connect | — | TB-15 |
| TT-23 | Share, then Cancel | 3 fields, 2 buttons; the same code | Share | TB-19, TB-20 |
| TT-24 | Click outside Share | Closed | Share | TB-21 |
| TT-25 | Share > Download | The PDF has the type, fields, date, and the first and last code lines | Share | TB-22 to TB-24 |
| TT-26 | Feedback form, then X | Everything can be filled in; the same code | Feedback | TB-25 to TB-28, TB-31 |
| TT-27 | Privacy Policy | VEX's policy in a new tab | Feedback | TB-29 |
| TT-28 | **SEND (switched off)** | The message and your email are sent and accepted | Feedback | TB-30 |
| TT-29 | Arabic, German, Japanese, English | The code, its place and the slot are unchanged | Translations | TB-35, TB-36 |
| TT-30 | Every language, 1366-wide screen | Listed, translated (Edit too), and fits | Translations | TB-32, TB-33, TB-38 |
| TT-31 | Tutorials > Back | The same code | Tutorials | TB-09, TB-10 |
| TT-32 | Play a tutorial, Close | It plays; the window closes | Tutorials | TB-11, TB-12, TB-14 |
| TT-33 | Builds (GO) | A VEX page in a new tab | — | TB-45 |
| TT-34 | New Blocks project | Undo / Redo are back; Edit is gone | — | — |

### Left out of Testpad 711

- **File, Tools:** tested in their own suites.
- **Start / Stop with a Brain, Hardware:** no Brain is connected.
- **Console, right-click menu, toolbox, scrolling, tablets, converting Blocks to text:** not in the top toolbar.
- **Code viewer font size:** the code viewer isn't in the top toolbar.

## Findings from the live sites (24 December 2026)

V5 / IQ / EXP 4.68, GO / 123 4.67. No feedback was sent.

### Known VEX bugs (these tests are marked `known_bug`)

| Case | Bug | Seen on |
|---|---|---|
| TB-36 | After Arabic and back to English, the blocks are hidden behind the toolbox | All |
| TB-38 | The Malayalam toolbar runs off a 1366-wide screen | All |
| TB-40 | SEND can be clicked with a wrong email such as `abc` | All |
| TB-44 | With Arabic or Japanese, the Share PDF's labels and typed text are wrong letters | All |

### To confirm with VEX

- **TB-37:** VEXcode opens in English again after choosing another language (all products). Is that intended?
- **TB-34:** IQ shows no "languages in preview" notice; the other four do.
- **TB-33:** "Brain" stays in English in Russian. Other words that stay in English are in `translations.py` and may be correct.
- **TB-42:** in VEXcode's code, a failed send is handled like a successful one, so it would say "Your feedback was sent". Not run.
- **New C++ project on V5:** the header says `{author}` and `{date}`, on screen and in the Share PDF.

### Check by hand

Cloudflare stops these for an automated browser, so the tests skip them:

- **TB-12, TT-32:** the tutorial video plays.
- **TT-10, TB-37:** opening VEXcode a second time (stopped on some products and runs).
- The slot after refreshing the page.

