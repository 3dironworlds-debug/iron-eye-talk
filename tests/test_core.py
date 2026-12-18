import unittest,tempfile
import numpy as np
from app.precision import PrecisionModel
from app.settings import Settings
from app.predictor import Predictor
class Tests(unittest.TestCase):
 def test_short(self):
  with self.assertRaises(ValueError):PrecisionModel().fit([[0]*6],[[0,0]])
 def test_invalid_load(self):self.assertFalse(PrecisionModel().load({'wx':[1]}))
 def test_fit(self):
  rng=np.random.default_rng(42); x=rng.normal(size=(90,6)); y=np.tile([[a,b] for a in [.1,.5,.9] for b in [.1,.5,.9]],(10,1)); m=PrecisionModel(); m.fit(x,y); self.assertTrue(PrecisionModel().load(m.dump())); self.assertTrue(np.isfinite(m.predict(x[0])).all())
 def test_settings(self):
  with tempfile.TemporaryDirectory() as d:
   s=Settings(d); s.data['language']='en'; s.save(); self.assertEqual(Settings(d).data['language'],'en')
 def test_words(self):self.assertIn('hello',Predictor('data/words_en.txt').suggest('he'))
