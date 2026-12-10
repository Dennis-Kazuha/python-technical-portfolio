import unittest
from pathlib import Path
from main import retrieve, answer
F=Path(__file__).parent/'documents'
class Tests(unittest.TestCase):
    def test_retrieve(self):
        self.assertEqual(retrieve('watchdog timeout',F)[0][1],'controller.txt:1')
    def test_mock(self):
        def fake(payload):
            self.assertIn('40 seconds',payload['messages'][1]['content'])
            return {'message':{'content':'40 seconds [controller.txt:1]'}}
        self.assertIn('40 seconds',answer('watchdog timeout',F,transport=fake))
    def test_no_evidence(self):
        self.assertEqual(answer('pineapple',F),'No matching evidence found.')
if __name__=='__main__': unittest.main()
