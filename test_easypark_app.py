import tempfile,os,unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
class TestEasyParkApp(unittest.TestCase):
    def test_reserve_cancel(self):
        with tempfile.TemporaryDirectory() as tmp:
            old=os.environ.get("EASYPARK_DATA_DIR")
            os.environ["EASYPARK_DATA_DIR"]=tmp
            try:
                at=AppTest.from_file(str(Path(__file__).with_name('app.py')),default_timeout=20).run()
                self.assertFalse(at.exception)
                at.button(key='DEMO-BLR-1').click().run()
                self.assertFalse(at.exception)
                self.assertTrue(at.success)
                self.assertIn('No payment taken',at.success[0].value)
                self.assertTrue(at.button(key='DEMO-BLR-1').disabled)
                cancel_button=next(b for b in at.button if b.label=='Cancel')
                cancel_button.click().run()
                self.assertFalse(at.exception)
                self.assertFalse(at.button(key='DEMO-BLR-1').disabled)
                self.assertTrue(any('Cancelled' in m.value for m in at.markdown))
            finally:
                if old is None: os.environ.pop("EASYPARK_DATA_DIR",None)
                else: os.environ["EASYPARK_DATA_DIR"]=old
if __name__=='__main__':unittest.main()
