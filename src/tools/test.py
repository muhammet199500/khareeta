"""Opens every page at phone (390px) and desktop (1366px) width and reports console errors,
missing files, horizontal overflow and broken internal links. Screenshots go to /tmp/shots.
Ends with exit code 1 if it finds anything. Nothing is requested from outside this computer,
so its visits never reach the site's visitor counter.

Usage: python3 -m http.server 8765 --directory docs &  then  python3 src/tools/test.py http://localhost:8765/
"""
import asyncio, sys, os, re, urllib.request
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8765/'
if not re.match(r'http://(localhost|127\.0\.0\.1)[:/]', BASE):
    sys.exit('test.py opens a copy of the site served on this computer only (http://localhost:…)')
# every page the build wrote in the site map, and the «not found» page
SITEMAP = urllib.request.urlopen(BASE + 'sitemap.xml').read().decode()
PAGES = [re.sub(r'(^|/)$', r'\1index.html', u) for u in re.findall(r'<loc>https?://[^/<]+/([^<]*)</loc>', SITEMAP)] + ['404.html']
SHOT = '/tmp/shots'
os.makedirs(SHOT, exist_ok=True)
LOCAL_ONLY = ['--no-proxy-server', '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost']

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=LOCAL_ONLY, **({'executable_path': '/usr/bin/google-chrome'} if os.path.exists('/usr/bin/google-chrome') else {}))
        links = set(); problems = []
        some = asyncio.Semaphore(4)      # four pages at a time
        async def check(ctx, tag, path):
            async with some:
                pg = await ctx.new_page()
                errs = []
                pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
                pg.on('pageerror', lambda e: errs.append('PAGEERR ' + str(e)))
                failed = []
                pg.on('requestfailed', lambda r: failed.append(r.url) if 'cloudflareinsights' not in r.url else None)
                pg.on('response', lambda r: failed.append(f'{r.status} {r.url}') if r.status >= 400 and r.url.startswith(BASE) else None)
                await pg.goto(BASE + path, wait_until='networkidle')
                await pg.wait_for_timeout(400)
                ov = await pg.evaluate('document.documentElement.scrollWidth - innerWidth')
                hrefs = await pg.evaluate('[...document.querySelectorAll("a[href]")].map(a=>a.href)')
                for hh in hrefs:
                    if hh.startswith(BASE): links.add(hh.split('#')[0])
                errs = [e for e in errs if 'mp4' not in e and 'Failed to load resource' not in e]
                failed = [f for f in failed if '.mp4' not in f and 'fonts.g' not in f]
                if ov > 1 or errs or failed:
                    problems.append((tag, path, f'overflow={ov}', errs[:3], failed[:3]))
                await pg.screenshot(path=f'{SHOT}/{tag}_{path.replace("/", "_")}.png', full_page=(path.endswith('index.html') or 'qa' in path or 'text' in path) and 'map' not in path)
                await pg.close()
        for w, h, tag in ((390, 844, 'm'), (1366, 900, 'd')):
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1, is_mobile=(w < 500), has_touch=(w < 500))
            # pass the entry gate like a person who has already used their code
            await ctx.add_init_script("try{localStorage.setItem('tvh_w','{\"k\":\"test\"}')}catch(e){}")
            await asyncio.gather(*(check(ctx, tag, path) for path in PAGES))
            await ctx.close()
        # link check
        bad = []
        for l in sorted(links):
            try:
                urllib.request.urlopen(l)
            except Exception as e:
                bad.append((l, str(e)))
        print('PAGES', len(PAGES))
        print('PROBLEMS', *sorted(problems), sep='\n')
        print('LINKS', len(links), 'BAD', bad)
        await b.close()
        return 1 if problems or bad or len(PAGES) < 2 else 0

sys.exit(asyncio.run(main()))
