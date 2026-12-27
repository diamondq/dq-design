## OV-D5

- **OV-D5** *(superseded; by OV-D26)* **Change counts roll up.** Change counts roll up like every other column: a row counts the changes of its
  scope and of every row under it, and a layer row and the top row show `total (own)`, own being the changes scoped to
  that row itself.

## OV-D6

- **OV-D6** *(superseded; by OV-D14)* **Open changes listed below the table.** The open, accepted and deferred changes are listed below the table.

## OV-D9

- **OV-D9** *(superseded; by OV-D10)* **Ids link to their definition.** In the HTML page, every id of a decision, question, research topic, implementation
  item or change that the docs define is a link to where it is defined, wherever it appears (lists, tables and the
  text of descriptions), opening in a new tab (`OV-D8`). The link scrolls to the definition with a text fragment
  (`#:~:text=`, with `-` written `%2D`): `**XX-Dn**` for a decision, question or research topic, `Summary: XX-In`
  for an item, which only the definition contains; a change links to its file. An id that nothing defines stays text.

## OV-D10

- **OV-D10** *(superseded; by OV-D11)* **HTML copy of every docs file.** Replaces `OV-D9`, whose text fragments Chromium browsers ignore in plain-text
  files. With the HTML page, `build` writes an HTML copy of every docs file the page links to, in a folder next to the
  page named after it (`design-overview.files/`, the file's path inside it with `.html` added; the folder is rewritten
  on each build). A copy is the file's text unchanged in a `<pre>`, with an anchor named after each id on the line
  that defines it: a decision's, question's or research topic's `- **XX-Dn**` line, an item's heading. Every link of
  the page to a file opens its copy, in a new tab (`OV-D8`). Every id of a decision, question, research topic,
  implementation item or change that the docs define is such a link wherever it appears (lists, tables, the text of
  descriptions), to `#<id>` in the copy (a change to its copy). An id that nothing defines stays text.

## OV-D16

- **OV-D16** *(superseded; by OV-D19)* **Page refreshes itself.** The HTML page refreshes itself every 15 seconds; a detail row that a count opened
  stays open across the refreshes. The page keeps the ids of its open detail rows in the tab's `sessionStorage`, under
  a key made from the page's path, writes them on every toggle and reopens them when it loads. A new tab starts with
  every row closed, and an id the rebuilt page no longer has is ignored.
