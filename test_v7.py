import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import memory6 as m,reasoning7 as r
class Tests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(r.calculate('What is 18 * (7 + 3)?'),'180')
        self.assertEqual(r.calculate('0.1 + 0.2'),'3/10 (≈ 0.3)')
        for bad in ['1/0','2**100','open("a")','2026-01-02']:
            self.assertIsNone(r.calculate(bad))
    def test_memory(self):
        with tempfile.TemporaryDirectory(dir='.') as t,patch.object(m,'DB',Path(t)/'test.sqlite3'):
            m.remember('Memory','language','old')
            m.edit(m.entries()[0][0],'Hinglish',True)
            for j in range(7):m.remember('Memory',str(j),'other')
            m.remember('Correction','stack','remove newest')
            m.remember('Checkpoint','PostgreSQL','next joins')
            self.assertIn('remove newest',m.retrieve('LIFO')[0])
            self.assertIn('remove newest',m.retrieve('next example',[dict(role='user',content='stack')])[0])
            self.assertIn('Hinglish',m.retrieve('new chat')[0])
            self.assertIn('next joins',m.retrieve('resume postgres')[0])
            self.assertNotIn('next joins',m.retrieve('unrelated')[0])
    def test_modes(self):
        self.assertTrue(r.needed('Auto','debug recursion'))
        self.assertFalse(r.needed('Auto','hello'))
        self.assertFalse(r.needed('Off','debug recursion'))
        self.assertEqual(r.independent(lambda *args: {},'model','q',''),'')

    def test_examples(self):
        self.assertIn('[9]',r.exact_example('Push 9 then 4 onto an empty stack. Pop once. Which number remains?'))
        self.assertEqual(r.exact_example('A stack starts empty. Push 3 then 8 then pop once. What remains? Just the number.'),'3')
        self.assertTrue(r.exact_example('len([2,4,6,8][::2])').startswith('2'))

    def test_resume(self):
        import brain
        mock=patch.object(brain,'ensure_ollama')
        mock.start()
        self.addCleanup(mock.stop)
        with tempfile.TemporaryDirectory(dir='.') as t,patch.object(m,'DB',Path(t)/'test.sqlite3'):
            m.remember('Checkpoint','Stack','Last practice stack was [5,7,9] with 9 on top.')
            self.assertIn('[5]',brain.chat('Resume stack practice. If I pop twice what remains? One sentence.',[]))
            m.remember('Checkpoint','Stack','Last practice stack was [1,2,4,6] with 6 on top.')
            self.assertIn('[1, 2]',brain.chat('Continue stack. Pop twice. What remains?',[]))
