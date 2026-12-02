"""Check rendered Jekyll pages in Chromium and WebKit; no production dependency."""
import argparse
import asyncio
import functools
import gzip
import http.server
import json
from pathlib import Path
import threading
from playwright.async_api import async_playwright

parser = argparse.ArgumentParser()
parser.add_argument('--site', type=Path, required=True)
parser.add_argument('--output', type=Path, required=True)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *unused):
        pass


server = http.server.ThreadingHTTPServer(
    ('127.0.0.1', 0), functools.partial(Handler, directory=str(args.site.resolve())))
threading.Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}'
results = []

INSPECT = r'''() => {
  const problems = [];
  const snapshots = [...document.querySelectorAll('.resource-button')].map(el => {
    const c = getComputedStyle(el), b = el.getBoundingClientRect();
    const p = el.parentElement.getBoundingClientRect();
    const luminance = color => {
      const linear = color.match(/[\d.]+/g).slice(0,3).map(Number).map(v => { v/=255; return v<=0.04045?v/12.92:((v+0.055)/1.055)**2.4; });
      return .2126*linear[0]+.7152*linear[1]+.0722*linear[2];
    };
    const bg=luminance(c.backgroundColor), fg=luminance(c.color);
    const contrast=(Math.max(bg,fg)+.05)/(Math.min(bg,fg)+.05);
    if(contrast < 4.5) problems.push('text contrast: '+el.textContent);
    if(bg < .65 || fg >= bg) problems.push('expected pastel fill with darker text: '+el.textContent);
    if(c.backgroundColor === 'rgba(0, 0, 0, 0)') problems.push('missing fill: '+el.textContent);
    if(parseFloat(c.borderRadius) < 2) problems.push('missing rounding: '+el.textContent);
    if(b.left < -.5 || b.right > innerWidth+.5 || b.left < p.left-.5 || b.right > p.right+.5) problems.push('overflow: '+el.textContent);
    if(!/^sans-serif\s*,/i.test(c.fontFamily) || !c.fontFamily.includes('Open Sans')) problems.push('original sans-serif tag font missing: '+el.textContent);
    if(parseFloat(c.paddingTop)+parseFloat(c.paddingBottom) > parseFloat(c.fontSize)*.5 || parseFloat(c.minHeight) > parseFloat(c.fontSize)*1.5) problems.push('oversized tag: '+el.textContent);
    if(el.scrollWidth > el.clientWidth+1) problems.push('clipped label: '+el.textContent);
    return {label:el.textContent.trim(),color:c.color,background:c.backgroundColor,radius:c.borderRadius,font:c.fontFamily,height:Number(b.height.toFixed(2))};
  });
  for(const category of ['arxiv', 'eccc']) {
    const colors = new Set([...document.querySelectorAll('.resource-button--'+category)].map(el => {
      const c=getComputedStyle(el);
      return c.backgroundColor+' / '+c.color;
    }));
    if(colors.size>1) problems.push('inconsistent '+category+' colors across heading and content');
  }
  const groups = [...document.querySelectorAll('.resource-buttons')];
  let wrapped = 0;
  for(const group of groups) {
    const c = getComputedStyle(group), boxes = [...group.children].map(e=>e.getBoundingClientRect());
    if(!group.classList.contains('resource-buttons--profiles') && c.display !== 'inline') problems.push('tags are not inline with title');
    if(new Set(boxes.map(b=>b.y.toFixed(2))).size > 1) wrapped++;
    const gaps=[];
    for(let i=1;i<boxes.length;i++) {
      const a=boxes[i-1], b=boxes[i];
      if(Math.abs(a.y-b.y)<.5) {
        const gap=b.x-a.right;
        gaps.push(gap);
        if(gap<2 || gap>parseFloat(c.fontSize)*.75) problems.push('awkward horizontal gap');
      }
      if(b.y>a.y && b.y<a.bottom-.5) problems.push('overlapping wrapped tags');
    }
    if(gaps.length>1 && Math.max(...gaps)-Math.min(...gaps)>1) problems.push('uneven horizontal gaps');
  }
  const header=document.querySelector('.publications-heading');
  if(header && innerWidth>=1280) {
    const title=header.querySelector('h1').getBoundingClientRect();
    const profiles=header.querySelector('.resource-buttons--profiles').getBoundingClientRect();
    if(profiles.left < title.right || profiles.top >= title.bottom) problems.push('desktop profile links are not beside heading');
  }
  return {buttons:snapshots.length,groups:groups.length,wrapped,problems,snapshots,
    inlineStyle:!!document.head.querySelector('#resource-button-styles'),fontReady:document.fonts.status};
}'''


async def main():
    async with async_playwright() as p:
        for engine in ['chromium', 'webkit']:
            browser = await getattr(p, engine).launch()
            try:
                for width in [320, 375, 390, 430, 768, 1280]:
                    for name in ['publications', 'notes', 'teach']:
                        ctx = await browser.new_context(
                            viewport={'width': width, 'height': 844},
                            is_mobile=width < 768, has_touch=width < 768,
                            device_scale_factor=1)
                        page = await ctx.new_page()
                        errors = []
                        page.on('pageerror', lambda e: errors.append(str(e)))
                        if width == 390:
                            async def slow_font(route):
                                await asyncio.sleep(.8)
                                await route.continue_()
                            await page.route('**/*.woff2', slow_font)
                        await page.goto(base+'/'+name+'.html', wait_until='domcontentloaded')
                        await page.evaluate('() => new Promise(requestAnimationFrame)')
                        first = await page.evaluate(INSPECT)
                        assert first['buttons'] > 0 and first['inlineStyle'], (engine, width, name, first)
                        assert not first['problems'] and not errors, (engine, width, name, first['problems'], errors)
                        await page.evaluate('document.fonts.ready')
                        loaded = await page.evaluate(INSPECT)
                        assert first['snapshots'] == loaded['snapshots'], (engine, name, 'font-dependent button style')
                        if width in [320, 390] or (width == 1280 and name == 'publications'):
                            await page.screenshot(path=str(args.output/f'{engine}-{name}-{width}.png'))
                        if width == 390 and name == 'publications':
                            item = page.locator('li').filter(has=page.locator('.resource-button--poster')).first
                            await item.scroll_into_view_if_needed()
                            await page.screenshot(path=str(args.output/f'{engine}-multiple-tags-390.png'))
                        if width == 390 and name == 'notes':
                            controls = page.locator('button.resource-button--description')
                            for i in range(await controls.count()):
                                button = controls.nth(i)
                                panel = page.locator('#'+await button.get_attribute('aria-controls'))
                                await button.tap()
                                assert await button.get_attribute('aria-expanded') == 'true' and await panel.is_visible()
                                await button.tap()
                                assert await button.get_attribute('aria-expanded') == 'false' and not await panel.is_visible()
                            button = controls.first
                            await button.focus()
                            await button.press('Enter')
                            assert await button.get_attribute('aria-expanded') == 'true'
                            await button.press('Space')
                            assert await button.get_attribute('aria-expanded') == 'false'
                        if width == 390:
                            await page.reload(wait_until='domcontentloaded')
                            before_frame = await page.evaluate(INSPECT)
                            await page.evaluate('() => new Promise(requestAnimationFrame)')
                            again = await page.evaluate(INSPECT)
                            if before_frame['snapshots'] != again['snapshots']:
                                changes = [(a,b) for a,b in zip(before_frame['snapshots'], again['snapshots']) if a != b]
                                print('Reload layout settled before paint:', engine, name, json.dumps(changes[:2]), flush=True)
                            changes = [(a,b) for a,b in zip(first['snapshots'], again['snapshots']) if a != b]
                            assert not changes, (engine, name, 'first painted frame differs from reload', changes[:2])
                        results.append({
                            'engine': engine, 'page': name, 'width': width,
                            'buttons': first['buttons'], 'groups': first['groups'],
                            'wrapped_groups': first['wrapped'], 'first_frame_styled': True,
                            'font_ready_at_first_frame': first['fontReady'], 'page_errors': errors})
                        await ctx.close()
                ctx = await browser.new_context(java_script_enabled=False, viewport={'width': 390, 'height': 844})
                page = await ctx.new_page()
                await page.goto(base+'/publications.html')
                without_js = await page.evaluate(INSPECT)
                assert without_js['inlineStyle'] and not without_js['problems']
                await ctx.close()
            finally:
                await browser.close()


try:
    asyncio.run(main())
finally:
    server.shutdown()
    (args.output/'browser-results.json').write_text(json.dumps(results, indent=2))

css = Path('_includes/resource-buttons.css').read_bytes()
assert b'@import' not in css and b'url(' not in css
measurements = {
    'shared_css_bytes': len(css), 'shared_css_gzip_bytes': len(gzip.compress(css, mtime=0)),
    'additional_stylesheet_requests': 0, 'additional_font_requests': 0,
    'cases_passed': len(results), 'pages': {}}
for name in ['publications', 'notes', 'teach']:
    html = (args.site/(name+'.html')).read_bytes()
    assert html.count(b'id="resource-button-styles"') == 1
    measurements['pages'][name] = {'html_bytes': len(html), 'gzip_bytes': len(gzip.compress(html, mtime=0))}
(args.output/'measurements.json').write_text(json.dumps(measurements, indent=2))
print(json.dumps(measurements, indent=2))
