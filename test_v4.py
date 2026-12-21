import unittest,tempfile
from unittest.mock import patch,Mock
import doctor as d,brain as b,workspace_v2 as w
from pathlib import Path
class TestGuard(unittest.TestCase):
    def test_cancel(self):
        with patch.object(d.sp,'run') as run:
            for key in (*d.SERVICES,'dns'):
                self.assertIn('Cancelled',d.execute(d.Plan(key),lambda text:False))
            with self.assertRaises(ValueError):d.execute(d.Plan('arbitrary'),lambda text:True)
            run.assert_not_called()
    def test_changed_state(self):
        with patch.object(d,'probe',return_value={'svc':[]}),patch.object(d.sp,'run') as run:
            self.assertIn('Skipped',d.execute(d.Plan('Audiosrv'),lambda text:True))
            run.assert_not_called()
    def test_simulated(self):
        snap={'svc':[dict(name='Audiosrv',mode='Auto',status='Stopped')]}
        with patch.object(d,'probe',return_value=snap),patch.object(d.sp,'run',return_value=Mock(returncode=0,stdout=b'RUNNING')) as run:
            self.assertIn('running',d.execute(d.Plan('Audiosrv'),lambda text:True))
            self.assertEqual(run.call_args_list[0].args[0][1:],['start','Audiosrv'])
    def test_local(self):
        with patch.object(b,'approval_required',True),patch.object(b.os,'startfile') as op,patch.object(b,'save') as save,tempfile.TemporaryDirectory(dir='.') as tmp:
            path=Path(tmp)/'app.db'
            store=w.Store(path)
            for q in ('open calculator','forget notes','remember test','add task test','remind me in 1 minute to eat'):
                w.answer(q,[],False,path)
            op.assert_not_called();save.assert_not_called()
            self.assertFalse(store.db.execute('select * from tasks').fetchall())
            store.db.close()
    def test_prompts(self):
        for q in ('My laptop is slow','WiFi nahi chal raha','PostgreSQL not starting','Fix my audio','C drive full','flush DNS'):
            self.assertTrue(d.is_issue(q),q)
        self.assertFalse(d.is_issue('Explain Python arrays'))
if __name__=='__main__':unittest.main()
