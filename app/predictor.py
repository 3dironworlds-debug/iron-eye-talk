from pathlib import Path
from collections import Counter
class Predictor:
 def __init__(self,path,user_path=None):
  self.words=[]; self.user_path=Path(user_path) if user_path else None; self.learned=Counter()
  p=Path(path)
  if p.exists():
   for line in p.read_text(encoding='utf-8').splitlines():
    if not line.strip() or line.startswith('#'):continue
    a=line.split('\t'); w=a[0].strip()
    try:f=int(a[1]) if len(a)>1 else 1
    except:f=1
    if w:self.words.append((w,f))
  if self.user_path and self.user_path.exists():
   for line in self.user_path.read_text(encoding='utf-8').splitlines():
    a=line.split('\t');
    if len(a)==2:
     try:self.learned[a[0]]+=int(a[1])
     except:pass
  self.words.sort(key=lambda x:x[1],reverse=True)
 def suggest(self,prefix,limit=5):
  prefix=(prefix or '').strip(); scores={w:f+self.learned[w]*500 for w,f in self.words if (not prefix or w.startswith(prefix)) and w!=prefix}
  for w,c in self.learned.items():
   if (not prefix or w.startswith(prefix)) and w!=prefix:scores[w]=max(scores.get(w,0),c*500)
  return [w for w,_ in sorted(scores.items(),key=lambda x:x[1],reverse=True)[:limit]]
 def learn_text(self,text):
  for w in text.replace('\n',' ').split():
   if len(w)>1:self.learned[w]+=1
  if self.user_path:
   self.user_path.parent.mkdir(exist_ok=True); self.user_path.write_text('\n'.join(f'{w}\t{c}' for w,c in self.learned.most_common()),encoding='utf-8')
