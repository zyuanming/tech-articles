import tempfile, subprocess, os, sys, json
from pathlib import Path
output=Path(__file__).resolve().parent
env=os.environ.copy();env.update(GIT_AUTHOR_NAME='Demo Author',GIT_AUTHOR_EMAIL='demo@example.invalid',GIT_COMMITTER_NAME='Demo Author',GIT_COMMITTER_EMAIL='demo@example.invalid',GIT_AUTHOR_DATE='2026-01-01T00:00:00Z',GIT_COMMITTER_DATE='2026-01-01T00:00:00Z',LC_ALL='C',PYTHONDONTWRITEBYTECODE='1')
# Do not touch any existing repository; everything runs inside a fresh temp dir.
with tempfile.TemporaryDirectory(prefix='bisect-example-') as d:
 root=Path(d); repo=root/'sample';repo.mkdir()
 def git(*args):
  r=subprocess.run(['git',*args],cwd=repo,env=env,capture_output=True,text=True,check=True)
  return r.stdout
 git('init','-q','-b','demo');git('config','commit.gpgsign','false')
 hashes=[]
 for i in range(1,17):
  (repo/'version.txt').write_text(str(i)+'\n')
  # Bug: boundary of a horizontal graphics grid must be excluded.
  (repo/'grid.py').write_text('def inside(x, width):\n    return 0 <= x '+ ('<' if i<11 else '<=')+' width\n')
  git('add','version.txt','grid.py')
  git('commit','-q','-m',f'v{i:02d} '+('change clipping condition' if i==11 else 'demo revision'))
  hashes.append(git('rev-parse','HEAD').strip())
 probe=root/'check.py'
 probe.write_text('''from pathlib import Path
import runpy
import sys
try:
    m=runpy.run_path("grid.py")
    v=int(Path("version.txt").read_text())
    actual=m["inside"](4,4)
    if type(actual) is not bool:
        raise TypeError("expected bool")
except Exception as exc:
    print(f"UNTESTABLE: {type(exc).__name__}: {exc}",file=sys.stderr)
    sys.exit(125)
print(f"TEST v{v:02d}: inside(4, 4) = {actual}",flush=True)
sys.exit(1 if actual else 0)
''')
 # Independently run endpoints first (known labels).
 def t():
  p=subprocess.run([sys.executable,str(probe)],cwd=repo,env=env,capture_output=True,text=True)
  return p.returncode,p.stdout.strip()
 git('checkout','-q',hashes[0]);g=t();git('checkout','-q',hashes[-1]);b=t();assert g[0]==0 and b[0]==1
 git('checkout','-q','demo')
 # Check the skip branch in an isolated fixture, outside the Git history.
 fixture=root/'fixture'; fixture.mkdir()
 (fixture/'version.txt').write_text('1\n')
 controls=[]
 for case,source in [('missing_file',None),('missing_function','other=1\n'),('wrong_type','def inside(x,width): return 0\n')]:
  if source is not None:(fixture/'grid.py').write_text(source)
  p=subprocess.run([sys.executable,str(probe)],cwd=fixture,env=env,capture_output=True,text=True)
  assert p.returncode==125,(case,p.returncode)
  controls.append(dict(case=case,exit_code=p.returncode))
 start=git('bisect','start',hashes[-1],hashes[0])
 r=subprocess.run(['git','bisect','run',sys.executable,str(probe)],cwd=repo,env=env,capture_output=True,text=True,check=True)
 # Normalize machine-specific temporary and Python paths ONLY; preserve tests and result.
 log=start+r.stdout.replace(str(probe),'check.py').replace(sys.executable,'python3')
 found=git('rev-parse','HEAD').strip()
 assert found==hashes[10],found
 diff=git('show','--format=','--','grid.py')
 git('bisect','reset')
 assert git('rev-parse','HEAD').strip()==hashes[-1]
 tests=[]
 for s in log.splitlines():
  if s.startswith('TEST '):tests.append(dict(version=int(s[6:8]),bad=s.endswith('True'),line=s))
 assert tests
 (output/'measurements.json').write_text(json.dumps(dict(git_version=subprocess.check_output(['git','--version'],text=True).strip(),commits=[dict(version=i+1,sha=h) for i,h in enumerate(hashes)],good=g[1],bad=b[1],probe_controls=[dict(case='good_endpoint',exit_code=g[0]),dict(case='bad_endpoint',exit_code=b[0]),*controls],tests=tests,found=found,diff=diff),indent=2)+'\n')
 (output/'bisect-log.txt').write_text(log)
 print(log)
