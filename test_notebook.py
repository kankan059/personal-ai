import unittest,tempfile,tkinter as tk
from pathlib import Path
from unittest.mock import patch
import json,notebook as n
class TestNotes(unittest.TestCase):
    def test_prompt(self):
        for x in ('Git notes bana do','Day 1 .md','make notes about C++','markdown notes'):
            self.assertTrue(n.requested(x))
        self.assertFalse(n.requested('my notes'))
        self.assertFalse(n.requested('forget notes'))
    def test_preview(self):
        obj=dict(title='Git Day 1',overview='Learning Git',steps='1. Initialize\n2. Check',example='git init\ngit status',practice='Try it.',takeaway='Use Git.')
        with patch.object(n.b,'ensure_ollama'),patch.object(n.b,'request',return_value=dict(response=json.dumps(obj))):
            body=n.generate('Git notes',[],'','')
        self.assertIn('```powershell',body)
        root=tk.Tk();root.withdraw()
        try:
            with tempfile.TemporaryDirectory(dir='.') as d:
                with patch.object(n,'save_file',wraps=lambda a,b:original(a,b,Path(d))) as save:
                    n.preview(root,body)
                    root.update_idletasks()
                    win=root.winfo_children()[0]
                    controls=win.winfo_children()[0].winfo_children()
                    save.assert_not_called()
                    controls[1].invoke()
                    controls[2].invoke()
                    controls[2].invoke()
                    files=list(Path(d).glob('*.md'))
                    self.assertEqual(len(files),2)
                    self.assertEqual(files[0].read_text('utf8').strip(),body.strip())
        finally:root.destroy()
original=n.save_file
if __name__=='__main__':unittest.main()
