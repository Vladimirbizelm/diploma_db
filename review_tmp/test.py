# -*- coding: utf-8 -*-
import os,glob,NXOpen,NXOpen.UF
from collections import Counter
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src=max(glob.glob(os.path.join(root,'04*','*25.12','pilot_50_*','IMRUV_25_12_pravyy_pilot.prt')),key=os.path.getmtime)
s=NXOpen.Session.GetSession()
a,status=s.Parts.OpenBaseDisplay(src)
uf=NXOpen.UF.UFSession.GetUFSession()
u=[a.UnitCollection.FindObject(n) for n in ("SquareMilliMeter","CubicMilliMeter","Gram","MilliMeter","Newton")]

with open(os.path.join(root,"review_tmp","test.txt"),"w") as f:
 for m in ['Modeling','ModlGeneral','Modl']:
  mo=getattr(uf,m,None)
  print(m,[x for x in dir(mo) if 'Interfer' in x],file=f,flush=True)
  if hasattr(mo,'CheckInterference'):
   print(mo.CheckInterference.__doc__,file=f,flush=True)
   bs=list(a.Bodies)
   try:print(mo.CheckInterference(bs[0].Tag,1,[bs[1].Tag]),file=f)
   except Exception as e:print(e,file=f)

