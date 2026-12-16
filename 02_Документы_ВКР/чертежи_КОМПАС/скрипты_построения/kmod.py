# Модуль подключения к КОМПАС-3D через COM (API5)
import os, site, sys, time
base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pyw')
if base not in sys.path:
    site.addsitedir(base)
    for sub in ('pywin32_system32','win32','Pythonwin'):
        p=os.path.join(base,sub)
        if os.path.isdir(p): os.add_dll_directory(p)
import win32com.client as w
import pythoncom

def connect(tries=30):
    last=None
    for i in range(tries):
        try:
            k = w.Dispatch("KOMPAS.Application.5")
            ko = k.KompasObject()
            return k, ko
        except Exception as e:
            last=e; time.sleep(2)
    raise last
