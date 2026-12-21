import unittest
import language5 as l
import speaker as s

class Mira51(unittest.TestCase):
    def test_switch(self):
        history=[dict(role='user',content='What is a stack?'),dict(role='assistant',content='Ha! 😁')]
        for q in ('hinglish me answer de','hnglish me bol','Hinglish mein batao'):
            self.assertFalse(l.english(q))
            self.assertIn('What is a stack?',l.question(q,history))
        self.assertTrue(l.english('bhai English me batao'))
        self.assertTrue(l.english('What happens next?',history))
        self.assertFalse(l.english('isko example se samjhao'))
    def test_laugh(self):
        self.assertTrue(s.should_laugh('Ha! 😁',True))
        self.assertFalse(s.should_laugh('Ha! 😁',False))
        self.assertTrue(s.should_laugh('Punchline!',True,'ek joke sunao'))
        self.assertFalse(s.should_laugh('Sorry, I am sad.',True))
        self.assertFalse(s.should_laugh('Hi there!',True))
