import unittest
from saga import Lab
class SagaTests(unittest.TestCase):
    def test_success(self):
        a=Lab();a.request('r1',7);a.drain();self.assertEqual(a.reservations['r1']['state'],'CONFIRMED');self.assertEqual(a.notified,{'r1'})
    def test_conflict(self):
        a=Lab();a.request('r1',7);a.request('r2',7);a.drain();self.assertEqual(a.reservations['r2']['state'],'CANCELLED');self.assertEqual(a.vehicles,{7:'r1'})
    def test_duplicate(self):
        a=Lab();a.request('r1',7);event=a.outbox[0];a.handle(event);a.handle(event);a.drain();self.assertEqual(a.notified,{'r1'});self.assertEqual(len(a.processed),3)
    def test_pause(self):
        a=Lab();a.request('r1',7);self.assertEqual(a.reservations['r1']['state'],'PENDING');a.drain();self.assertEqual(a.reservations['r1']['state'],'CONFIRMED')
    def test_reused_id(self):
        a=Lab();a.request('r1',7)
        with self.assertRaises(ValueError):a.request('r1',8)
if __name__=='__main__':unittest.main()
