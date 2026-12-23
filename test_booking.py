import tempfile,unittest
from pathlib import Path
from datetime import datetime,timedelta
from booking import IST,reserve,available,cancel,check_in,bookings
class BookingTest(unittest.TestCase):
    def test_book_conflict_cancel_and_checkin(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db.sqlite3'; now=datetime(2026,12,23,12,tzinfo=IST); start=now+timedelta(hours=1)
            ref,code=reserve(path,'DEMO-RNC-1',start,60,now)
            self.assertFalse(available(path,'DEMO-RNC-1',start+timedelta(minutes=30),30,now))
            self.assertTrue(available(path,'DEMO-RNC-1',start+timedelta(minutes=60),30,now))
            with self.assertRaises(ValueError):reserve(path,'DEMO-RNC-1',start,30,now)
            self.assertTrue(available(path,'DEMO-RNC-2',start,60,now))
            with self.assertRaises(ValueError):check_in(path,ref,'000000',start)
            with self.assertRaises(ValueError):check_in(path,ref,code,now)
            cancel(path,ref)
            self.assertTrue(available(path,'DEMO-RNC-1',start,60,now))
            ref,code=reserve(path,'DEMO-RNC-1',start,60,now)
            check_in(path,ref,code,start)
            self.assertIn('Checked in',[b['status'] for b in bookings(path)])
            with self.assertRaises(ValueError):cancel(path,ref)
            with self.assertRaises(ValueError):reserve(path,'DEMO-RNC-1',now-timedelta(hours=1),30,now)
if __name__=='__main__':unittest.main()
