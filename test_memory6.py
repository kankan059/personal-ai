import tempfile,unittest,sys
from pathlib import Path
from unittest.mock import patch
import memory6 as m
sys.path[:0]=['docdeps','voice5deps']
class MemoryTests(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory(dir='.')
        self.addCleanup(t.cleanup)
        self.root=Path(t.name)
        self.patch=patch.object(m,'DB',self.root/'test.sqlite3')
        self.patch.start()
        self.addCleanup(self.patch.stop)
    def test_recall(self):
        m.remember('Memory','name','Call me Jay')
        m.remember('Correction','What does COUNT(column) do?','SQL skips nulls')
        self.assertIn('skips nulls',m.retrieve('SQL count examples')[0])
        self.assertNotIn('skips nulls',m.retrieve('stack')[0])
        self.assertIn('Jay',m.retrieve('stack')[0])
        m.remove(m.entries()[0][0])
        self.assertNotIn('skips nulls',m.retrieve('count')[0])
    def test_files(self):
        from docx import Document
        from pypdf import PdfWriter
        from pypdf.generic import DecodedStreamObject,DictionaryObject,NameObject as N
        d=Document();d.add_paragraph('alpha word');d.save(self.root/'a.docx')
        (self.root/'b.md').write_text('beta markdown')
        pdf=PdfWriter();p=pdf.add_blank_page(width=200,height=200)
        font=DictionaryObject({N('/Type'):N('/Font'),N('/Subtype'):N('/Type1'),N('/BaseFont'):N('/Helvetica')})
        p[N('/Resources')]=DictionaryObject({N('/Font'):DictionaryObject({N('/F1'):font})})
        stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 10 50 Td (gamma text) Tj ET')
        p[N('/Contents')]=stream
        pdf.write(str(self.root/'c.pdf'))
        for f,key in [('a.docx','alpha'),('b.md','beta'),('c.pdf','gamma')]:
            m.index(self.root/f)
            self.assertIn(f,m.retrieve(key)[1])
            m.remove(m.entries()[0][0])
            self.assertFalse(m.retrieve(key)[1])
