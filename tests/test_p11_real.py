import sys
import unittest
from decimal import Decimal as D
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from p11_real import num, county, weights, record, fit_records, national, station_audit, run

class RealAuditTests(unittest.TestCase):
    def test_numeric(self):
        self.assertEqual(num('1,234.5'),D('1234.5'))
        self.assertIsNone(num('-',dash=True))
        for x in ['-1','NaN','Infinity']:
            with self.assertRaises(ValueError): num(x)
    def test_county_alias(self):
        self.assertEqual(county('連江縣 \n(馬祖)'), '連江縣')
        self.assertEqual(county('台南市'),'臺南市')
        with self.assertRaises(ValueError): county('總計')
    def test_weights_scope(self):
        rows=[record(2025,'臺南市','pv',D(3),'fit','a',1),
              record(2025,'臺北市','pv',D(1),'fit','a',2),
              record(2025,'臺北市','pv',D(9),'approval','b',3)]
        result=weights(rows)
        self.assertEqual(sum(r['weight'] for r in result if r['scope']=='fit'),1)
        self.assertEqual(next(r['weight'] for r in result if r['scope']=='approval'),1)
    def test_zero_denominator(self):
        self.assertIsNone(weights([record(2025,'臺南市','pv',D(0),'fit','a',1)])[0]['weight'])
    def test_fit_missing_counties(self):
        row={'年度':'114','縣市':'台南市','太陽光電躉購容量(KW)':'100','太陽光電本年累計購電度數(度)':'100',
             '風力躉購容量(KW)':'0','風力本年累計購電度數(度)':'0'}
        with self.assertRaisesRegex(ValueError,'missing FIT county'): fit_records([row])
        with self.assertRaisesRegex(ValueError,'duplicate'): fit_records([row,row])
    def test_national_unit(self):
        with self.assertRaisesRegex(ValueError,'unit'): national([{'單位':'kW'}],True)
    def test_duplicate_station_quarantined(self):
        row={'年度/Year':'2025','月份/Month':'01','發電站名稱/Name of The Power Station':'test',
             '裝置容量(瓩)/Installed Capacity(kW)':'100','發電量(度)/Power Generation(kWh)':'100',
             '平均單位裝置容量每日發電量/Average of Each Unit Power Generatioon Per Day':'1'}
        good, dup=station_audit([row,dict(row)])
        self.assertEqual(good,[])
        self.assertEqual(dup[0]['raw_rows'],[2,3])
    def test_missing_source(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(ValueError,'expected one source'):run(Path(d),Path(d)/'out')
