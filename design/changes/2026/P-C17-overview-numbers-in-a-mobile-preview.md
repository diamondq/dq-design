# P-C17 The overview's numbers fail in a mobile preview

Summary: P-C17 Status: done Scope: OV Desc: Tapping a number in design-overview.html opened in a mobile app's preview either shows its items or does nothing visible, and never blanks the page.

- *Created:* 2026-12-06
- *Spawned:* `OV-D19`, `OV-D20`, `OV-D21`, `OV-I14`
- *Outcome:* Without scripts, a subsystem's count opens its detail row with CSS alone, the pages never refresh, the
  headers shorten on a narrow window, and links to the deferred pages show as plain text. Checked in a sandboxed
  frame in desktop Chrome, not yet on the phone.

Found on 2026-12-06 by the user, who opened `design-overview.html` in the Orca Mobile app's Preview mode. The page
showed in full, but:

- Tapping a number on a subsystem row, which should open the detail row under it (`OV-D16`), turned the whole screen
  blank. The number is an `<a class="tog" href="#">` (`cell()` in `build_overview.py`), and a script at the end of the
  page catches the click and stops the link from being followed. The preview runs no scripts: on the user's narrow
  phone screen (a Pixel 9 Pro) the column headers kept their full words, which the same script would have shortened to
  one letter. So the preview followed `href="#"` to an empty document.
- Tapping a number on a layer row or the top row did nothing. Those numbers link to separate list pages in a new tab
  (`OV-D15`, `OV-D8`). A preview of a single file has no way to open them, and apparently ignores `target="_blank"`.

Orca's own pull requests (looked up on 2026-12-06) agree with this. Orca merged mobile HTML previews in
stablyai/orca#38042 on 2026-11-04. They show the file in a sandboxed `<iframe srcdoc>` with scripts turned off. Paths
to other local files are not resolved, and links stay inactive unless the app grants the preview an
`externalNavigation` permission. Nothing says how a user gets that permission. The still-open stablyai/orca#52190
would let local scripts run and resolve relative paths, but it is not merged. Until it is, a preview of one file can
only work with what is inside the page, with no script. The page's `<meta http-equiv=refresh>` may also reload the
preview frame every 15 seconds, so a script-driven refresh would leave the preview alone.

What is wanted: a subsystem number that cannot navigate away from the page (a `<button>` rather than `<a href="#">`),
and ideally a detail row that opens without a script (for example a checkbox and CSS `:has()`), so the page works in
a viewer that does not run scripts. For the layer and top-row numbers, the choice is between keeping the separate list
pages (they work only when the whole `design/` folder is served together) and putting those lists in the page itself.

Taken on by the user on 2026-12-06. They chose detail rows that open with CSS alone, a refresh by script (so a viewer
that runs no scripts never refreshes), one-letter headers on a narrow window without scripts, and separate deferred
pages whose links show as plain text when the page runs no scripts.

## Questions to settle when accepted

None.
