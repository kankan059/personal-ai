import unittest,tkinter as tk,re
import notebook as n,reply_layout as layout
class LayoutTest(unittest.TestCase):
    def test_all_chats(self):
        from unittest.mock import patch
        import brain,study,json
        items=[('heading','Options'),('bullet','One'),('bullet','Two'),
               ('table','A | B\n1 | 2'),('code','if True:\n    print(1)')]
        reply=dict(response=json.dumps(dict(blocks=[dict(kind=k,text=t) for k,t in items])))
        with patch.object(brain,'ensure_ollama'),patch.object(brain,'request',return_value=reply),patch.object(study,'reference',return_value=('','')):
            for msg in (brain.chat('My options?',[]),brain.chat('My options?',[],True),study.teach('Learn anything','My options?',[])):
                self.assertIn('## Options\n\n- One\n- Two\n\n| A | B |\n| --- | --- |\n| 1 | 2 |',msg)
                self.assertIn('```\nif True:\n    print(1)\n```',msg)
                self.assertEqual(n.tidy(msg),msg)
    def test_format_priority(self):
        self.assertEqual(layout.choose('compare a vs b with code',[]),'adaptive')
        self.assertEqual(layout.choose('roadmap as a table',[]),'adaptive')
        self.assertEqual(layout.choose('one sentence',[]),'')
        self.assertEqual(layout.blocks([dict(kind='paragraph',text='Hello!')]),'Hello!')
    def test_screenshot(self):
        txt="Here's what we'll cover: 1. **What is cybersecurity?** (Intro) 2. **Passwords and authentication** (Strong passwords) 3. **Encryption basics** (Data) 4. **Common threats** (Phishing) 5.: **Hands-on practice** (Examples) 6. **Ethics and responsibility** (Why it matters)."
        result=n.tidy(txt)
        self.assertEqual(len(re.findall(r'(?m)^\d\. ',result)),6)
        self.assertEqual(n.tidy(result),result)
        root=tk.Tk();root.withdraw()
        try:
            w=tk.Text(root);n.theme(w);n.render(w,txt)
            self.assertEqual(len(w.tag_ranges('number')),12)
            self.assertEqual(len(w.tag_ranges('bold')),12)
            print(w.get('1.0','end'))
        finally:root.destroy()
    def test_numbers(self):
        for s in ['Use Python 3.12 and version 2.0.', '1. first\n2. second','| 1. A | 2. B |',chr(96)*3+'python\nprint("1. A 2. B")\n'+chr(96)*3]:
            self.assertEqual(n.tidy(s),s)
    def test_mode(self):
        self.assertEqual(layout.mode('make a roadmap than i can follow',[]),'roadmap')
        self.assertEqual(layout.mode('one sentence roadmap',[]),'')
if __name__=='__main__':unittest.main()
