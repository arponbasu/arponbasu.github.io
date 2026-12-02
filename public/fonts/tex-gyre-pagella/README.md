# TeX Gyre Pagella webfont

This site serves TeX Gyre Pagella Regular 2.501 as a self-hosted WOFF2 font.
It is a freely distributable Palatino-style font under the GUST Font License,
which incorporates the LaTeX Project Public License 1.3c or later. The font and
its upstream documentation retain their own license; the site's MIT license
does not replace it.

## Source

- Original project and complete source distribution:
  https://www.gust.org.pl/projects/e-foundry/tex-gyre/pagella
- CTAN distribution: https://ctan.org/pkg/tex-gyre-pagella
- Prebuilt WOFF2 and accompanying upstream documentation:
  https://github.com/fred-wang/MathFonts/tree/9182b146cb64ac1a5e9cb92a09cd79612ca95d1c/TeXGyrePagella
- The upstream MathFonts build downloads GUST's original OpenType fonts and
  compresses them into webfont formats.

The WOFF2 file is included byte-for-byte from that pinned MathFonts revision.
No glyphs have been removed and no font outlines or names have been changed
for this site.

- File: `texgyrepagella-regular.woff2`
- Size: 91,772 bytes
- SHA-256: `1af3eeb270d3ddaf011fa0b5da35b62e950c0aa0b6a52b271ad446d266f00561`

The included upstream README, manifest, history, and GUST license document the
complete original font family. This site includes only its regular webfont;
the browser synthesizes bold and italic, as with the site's previous
regular-only Palatino webfont.

The CSS uses `font-display: swap` and native Palatino/serif fallbacks. Only
the regular WOFF2 is preloaded. The font is downloaded from the same origin as
the site and can be reused from the browser cache across pages.
