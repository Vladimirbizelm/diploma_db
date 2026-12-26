# -*- coding: utf-8 -*-
import os,glob,NXOpen,NXOpen.UF
from collections import Counter
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=max(glob.glob(os.path.join(root,'04*','*25.12','pilot_50_*','IMRUV_25_12_pravyy_pilot.prt')),key=os.path.getmtime)
s=NXOpen.Session.GetSession()
a,status=s.Parts.OpenBaseDisplay(src)
uf=NXOpen.UF.UFSession.GetUFSession()
u=[a.UnitCollection.FindObject(n) for n in ("SquareMilliMeter","CubicMilliMeter","Gram","MilliMeter","Newton")]
with open(os.path.join(os.path.dirname(src),'Контроль_NX.txt'),'w',encoding='utf-8-sig') as f:
 def log(*args):print(*args,file=f,flush=True)
 total=Counter()
 comps=a.ComponentAssembly.RootComponent.GetChildren()
 log('Компонентов',len(comps))
 for c in comps:
  p=c.Prototype
  if not p.IsFullyLoaded:p.LoadFully()
  idx=p.Name.split('_')[1][1:]
  if idx in ['10','11','18']:continue
  for b in p.Bodies:
   if not b.IsSolidBody:continue
   ob=c.FindOccurrence(b)
   if ob is None:
    log('MISSING',idx);continue
   vol=a.MeasureManager.NewMassProperties(u,0.99999,[ob]).Volume
   m=vol*b.Density/1000000.
   log(idx,round(m,3),round(b.Density,1),[round(x,3) for x in uf.ModlGeneral.AskBoundingBox(ob.Tag)])
   total['опора' if idx in ('60','61','62','63','64') else 'агрегат']+=m
 for b in a.Bodies:
  if b.IsSolidBody:
   m=a.MeasureManager.NewMassProperties(u,0.99999,[b]).Volume*b.Density/1e6
   log('пружина',b.Name,round(m,3),[round(x,3) for x in uf.ModlGeneral.AskBoundingBox(b.Tag)])
   total['агрегат']+=m
 log('Массы, г',dict(total))

objs=[]
for c in a.ComponentAssembly.RootComponent.GetChildren():
 p=c.Prototype
 if not p.IsFullyLoaded:p.LoadFully()
 if p.Name.split('_')[1][1:] not in ['10','11','18']:
  objs.extend(c.FindOccurrence(b) for b in p.Bodies if b.IsSolidBody)
objs.extend(b for b in a.Bodies if b.IsSolidBody)
stl=s.DexManager.CreateStlCreator()
stl.ExportSelectionBlock.SetArray(objs)
stl.ChordalTol=0.07
stl.AngularTol=6.
stl.OutputType=NXOpen.STLCreator.OutputTypeEnum.Binary
stl.OutputFile=os.path.splitext(src)[0]+'.stl'
stl.Commit()
stl.Destroy()
print(len(objs))
