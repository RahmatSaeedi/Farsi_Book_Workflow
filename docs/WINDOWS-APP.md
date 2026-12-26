# The Windows app: an offline study guide for the Microsoft Store

*[فارسی](WINDOWS-APP.fa.md)*

`tools/build_app.py` turns the website edition into a Windows program. The reader installs it
from the Store and needs no internet: text, figures, equations, fonts and search are inside.

On top of the book the app has, under every section, **read**, **bookmark** and **note**
buttons; a panel («راهنمای مطالعه») with progress per chapter, all bookmarks and notes, and the
text size; **continue reading** on the first page; and answers (sections labelled
`…-solutions`) that stay closed until the reader asks. Notes can be saved to a text file.
You write nothing extra for this: it follows from the section labels.

## 1. Build and try

```powershell
winget install Microsoft.DotNet.SDK.10     # once
python tools\build_all.py --windows-app    # every edition and the app
python tools\build_app.py                  # only the app, from the website already in _book\
```

| Result | What it is |
|---|---|
| `_app\run\<exe>.exe` | the app; double-click it to try it |
| `_app\<exe>_<version>.msix` | the package you upload |
| `_app\shots\` | a picture of the top of every page, large enough for the Store page |

The build opens every page in the finished app and **fails** if a page asks for the internet,
an equation or a picture is missing, the Persian font is not used, or a script reports an
error. An embedded online video, for example, stops the build: an offline app cannot show it.

## 2. Get the name from Microsoft (once)

1. Open a developer account at <https://developer.microsoft.com/microsoft-store/register>.
   Look at the fee and the list of countries there: Microsoft has been removing the fee, but
   not on every sign-up path.
2. In Partner Center create a new **MSIX or PWA app** and reserve the book's title.
3. Open **Product management > Product identity** and copy the three values into
   [`app/app.yml`](../app/app.yml) exactly, capitals included: `identity_name`, `publisher`,
   `publisher_display_name`. The publisher name is public.
4. Set `exe` (unique for this book) and, if you have one, put your icon at `app/icon.png`.
   **Never change `exe` or `identity_name` after publishing**: readers would lose their notes.
5. Build again. The line "NOT READY FOR THE STORE" must be gone.

## 3. Submit

The package needs no certificate of yours: the Store signs it. In the submission:

| Page | What to enter |
|---|---|
| Packages | the `.msix` |
| Properties | category *Books & reference*; the **privacy policy address** (below) |
| Age ratings | the questionnaire |
| Store listing | language **Persian**; texts to fill in: `app/store/listing.md`; description; at least one screenshot (PNG, 1366 x 768 or larger): choose from `_app\shots\` or take your own, with the study panel open |
| Submission options | the reason for `runFullTrust`, for example: *"This is a classic desktop (Win32) application packaged as MSIX. It shows a book stored inside the package in a WebView2 control. runFullTrust is needed only to start the desktop process; the app changes no system settings and sends no data."* |

**Privacy policy.** The Store asks every desktop program for one, also if it collects nothing.
`site/privacy.html` is ready for it: fill in the two `@@…@@` places, and it is published with the
website as `<address>/privacy.html` (`docs/BUILD.md`, section 8). Check that each sentence is
true for your book:

> This app shows a book that is stored on your computer. It collects no personal information
> and sends none. Reading progress, bookmarks and notes are stored only on your computer and
> are deleted when you remove the app. Links to websites open in your own browser. Pages are
> displayed with Microsoft Edge WebView2, a Windows component whose diagnostic data follows
> your Windows settings.

## 4. Check the package before the first submission

`_app\run\<exe>.exe` runs the same files without installing them. Two more checks need rights
that the build does not ask for:

- **As an installed app.** Turn on *Developer Mode* in Windows Settings, then
  `Add-AppxPackage -Register _app\run\AppxManifest.xml`. Start it from the Start menu, write a
  note, close, open again. Remove it before the next build: right-click > Uninstall.
- **Microsoft's own check** (part of the Windows SDK), in a PowerShell window opened as
  administrator:
  `& "C:\Program Files (x86)\Windows Kits\10\App Certification Kit\appcert.exe" test -appxpackagepath <full path of the .msix> -reportoutputpath <full path>\report.xml`

## 5. A new edition

Raise `version` in `app/app.yml`, build, upload. Notes and progress stay, because they are
tied to the section labels (`sec-chNN-…`): **do not rename a label after publishing**. A note
on a section that no longer exists is still shown in the panel.

## 6. How it works, and what it does not do

- `app/shell/` is the window: .NET Framework 4.8 (part of Windows) and WebView2 (part of
  Windows 11 and of almost every Windows 10; if it is missing the app says so and offers the
  download). One package serves x64, x86 and ARM64, from Windows 10 version 2004.
- `app/web/` is the study layer. MathJax is downloaded once into `.tools/`, at a fixed version
  with a checksum, and only the parts the book uses go into the app.
- A page cannot reach the internet even by mistake: the window refuses every such request.
- Not included: moving notes to another computer, a dark theme, selling inside the app. A
  price is set in Partner Center, not here.
- CI does not build the app; it tests the rules (`tools/tests/test_app.py`).
