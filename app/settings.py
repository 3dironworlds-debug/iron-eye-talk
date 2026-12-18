import json, os, tempfile
from pathlib import Path
DEFAULT={'dwell_ms':800,'camera':0,'width':640,'height':480,'fps':20,'smoothing':0.72,'blink_enabled':False,'blink_frames':4,'calibration':None,'profile':'پیش‌فرض'}
class Settings:
 def __init__(self,base): self.path=Path(base)/'config'/'settings.json'; self.data=DEFAULT.copy(); self.load()
 def load(self):
  try:self.data.update(json.loads(self.path.read_text(encoding='utf-8')))
  
  except:pass
 def save(self):
  self.path.parent.mkdir(parents=True,exist_ok=True)
  with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=self.path.parent,delete=False) as f:
   json.dump(self.data,f,ensure_ascii=False,indent=2); name=f.name
  os.replace(name,self.path)
