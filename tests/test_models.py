import unittest
from src import models as m
class TestModels(unittest.TestCase):
 def test_unit(self): self.assertEqual(m.unit_price(219,10),21.9)
 def test_entry(self): self.assertEqual(m.entry_cost(10,12,10,50),250)
 def test_weight(self): self.assertEqual(m.weighted([80,float('nan')],[25,75]),(80,.25))
 def test_stats(self): self.assertEqual(m.stats([1,2,3])['mediana'],2)
 def test_price(self): self.assertAlmostEqual(m.pricing(20,10,.1,10)['total'],80)
 def test_metrics(self): self.assertIsNone(m.metrics(0,100,0,0,0,20)['CAC'])
 def test_clv(self): self.assertEqual(m.clv(100,1,0,3),300)
 def test_alloc(self): self.assertAlmostEqual(m.allocate(100,[1,2],[100,60])[1],160)
 def test_sim(self): self.assertEqual(m.simulate(10,0,20,100)[1]['prob_perdida'],1)
 def test_invalid(self):
  with self.assertRaises(ValueError): m.unit_price(10,0)
if __name__=='__main__': unittest.main()
