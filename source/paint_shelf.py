from chromatophores import *
from shelf import library
def paint_entry(row):return paint(row)
if __name__=='__main__':
    items=library()
    if sys.argv[1:]:items=[r for r in items if str(r.id) in sys.argv[1:]]
    with ProcessPoolExecutor(max_workers=5) as pool:
        for name in pool.map(paint_entry,items,chunksize=1):print(name,flush=True)
