import sys,unittest
from decimal import Decimal
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from bids.spatial import normalize,aggregate,crosscheck,grid_weights,svg_bars,DataError
RAW='年度,縣市,太陽光電躉購容量(KW)\n113,臺南市,"2,000"\n113,嘉義縣,1000\n112,臺南市,500\n'.encode()
def load(raw=RAW):
 return normalize(raw,source_id='tp_fit_county',retrieved_at='2026-12-31T15:00:00+08:00',filename='SIMULATED.csv')
class P11Tests(unittest.TestCase):
 def test_rows(self):self.assertEqual(len(load()['records']),3)
 def test_year_roc(self):self.assertEqual(load()['records'][0]['year'],2023)
 def test_capacity_and_sum(self):self.assertEqual(Decimal(aggregate(load(),2024)['total_mw']),3)
 def test_weights(self):self.assertEqual(sum(Decimal(x['weight']) for x in aggregate(load(),2024)['weights']),1)
 def test_scope_mismatch(self):self.assertEqual(crosscheck(aggregate(load(),2024),'5')['status'],'NOT_COMPARABLE')
 def test_scope_pass(self):
  x=aggregate(load(),2024);self.assertEqual(crosscheck(x,'3',national_scope=x['scope'])['status'],'PASS')
 def test_scope_fail(self):
  x=aggregate(load(),2024);self.assertEqual(crosscheck(x,'4',national_scope=x['scope'])['status'],'FAIL')
 def test_missing(self):
  for v in ('','-','NaN','inf','-10','wrong'):
   self.assertEqual(len(load(('年度,縣市,太陽光電躉購容量(KW)\n113,臺南市,'+v+'\n').encode())['errors']),1)
 def test_duplicates(self):self.assertEqual(len(load(RAW+'113,臺南市,5\n'.encode())['errors']),1)
 def test_unknown_county(self):self.assertEqual(len(load('年度,縣市,太陽光電躉購容量(KW)\n113,全國,1\n'.encode())['errors']),1)
 def test_header_drift(self):
  with self.assertRaises(DataError):load(b'year,county,capacity\n113,A,1\n')
 def test_timezone(self):
  with self.assertRaises(DataError):normalize(RAW,source_id='tp_fit_county',retrieved_at='2026-12-31',filename='x')
 def test_alias(self):
  x=load('年度,縣市,太陽光電躉購容量(KW)\n113,台南市,200\n'.encode());self.assertEqual(x['records'][0]['county'],'臺南市')
 def test_grid_points(self):
  pts=[dict(facility_id='a',latitude=23.1,longitude=120.2,capacity_mw=1,location_quality='verified_facility_point')]
  self.assertEqual(grid_weights(pts)['total_mw'],'1')
 def test_reject_centroid(self):
  with self.assertRaises(DataError):grid_weights([dict(facility_id='a',location_quality='county_centroid')])
 def test_svg_escaping(self):self.assertIn('&lt;SIM&gt;',svg_bars(aggregate(load(),2024),label='<SIM>'))
if __name__=='__main__':unittest.main()
