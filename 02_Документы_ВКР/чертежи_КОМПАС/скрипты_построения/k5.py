# Обёртки KOMPAS API5, сгенерированные makepy из tlb-файлов C:\kompas\Bin (без регистрации в реестре)
from kmod import *
import importlib, sys
GP = "win32com.gen_py."
API5 = importlib.import_module(GP + "0422828C-F174-495E-AC5D-D31014DBBE87x0x1x0")   # Kompas6API5
C   = importlib.import_module(GP + "75C9F5D0-B5B8-4526-8681-9903C567D2EDx0x1x0")   # Kompas6Constants
C3  = importlib.import_module(GP + "2CAF168C-7961-4B90-9DA2-701419BEEFE3x0x1x0")   # Kompas6Constants3D
def consts(mod):
    out = {}
    for nm in dir(mod):
        v = getattr(mod, nm)
        if isinstance(v, (int, float)) and not nm.startswith("_"): out[nm] = v
        elif isinstance(v, type):
            for a, b in vars(v).items():
                if isinstance(b, (int, float)) and not a.startswith("_"): out[a] = b
    return out
KONST = consts(C); KONST3 = consts(C3)
if __name__ == "__main__":
    print(len(KONST), len(KONST3), "constants")
    for k, ko in connect2():
        pass
def connect2():
    k = w.Dispatch("KOMPAS.Application.5")
    return k, API5.KompasObject(k._oleobj_)

def T(obj):
    """Приводит возвращённый COM-объект к типизированной обёртке API5 по имени интерфейса."""
    if obj is None or isinstance(obj, (int, float, str, bool, tuple, bytes)):
        return obj
    ole = getattr(obj, "_oleobj_", obj)
    try:
        name = ole.GetTypeInfo().GetDocumentation(-1)[0]
        cls = getattr(API5, name, None)
        if cls is not None:
            return cls(ole)
    except Exception as e:
        pass
    return obj

def PS(kind):
    """ksGetParamStruct с приведением типа."""
    return T(ko_global.GetParamStruct(kind))

ko_global = None
def kompas():
    global ko_global
    if ko_global is None:
        k, ko_global = connect2()
        ko_global.Visible = True
    return ko_global
