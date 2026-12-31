import sys,unittest
from pathlib import Path
from io import BytesIO
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from p11_download import fetch
class Response(BytesIO):status=200
class DownloadTests(unittest.TestCase):
 def test_fetched(self):
  x,m=fetch('tp_fit_county',opener=lambda req,timeout:Response(b'year,cap\n1,2\n'))
  self.assertEqual(m['bytes'],len(x))
 def test_size(self):
  with self.assertRaises(ValueError):fetch('tp_fit_county',opener=lambda req,timeout:Response(b'a'*30),max_bytes=5)
 def test_html(self):
  with self.assertRaises(ValueError):fetch('tp_fit_county',opener=lambda req,timeout:Response(b'<!doctype html>login'))
 def test_not_whitelisted(self):
  with self.assertRaises(ValueError):fetch('bad',opener=lambda req,timeout:Response(b'abc'))
 def test_offline(self):
  def error(req,timeout):raise OSError('offline')
  with self.assertRaises(OSError):fetch('tp_fit_county',opener=error)
