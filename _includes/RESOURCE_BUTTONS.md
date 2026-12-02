# Reusing resource buttons

The shared CSS is `_includes/resource-buttons.css`. The shared page head includes
it at build time, so every normal website page has these styles on its first load.
No extra stylesheet, JavaScript, icon library, or font download is required.

Use the same markup in an HTML page or directly in a Markdown page:

```html
<span class="resource-buttons">
  <a class="resource-button resource-button--arxiv" href="https://arxiv.org/abs/2611.08114">arXiv</a>
  <a class="resource-button resource-button--slides" href="/notes/Quantum%20Cut%20Sparsifiers.pdf">Slides</a>
</span>
```

The wrapper starts a new row, sets equal gaps, and wraps automatically on narrow
screens. Keep adjacent buttons in one wrapper; do not add spaces or `<br>` tags
to control their layout. A standalone link can use the button classes directly.

Available category suffixes: `arxiv` (red), `eccc` (gold), `talk` (purple),
`slides` (green), `poster` (pink), `description` (teal), `document` and `profile`
(slate). Use `talk` for every talk or presentation, whatever the venue.

For an action such as opening a description, use a real `<button type="button">`
with the same classes. The controls in `notes.html` show how to set
`aria-controls` and update `aria-expanded` when a panel opens or closes.

The GitHub Actions check renders the actual Jekyll output in Chromium and WebKit
at phone, tablet, and desktop widths. Its artifact contains screenshots and size
measurements; the checks are excluded from the published website by Jekyll.
