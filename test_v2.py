from workspace_v2 import Store,answer
from pathlib import Path
import tempfile,unittest
class TestV2(unittest.TestCase):
    def test_store(self):
        with tempfile.TemporaryDirectory(dir='.') as d:
            path=Path(d)/'test.db'
            s=Store(path)
            a=s.new();s.add(a,'user','My dog is called Ludo.')
            for n in range(18):s.add(a,'assistant','Sample '+str(n))
            i=s.new(True);s.add(i,'user','My dog is called Coco.')
            s.db.close()
            s=Store(path)
            self.assertEqual(s.recent('Ludo')[0][0],a)
            self.assertIn('Ludo',str(s.context(a,'My dog?')))
            self.assertNotIn('Coco',str(s.context(a,'My dog?')))
            self.assertEqual(len(s.rows(a)),19)
            self.assertIn('practise SQL',answer('add task practise SQL then show tasks',[],False,path))
            self.assertIn('completed',answer('complete task 1',[],False,path))
            self.assertIn('clear',answer('my tasks',[],False,path))
            self.assertIn('RAM',answer('check RAM then check battery',[],False,path))
            s.db.close()
if __name__=='__main__':unittest.main()
