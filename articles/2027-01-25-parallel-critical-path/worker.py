"""Simulated make recipes: sleep, record timing, then emit a stamp; not compilation."""
import json,os,sys,time
from pathlib import Path
name=sys.argv[1];duration=int(sys.argv[2])
def log(kind):
 fd=os.open('events.jsonl',os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o644)
 os.write(fd,(json.dumps({'id':name,'event':kind,'time_ns':time.monotonic_ns()})+'\n').encode())
 os.close(fd)
log('start')
time.sleep(duration*.15)
Path(name+'.done').write_text('done\n')
log('end')
