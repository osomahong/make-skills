import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from fidelity import FIELDS,validate
from four import check_briefs

class ReferenceTest(unittest.TestCase):
    def setUp(self):
        self.data={k:{f:dict(ok=True,evidence='테스트 근거') for f in (*FIELDS,'identity')} for k in 'ABCD'}

    def test_complete(self):
        self.assertEqual(validate(self.data,'ABCD'),[])

    def test_any_failure_including_pinned_a(self):
        for key in 'ABCD':
            self.data[key]['transfer']['ok']=False
            self.assertEqual(validate(self.data,'ABCD'),[key+' transfer: 테스트 근거'])
            self.data[key]['transfer']['ok']=True

    def test_missing_evidence(self):
        self.data['D']['legibility']['evidence']=''
        with self.assertRaises(ValueError):
            validate(self.data,'ABCD')

    def test_copy_and_repeated_layout(self):
        for field in ('originality','variety'):
            self.data['C'][field]['ok']=False
            self.assertTrue(validate(self.data,'ABCD'))
            self.data['C'][field]['ok']=True
        briefs={k:dict(concept=k,layout=k,copy='제품',transfer='근거') for k in 'ABCD'}
        briefs['common']='목표'
        check_briefs(briefs)
        briefs['D']['layout']=' A '
        with self.assertRaises(ValueError):
            check_briefs(briefs)

    def test_partial(self):
        self.data['B']['identity']['ok']='partial'
        self.assertTrue(validate(self.data,'ABCD'))

if __name__=='__main__':
    unittest.main()
