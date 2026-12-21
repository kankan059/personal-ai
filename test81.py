import unittest,study
class Lessons(unittest.TestCase):
    def test_journey(self):
        turns=[dict(role='assistant',content='Day 04. v.reserve(10);')]
        def ask(q):
            a=study.teach('DSA',q,turns)
            turns.extend([dict(role='user',content=q),dict(role='assistant',content=a)])
            return a
        intro=ask('lets start with day 1')
        self.assertIn('Day 1 ·',intro)
        self.assertNotIn('vector',intro)
        self.assertIn('jar',ask('samajh nehi aaya'))
        q=ask('Quiz me on the current topic.')
        self.assertIn('?',q)
        self.assertNotIn('**Output**',q)
        self.assertNotEqual(q,ask('Quiz me on the current topic.'))
        self.assertIn('starting',ask('Give me one hint, no solution.'))
        self.assertIn('**Output** 13',ask('Show solution'))
    def test_sources(self):
        self.assertEqual(study.reference('DSA','day 1',[]),('',''))
        self.assertIn('Day-03',study.reference('DSA','start day 3',[])[0])
