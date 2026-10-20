#!/usr/bin/env python3
"""Build a self-contained offline slideshow from an explicitly authored JSON plan."""
import argparse
import base64
import html
import json
from pathlib import Path, PureWindowsPath
import re
import sys
import xml.etree.ElementTree as ET


class PlanError(ValueError):
    """An actionable input or output validation error."""


def require(condition, message):
    if not condition:
        raise PlanError(message)


def text(obj, key, where):
    require(isinstance(obj, dict), f'{where}: expected an object')
    value = obj.get(key)
    require(isinstance(value, str) and bool(value.strip()), f'{where}.{key}: expected nonempty text')
    return value


def integer(obj, key, where):
    value = obj.get(key)
    require(type(value) is int and value > 0, f'{where}.{key}: expected a positive integer')
    return value


def array(obj, key, where, nonempty=False):
    require(isinstance(obj, dict), f'{where}: expected an object')
    value = obj.get(key)
    require(isinstance(value, list), f'{where}.{key}: expected a list')
    require(not nonempty or bool(value), f'{where}.{key}: must not be empty')
    return value


def read_image(path):
    raw = path.read_bytes()
    require(len(raw) <= 8 * 1024 * 1024, f'{path.name}: image exceeds 8 MiB')
    suffix = path.suffix.lower()
    if suffix == '.svg':
        require(b'<!' not in raw, f'{path.name}: SVG declarations/entities are not allowed')
        try:
            root = ET.fromstring(raw)
        except ET.ParseError as exc:
            raise PlanError(f'{path.name}: invalid SVG: {exc}') from None
        allowed = {'svg', 'g', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon',
                   'path', 'text', 'tspan', 'title', 'desc'}
        require(root.tag.split('}')[-1] == 'svg', f'{path.name}: SVG root required')
        for node in root.iter():
            require(node.tag.split('}')[-1] in allowed, f'{path.name}: unsupported/active SVG element')
            for key, value in node.attrib.items():
                key = key.split('}')[-1].lower()
                require(not key.startswith('on') and key not in {'href', 'src', 'style', 'base'}
                        and not re.search(r'url\s*\(|https?:|javascript:|data:', value, re.I),
                        f'{path.name}: active or external SVG attribute')
        mime = 'image/svg+xml'
    elif suffix == '.png' and raw.startswith(b'\x89PNG\r\n\x1a\n'):
        mime = 'image/png'
    elif suffix in {'.jpg', '.jpeg'} and raw.startswith(b'\xff\xd8\xff'):
        mime = 'image/jpeg'
    else:
        raise PlanError(f'{path.name}: expected a PNG, JPEG or restricted inert SVG image')
    return f'data:{mime};base64,' + base64.b64encode(raw).decode('ascii')


def validate(plan, directory):
    text(plan, 'title', 'plan'); text(plan, 'subtitle', 'plan')
    target = integer(plan, 'target_seconds', 'plan')
    evidence = array(plan, 'evidence', 'plan')
    slides = array(plan, 'slides', 'plan', True)
    questions = array(plan, 'questions', 'plan')
    ids, assets, images = set(), set(), {}
    for index, item in enumerate(evidence):
        where = f'evidence[{index}]'
        eid = text(item, 'id', where)
        require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]*', eid), f'{where}.id: use letters, digits, dash or underscore; start with a letter')
        require(eid not in ids, f'{where}.id: duplicate {eid}')
        ids.add(eid)
        text(item, 'source', where)
        kind = text(item, 'kind', where)
        require(kind in {'code', 'devlog', 'image'}, f'{where}.kind: use code, devlog or image')
        if kind in {'code', 'devlog'}:
            content = text(item, 'text', where)
            if kind == 'code':
                start = integer(item, 'start_line', where)
                end = integer(item, 'end_line', where)
                require(end >= start and end - start + 1 == len(content.splitlines()),
                        f'{where}: line range must match excerpt line count')
        else:
            asset = text(item, 'asset', where); text(item, 'alt', where)
            require(':' not in asset and not asset.startswith(('/', '\\'))
                    and not PureWindowsPath(asset).is_absolute(), f'{where}.asset: local relative paths only')
            candidate = (directory / asset.replace('\\', '/')).resolve()
            require(candidate.is_relative_to(directory), f'{where}.asset: escapes plan directory')
            require(candidate.is_file(), f'{where}.asset: missing file {asset}')
            images[eid] = read_image(candidate)
            assets.add(candidate)
    def references(obj, where):
        for ref in array(obj, 'evidence', where):
            require(isinstance(ref, str) and ref in ids, f'{where}.evidence: unknown ID {ref!r}')
    for i, slide in enumerate(slides):
        where = f'slides[{i}]'
        for key in ['title', 'body', 'say', 'show', 'limitations']: text(slide, key, where)
        integer(slide, 'seconds', where); references(slide, where)
    require(sum(s['seconds'] for s in slides) == target,
            'Timing: sum of slide seconds must equal target_seconds (an authored estimate, not measured speech)')
    for i, question in enumerate(questions):
        for key in ['question', 'answer', 'limitations']: text(question, key, f'questions[{i}]')
        references(question, f'questions[{i}]')
    return assets, images


CSS = '''
:root{color-scheme:light;--paper:#f4eedf;--ink:#24251f;--red:#b93024;--line:#c7bfad}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:18px Georgia,serif}
button,a,.label,.source,nav,footer{font-family:Consolas,monospace}button{font-size:14px;border:1px solid var(--ink);background:transparent;color:inherit;padding:.65rem;cursor:pointer}button:hover,button[aria-pressed=true]{background:var(--ink);color:var(--paper)}:focus-visible{outline:3px solid var(--red);outline-offset:4px}
header,nav,footer{padding:1rem 4vw;border-bottom:1px solid var(--line)}header{display:flex;justify-content:space-between;gap:1rem;align-items:baseline}header strong{color:var(--red);font:700 15px Consolas,monospace;letter-spacing:.08em}nav{display:flex;flex-wrap:wrap;gap:.6rem;align-items:center}nav span{margin-right:auto;font-size:13px}.slide{padding:2rem 4vw;max-width:1500px;margin:auto}.label{color:var(--red);font-size:13px;text-transform:uppercase;letter-spacing:.08em}h1{font-size:clamp(2rem,5vw,4.6rem);font-weight:normal;line-height:1.04;margin:.8rem 0 1.3rem;max-width:22ch}h2{font-weight:normal}p{line-height:1.5;white-space:pre-wrap}.body{font-size:clamp(1.1rem,2vw,1.6rem);max-width:65ch}.evidence-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,320px),1fr));gap:1rem;margin:1.5rem 0}.panel{border:1px solid var(--line);background:#fffcf4;padding:1.1rem;min-width:0;margin:0}.source{font-size:12px;overflow-wrap:anywhere;border-bottom:1px solid var(--line);padding-bottom:.6rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.6 Consolas,monospace}blockquote{margin:1rem 0;white-space:pre-wrap;line-height:1.6}img{width:100%;max-height:48vh;object-fit:contain}.notes{border-left:4px solid var(--red);padding:.2rem 1.2rem;margin-top:1rem}.limits{font-size:14px;color:#5b554d}.question{border-top:1px solid var(--line);padding:.5rem 0}footer{font-size:12px}[hidden]{display:none!important}.audience .notes,.audience #notes-toggle{display:none!important}
@media screen and (min-width:700px) and (max-height:900px){header,footer{padding:.5rem 4vw}header p{margin:.3rem 0}nav{padding:.6rem 4vw}.slide{padding:1rem 4vw}h1{font-size:clamp(2rem,4vw,3.2rem);margin:.5rem 0 .8rem;max-width:30ch}.body{font-size:1.2rem;margin:.8rem 0}.evidence-grid{margin:.8rem 0}.panel{padding:.7rem}img{max-height:30vh}.limits{margin:.6rem 0}}
@media(max-width:600px){header{display:block}.slide{padding:1rem 5vw}nav{padding:.8rem 5vw}header p{font-size:14px}h1{max-width:none}img{max-height:40vh}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important;animation:none!important}}
@media print{nav,header,footer{display:none!important}.slide[hidden]{display:block!important}.slide{break-after:page;padding:0;max-width:none}.notes{display:none!important}body{background:white;font-size:12pt}h1{font-size:30pt}.panel{break-inside:avoid}img{max-height:30vh}}
'''
JS = '''
(() => {
  const slides = Array.from(document.querySelectorAll('.slide'));
  const counter = document.getElementById('counter');
  const toggle = document.getElementById('notes-toggle');
  const audienceButton = document.getElementById('audience-toggle');
  let index = 0, notes = false;
  let audience = new URLSearchParams(location.search).get('mode') === 'audience';
  function render() {
    document.body.classList.toggle('audience', audience);
    slides.forEach((slide, i) => {slide.hidden = i !== index;});
    document.querySelectorAll('.notes').forEach(n => {n.hidden = audience || !notes;});
    counter.textContent = `${index + 1} / ${slides.length}`;
    toggle.setAttribute('aria-pressed', String(notes && !audience));
    audienceButton.setAttribute('aria-pressed', String(audience));
    audienceButton.textContent = audience ? 'Audience mode: on' : 'Audience mode: off';
    document.getElementById('previous').disabled = index === 0;
    document.getElementById('next').disabled = index === slides.length - 1;
  }
  function go(n) { index = Math.max(0, Math.min(slides.length - 1, n)); render(); }
  document.getElementById('previous').onclick = () => go(index - 1);
  document.getElementById('next').onclick = () => go(index + 1);
  toggle.onclick = () => {notes = !notes; render();};
  audienceButton.onclick = () => {audience = !audience; notes = false; render();};
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    const actions = {ArrowRight: index + 1, ArrowLeft: index - 1, Home: 0, End: slides.length - 1};
    if (Object.hasOwn(actions, e.key)) {e.preventDefault(); go(actions[e.key]);}
  });
  render();
})();
'''


def esc(value):
    return html.escape(str(value), quote=True)


def source(item):
    suffix = f":{item['start_line']}-{item['end_line']}" if item['kind'] == 'code' else ''
    return f"{item['id']} | {item['source']}{suffix}"


def render(plan, images):
    by_id = {e['id']: e for e in plan['evidence']}
    chunks, script = [], [f"# {plan['title']} — spoken script", '',
        f"Target / authored estimate: {plan['target_seconds']} seconds. Rehearse with a timer; not measured speech.", '']
    questions = ['# Rehearsal questions', '', 'Authored discussion prompts, not predicted exam or assessment questions.', '']
    for n, slide in enumerate(plan['slides'], 1):
        panels = []
        for eid in slide['evidence']:
            item = by_id[eid]
            if item['kind'] == 'image':
                content = f'<img src="{images[eid]}" alt="{esc(item["alt"])}">'
            elif item['kind'] == 'code':
                content = f'<pre><code>{esc(item["text"])}</code></pre>'
            else:
                content = f'<blockquote>{esc(item["text"])}</blockquote>'
            panels.append(f'<figure class="panel"><figcaption class="source">{esc(source(item))}</figcaption>{content}</figure>')
        related = [q for q in plan['questions'] if set(q['evidence']) & set(slide['evidence'])]
        qa = ''.join(f'<div class="question"><p><b>Rehearsal Q:</b> {esc(q["question"])}<br>{esc(q["answer"])}</p><p class="source">Evidence: {esc(", ".join(q["evidence"]))}</p><p class="limits">Limit: {esc(q["limitations"])}</p></div>' for q in related)
        chunks.append(f'''<section class="slide" aria-label="Slide {n}: {esc(slide['title'])}" {'hidden' if n > 1 else ''}>
<div class="label">Field note {n:02d} / {slide['seconds']} seconds estimated</div>
<h1>{esc(slide['title'])}</h1><p class="body">{esc(slide['body'])}</p>
<div class="evidence-grid">{''.join(panels)}</div>
<p class="limits">Limit: {esc(slide['limitations'])}</p>
<aside class="notes hidden" hidden><p><b>SAY</b> {esc(slide['say'])}</p><p><b>SHOW</b> {esc(slide['show'])}</p>{qa}</aside></section>''')
        script.extend([f"## {n}. {slide['title']} ({slide['seconds']}s estimated)", '',
                       f"SAY: {slide['say']}", '', f"SHOW: {slide['show']}", '',
                       'Evidence: ' + '; '.join(source(by_id[e]) for e in slide['evidence']), '',
                       'Limit: ' + slide['limitations'], ''])
    for q in plan['questions']:
        questions.extend([f"## {q['question']}", '', q['answer'], '',
                          'Evidence: ' + '; '.join(source(by_id[e]) for e in q['evidence']), '',
                          'Limit: ' + q['limitations'], ''])
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{esc(plan['title'])} — Panic Day Slideshow</title><style>{CSS}</style></head>
<body><header><strong>PANIC DAY / FIELD NOTES</strong><p>{esc(plan['title'])} · {esc(plan['subtitle'])}</p></header>
<nav aria-label="Slideshow controls"><span id="counter" aria-live="polite">1 / {len(chunks)}</span>
<button id="previous" type="button">← Previous</button><button id="next" type="button">Next →</button>
<button id="notes-toggle" type="button" aria-pressed="false">Presenter notes</button>
<button id="audience-toggle" type="button" aria-pressed="false">Audience mode: off</button></nav>
<main>{''.join(chunks)}</main><footer>Target / authored estimate: {plan['target_seconds']} seconds · Rehearse with a timer · ← → Home End · Print: audience slides only · Rehearsal Q&amp;A is not a prediction.<noscript> JavaScript is disabled: use print preview to read all slides.</noscript></footer>
<script>{JS}</script></body></html>'''
    return {'slideshow.html': document, 'script.md': '\n'.join(script), 'questions.md': '\n'.join(questions)}


def build(plan_path, out):
    plan_path = Path(plan_path).resolve()
    try:
        plan = json.loads(plan_path.read_text(encoding='utf-8-sig'))
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise PlanError(f'Cannot read JSON plan: {exc}') from None
    assets, images = validate(plan, plan_path.parent)
    out = Path(out).resolve()
    outputs = [out / name for name in ['slideshow.html', 'script.md', 'questions.md']]
    for destination in outputs:
        require(not destination.is_symlink(), f'Output must not be a symlink: {destination.name}')
        require(destination.resolve() not in assets | {plan_path}, 'Output cannot overwrite input plan or asset')
        require(not destination.exists() or destination.is_file(), f'Output is not a regular file: {destination.name}')
        if destination.exists():
            require(not any(destination.samefile(p) for p in assets | {plan_path}),
                    'Output cannot overwrite a hard-linked input')
    require(not out.exists() or out.is_dir(), 'Output path must be a directory')
    rendered = render(plan, images)
    out.mkdir(parents=True, exist_ok=True)
    for name, content in rendered.items():
        (out / name).write_text(content, encoding='utf-8')
    return outputs


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', type=Path, help='Authored JSON plan (see docs/schema.md)')
    parser.add_argument('--out', type=Path, default=Path('output'), help='Output directory (default: output)')
    args = parser.parse_args(argv)
    try:
        paths = build(args.plan, args.out)
    except (PlanError, OSError, ValueError, RecursionError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    for path in paths:
        print(f'Created {path.name}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
