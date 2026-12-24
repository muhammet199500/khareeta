"""اختبارات حاجز البناء (src/tools/hadith_parts.py) على بيانات اصطناعية، ومعها اختبارات Node للأجزاء (parts.test.mjs).

    python3 -m unittest discover -s hadith-finder/tests -p "test_*.py"
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'src', 'tools'))
import hadith_parts  # noqa: E402

CORE = os.path.join(ROOT, 'src', 'assets', 'hadith-core.js')


def node(*a): return subprocess.run(['node', os.path.join(ROOT, *a[0].split('/')), *a[1:]], capture_output=True, text=True, encoding='utf-8')


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='hadith-parts-'); cls.good = os.path.join(cls.tmp, 'good')
        for r in (node('hadith-finder/bench/scale/make_hadith.mjs', '--factor', '0.02', '--out', cls.good), node('hadith-finder/tools/build_index.mjs', '--data', cls.good)):
            if r.returncode: raise RuntimeError(r.stderr)

    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp)

    def setUp(self): self.d = os.path.join(self.tmp, 'd'); shutil.rmtree(self.d, ignore_errors=True); shutil.copytree(self.good, self.d)
    def path(self, *a): return os.path.join(self.d, *a)
    def man(self, change=None):
        m = json.load(open(self.path('manifest.json'), encoding='utf-8'))
        if change: change(m); json.dump(m, open(self.path('manifest.json'), 'w', encoding='utf-8'))
        return m

    def test_accepts_matching_parts(self): self.assertEqual(hadith_parts.problems(self.d, CORE), []); hadith_parts.require(self.d, CORE)

    def test_names_every_damage(self):
        m = self.man(); name = m['parts']['langs']['ar']['docs'][0][0]; data = m['files']['ar']['file']; core = os.path.join(self.tmp, 'core.js'); open(core, 'w').write('//')
        def new_data():
            b = open(self.path(data), 'rb').read().replace('مصطنع'.encode(), 'مصطنعه'.encode(), 1); open(self.path(data), 'wb').write(b); self.man(lambda m: m['files']['ar'].update(sha256=hashlib.sha256(b).hexdigest()))
        cases = [('لم تُقسَّم', lambda: self.man(lambda m: m.pop('parts')), CORE), ('نواة البحث', lambda: None, core), ('جزء ناقص: ' + name, lambda: os.remove(self.path('parts', name)), CORE),
                 ('ملف لا يخص هذه البيانات: x.json', lambda: open(self.path('parts', 'x.json'), 'w').close(), CORE), ('لا يطابق اسمه: ' + name, lambda: open(self.path('parts', name), 'a').write(' '), CORE),
                 ('بيانات اللغة (ar)', new_data, CORE), ('لا تطابق بصماتها', lambda: open(self.path(data), 'a').write(' '), CORE), ('تعذّرت قراءة', lambda: open(self.path('manifest.json'), 'w').write('{'), CORE)]
        for want, damage, c in cases:
            with self.subTest(want):
                self.setUp(); damage(); bad = hadith_parts.problems(self.d, c); self.assertTrue(any(want in x for x in bad), bad)
                with self.assertRaises(SystemExit) as e: hadith_parts.require(self.d, c)
                self.assertIn('توقّف البناء', str(e.exception)); self.assertIn('build_index.mjs', str(e.exception))

    def test_engine_and_generator(self):
        r = subprocess.run(['node', '--test', os.path.join(HERE, 'parts.test.mjs')], capture_output=True, text=True, encoding='utf-8'); self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-1000:])


if __name__ == '__main__': unittest.main()
