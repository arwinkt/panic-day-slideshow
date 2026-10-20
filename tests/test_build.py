import copy
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('builder', ROOT / 'build.py')
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def plan():
    return {'title': 'Seed desk', 'subtitle': 'Fictional demo', 'target_seconds': 30,
            'evidence': [{'id': 'code-1', 'kind': 'code', 'source': 'src/demo.py',
                          'start_line': 1, 'end_line': 1, 'text': 'return 3'}],
            'slides': [{'title': 'One', 'seconds': 30, 'body': 'Claim', 'evidence': ['code-1'],
                        'say': 'Speak', 'show': 'SHOW CODE', 'limitations': 'Demo only'}],
            'questions': [{'question': 'Why?', 'answer': 'Because', 'evidence': ['code-1'],
                           'limitations': 'Not measured'}]}


class BuildTests(unittest.TestCase):
    def setUp(self):
        scratch = Path.home() / '.hermes-personal/cache/scratch'
        scratch.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=scratch)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.path = self.root / 'plan.json'

    def build(self, data=None, out=None):
        self.path.write_text(json.dumps(plan() if data is None else data), encoding='utf-8')
        return builder.build(self.path, out or self.root / 'out')

    def reject(self, data):
        with self.assertRaises(builder.PlanError):
            self.build(data)
        self.assertFalse((self.root / 'out').exists())

    def test_build_outputs(self):
        self.build()
        self.assertEqual(sorted(p.name for p in (self.root / 'out').iterdir()),
                         ['questions.md', 'script.md', 'slideshow.html'])
        html = (self.root / 'out/slideshow.html').read_text(encoding='utf-8')
        for token in ['ArrowRight', 'Home', 'End', '@media print', 'prefers-reduced-motion',
                      'audience', 'aria-pressed', 'src/demo.py', 'notes hidden']:
            self.assertIn(token, html)

    def test_required_fields_and_types(self):
        for key in plan():
            p = plan(); del p[key]
            with self.subTest(key=key): self.reject(p)
        p = plan(); p['title'] = 4; self.reject(p)
        p = plan(); p['slides'][0]['evidence'] = 'code-1'; self.reject(p)
        p = plan(); p['questions'][0]['answer'] = []; self.reject(p)

    def test_timing(self):
        for value in [0, -1, True, 1.5, '30']:
            p = plan(); p['slides'][0]['seconds'] = value; self.reject(p)
        p = plan(); p['target_seconds'] = 31; self.reject(p)
        p = plan(); p['slides'] = []; self.reject(p)

    def test_evidence_integrity(self):
        p = plan(); p['evidence'].append(copy.deepcopy(p['evidence'][0])); self.reject(p)
        p = plan(); p['slides'][0]['evidence'] = ['missing']; self.reject(p)
        p = plan(); p['questions'][0]['evidence'] = ['missing']; self.reject(p)
        p = plan(); p['evidence'][0]['source'] = ''; self.reject(p)
        p = plan(); p['evidence'][0]['end_line'] = 2; self.reject(p)

    def test_escaping(self):
        p = plan(); attack = '</script><script>alert(1)</script><img src=x onerror=alert(1)>'
        p['title'] = attack; p['slides'][0]['say'] = attack; p['evidence'][0]['text'] = attack
        self.build(p)
        html = (self.root / 'out/slideshow.html').read_text(encoding='utf-8')
        self.assertNotIn(attack, html)
        self.assertIn('&lt;/script&gt;', html)
        self.assertEqual(html.count('<script>'), 1)

    def image_plan(self, asset):
        p = plan(); p['evidence'] = [{'id': 'code-1', 'kind': 'image', 'source': 'demo board',
                                    'asset': asset, 'alt': 'Illustration of board'}]
        return p

    def test_missing_remote_and_escaping_assets(self):
        for asset in ['missing.png', 'https://example.com/x.png', '//host/x.png',
                      '../outside.png', 'C:/outside.png', 'data:image/png;base64,a']:
            with self.subTest(asset=asset): self.reject(self.image_plan(asset))

    def test_svg_embedded_as_data_not_inline(self):
        (self.root / 'demo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"><text>Demo</text></svg>')
        self.build(self.image_plan('demo.svg'))
        html = (self.root / 'out/slideshow.html').read_text(encoding='utf-8')
        self.assertIn('data:image/svg+xml;base64,', html)
        self.assertNotIn('<svg', html)

    def test_active_svg_rejected(self):
        for body in ['<script>alert(1)</script>', '<image href="https://example.com/x"/>',
                     '<rect onclick="alert(1)"/>', '<foreignObject/>', '<style>@import "x";</style>']:
            (self.root / 'demo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg">' + body + '</svg>')
            self.reject(self.image_plan('demo.svg'))

    def test_symlink_escape(self):
        outside = self.root / 'outside'; outside.mkdir()
        (outside / 'demo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        inside = self.root / 'inside'; inside.mkdir()
        try: (inside / 'link.svg').symlink_to(outside / 'demo.svg')
        except OSError as exc: self.skipTest('Symlink privilege unavailable: ' + str(exc))
        self.path = inside / 'plan.json'
        self.reject(self.image_plan('link.svg'))

    def test_output_cannot_overwrite_plan_or_asset(self):
        self.path = self.root / 'slideshow.html'
        with self.assertRaises(builder.PlanError): self.build(out=self.root)
        self.path = self.root / 'plan.json'
        (self.root / 'script.md').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        with self.assertRaises(builder.PlanError): self.build(self.image_plan('script.md'), self.root)

    @unittest.skipUnless(os.name == 'nt', 'Windows junction regression')
    def test_directory_junction_escape(self):
        outside = self.root / 'outside'; outside.mkdir()
        (outside / 'demo.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        inside = self.root / 'inside'; inside.mkdir()
        link = inside / 'linked'
        result = subprocess.run(['cmd.exe', '/c', 'mklink', '/J', str(link), str(outside)],
                                capture_output=True, text=True)
        if result.returncode:
            self.skipTest('Junction unavailable: ' + result.stderr)
        try:
            self.path = inside / 'plan.json'
            self.reject(self.image_plan('linked/demo.svg'))
        finally:
            link.rmdir()

    def test_hardlinked_input_not_overwritten(self):
        self.path = self.root / 'plan.json'
        self.path.write_text(json.dumps(plan()), encoding='utf-8')
        out = self.root / 'out'; out.mkdir()
        try: os.link(self.path, out / 'script.md')
        except OSError as exc: self.skipTest('Hard links unavailable: ' + str(exc))
        original = self.path.read_bytes()
        with self.assertRaises(builder.PlanError): self.build()
        self.assertEqual(self.path.read_bytes(), original)
        self.assertFalse((out / 'slideshow.html').exists())

    def test_output_existing_symlink_rejected(self):
        out = self.root / 'out'; out.mkdir()
        victim = self.root / 'victim'; victim.write_text('unchanged')
        try: (out / 'script.md').symlink_to(victim)
        except OSError as exc: self.skipTest('Symlink privilege unavailable: ' + str(exc))
        with self.assertRaises(builder.PlanError): self.build()
        self.assertEqual(victim.read_text(), 'unchanged')

    def test_example_snapshot_and_cli(self):
        example = ROOT / 'examples/plan.json'
        data = json.loads(example.read_text(encoding='utf-8'))
        for item in data['evidence']:
            if item['kind'] == 'code':
                lines = (example.parent / item['source']).read_text(encoding='utf-8').splitlines()
                self.assertEqual('\n'.join(lines[item['start_line'] - 1:item['end_line']]), item['text'])
            elif item['kind'] == 'devlog':
                self.assertIn(item['text'], (example.parent / 'devlog.md').read_text(encoding='utf-8'))
        result = subprocess.run([sys.executable, str(ROOT / 'build.py'), str(example), '--out',
                                 str(self.root / 'out')], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(list((self.root / 'out').iterdir())), 3)

    def test_malformed_nested_values(self):
        for section, value in [('evidence', [None]), ('slides', [None]), ('questions', [None])]:
            p = plan(); p[section] = value; self.reject(p)
        for section in ['evidence', 'slides', 'questions']:
            p = plan(); p[section] = {}; self.reject(p)
        p = plan(); p['target_seconds'] = True; self.reject(p)

    def test_cli_failure_no_traceback_or_output(self):
        self.path.write_text('{broken', encoding='utf-8')
        result = subprocess.run([sys.executable, str(ROOT / 'build.py'), str(self.path), '--out',
                                 str(self.root / 'out')], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Error:', result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertFalse((self.root / 'out').exists())


if __name__ == '__main__':
    unittest.main()
