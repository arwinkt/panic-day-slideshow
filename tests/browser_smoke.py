"""Optional developer browser verification; requires Playwright (not a toolkit dependency)."""
from pathlib import Path
import tempfile
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    chrome = Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    browser = p.chromium.launch(headless=True, **({'executable_path': str(chrome)} if chrome.exists() else {}))
    page = browser.new_page(viewport={'width': 1280, 'height': 900})
    errors, remote = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('request', lambda r: remote.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
    uri = (ROOT / 'output/slideshow.html').as_uri()
    page.goto(uri, wait_until='networkidle')
    page.set_viewport_size({'width': 1280, 'height': 800})
    for i in range(3):
        assert page.evaluate('document.documentElement.scrollHeight <= innerHeight'), f'Slide {i + 1} overflows laptop height'
        if i < 2:
            page.locator('#next').click()
    page.keyboard.press('Home')
    assert page.locator('.slide:visible').count() == 1
    assert page.locator('.notes:visible').count() == 0
    assert page.locator('img').first.evaluate('(img) => img.complete && img.naturalWidth > 0')
    page.locator('#notes-toggle').click()
    assert page.locator('.notes:visible').count() == 1
    page.locator('#next').click()
    assert page.locator('#counter').inner_text() == '2 / 3'
    page.keyboard.press('End')
    assert page.locator('#counter').inner_text() == '3 / 3'
    page.keyboard.press('Home')
    assert page.locator('#counter').inner_text() == '1 / 3'
    page.keyboard.press('ArrowRight')
    page.keyboard.press('ArrowLeft')
    assert page.locator('#counter').inner_text() == '1 / 3'
    page.locator('#audience-toggle').click()
    assert page.locator('.notes:visible').count() == 0
    assert not page.locator('#notes-toggle').is_visible()
    page.goto(uri + '?mode=audience', wait_until='networkidle')
    assert page.locator('body').evaluate('(b) => b.classList.contains("audience")')
    assert page.locator('.notes:visible').count() == 0
    page.set_viewport_size({'width': 390, 'height': 844})
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
    page.emulate_media(media='print', reduced_motion='reduce')
    assert page.locator('.slide:visible').count() == 3
    assert page.locator('.notes:visible').count() == 0
    assert not errors, errors
    assert not remote, remote
    print('Browser smoke: notes, audience query, buttons, arrows/Home/End, image decode, mobile width, print, zero remote requests, zero page errors: PASS')
    browser.close()
