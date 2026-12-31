import unittest,tempfile
from pathlib import Path
from verify_preflight_receipt import validate,digest
class ReceiptTests(unittest.TestCase):
    def test_binding_and_rejections(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'voice';q=Path(t)/'encoded';p.write_bytes(b'voice');q.write_bytes(b'aac')
            r={'pass':True,'frames':773,'voice_sha256':digest(p),'audio_only_sha256':digest(q),'asr':{'pass':True,'exact_asr':True,'source_words':51,'decoded_words':51,'within_180ms':51}}
            self.assertTrue(validate(r,p,773,q)['pass'])
            self.assertFalse(validate(r,p,794,q)['pass'])
            for change in [{'pass':False},{'voice_sha256':'0'*64},{'audio_only_sha256':'0'*64},{'asr':{'pass':True,'exact_asr':False}}]:
                self.assertFalse(validate({**r,**change},p,773,q)['pass'])
if __name__=='__main__':unittest.main()
