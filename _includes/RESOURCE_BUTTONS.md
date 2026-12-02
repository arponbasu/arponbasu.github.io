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

The tags use the original `sans-serif, 'Open Sans'` font stack and sit beside their
title, as normal inline links do. They wrap individually on narrow screens. Keep one ordinary
space or newline between adjacent tags; CSS adds the same small margin to each.
A standalone link can use the button classes directly. Use `<br>` after the
group only when the following content (such as authors) belongs on a new line.
Ordinary tags have a small optical lift to align their smaller sans-serif letters
with the adjacent title. Profile links retain the heading's baseline alignment.

Every category uses a pastel fill with matching darker text. Available suffixes:
`arxiv` (rose), `eccc` (mint), `talk` (lavender), `slides` (pale blue),
`poster` (pink), `description` (periwinkle), `document` (blue-gray),
`profile` (lavender), `scholar` (soft blue), and `orcid` (sage).
Use `talk` for every talk or presentation, whatever the venue.
The arXiv and ECCC colors are identical in the heading and everywhere else.

The Publications heading uses a wrapping `.publications-heading` container so
the title and its `.resource-buttons--profiles` group share a line when space
permits. The profile group controls layout only; colors come from the shared
category classes.

For an action such as opening a description, use a real `<button type="button">`
with the same classes. The controls in `notes.html` show how to set
`aria-controls` and update `aria-expanded` when a panel opens or closes.

The GitHub Actions check renders the actual Jekyll output in Chromium and WebKit
at phone, tablet, and desktop widths. Its artifact contains screenshots and size
measurements; the checks are excluded from the published website by Jekyll.
