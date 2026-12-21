"""Reuse only the existing verified GitHub archive chunks. No archive upload."""
from range_archive import *
from concurrent.futures import ThreadPoolExecutor
import time
def get(p,i,run,tmp):
    folder=tmp/name(p,i)
    for trial in range(5):
        try:
            subprocess.run(['gh','run','download',run,'--repo',repo,'--name',name(p,i),'--dir',str(folder)],stdout=sys.stderr,check=True,timeout=480)
            return verify(p,i,folder)
        except Exception:
            shutil.rmtree(folder,ignore_errors=True)
            if trial==4:raise
            time.sleep(5*2**trial)
repo=os.environ['GITHUB_REPOSITORY']
for run in ['50111522806','49868527002','49744959442','49701536198']:
    with tempfile.TemporaryDirectory() as td,ThreadPoolExecutor(max_workers=2) as pool:
        tmp=Path(td)
        subprocess.run(['gh','run','download',run,'--repo',repo,'--name','archive-plan','--dir',td],check=True,stdout=sys.stderr)
        p=read(tmp/'archive_plan.json');check_plan(p)
        ii=list(indices(p))
        assert len(sources(p,repo,[run]))==len(ii)
        jobs={i:pool.submit(get,p,i,run,tmp) for i in ii[:2]}
        h=hashlib.sha256()
        for i in ii:
            f=jobs.pop(i).result()
            with f.open('rb') as src:
                while data:=src.read(1048576):
                    h.update(data)
                    sys.stdout.buffer.write(data)
            shutil.rmtree(f.parent)
            if i+2<len(ii): jobs[i+2]=pool.submit(get,p,i+2,run,tmp)
            print(run,i,file=sys.stderr,flush=True)
        print(run,h.hexdigest(),file=sys.stderr,flush=True)
