from pathlib import Path
import tempfile,sqlite3,struct,json,sys,hashlib
P=Path(__file__).parent
def run(pin_after=None,auto=False):
 with tempfile.TemporaryDirectory(prefix='sqlite-wal-reader-demo-') as tmp:
  path=Path(tmp)/'demo.db';wp=Path(str(path)+'-wal');shp=Path(str(path)+'-shm')
  w=sqlite3.connect(path,isolation_level=None,timeout=.1)
  w.execute('PRAGMA page_size=4096');assert w.execute('PRAGMA journal_mode=WAL').fetchone()[0]=='wal'
  w.execute('PRAGMA wal_autocheckpoint='+('1' if auto else '0'));w.execute('CREATE TABLE item(id INTEGER PRIMARY KEY, value INTEGER)');w.execute('INSERT INTO item VALUES(1,0)')
  assert w.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()==(0,0,0)
  def size(p):return p.stat().st_size if p.exists() else None
  def value(c):return c.execute('SELECT value FROM item WHERE id=1').fetchone()[0]
  def sizes():return {'db':size(path),'wal':size(wp),'shm':size(shp)}
  initial=sizes();reader=None;trace=[];db_init=path.read_bytes()
  def pin():
   r=sqlite3.connect(path,isolation_level=None,timeout=.1);r.execute('BEGIN');cur=r.execute('SELECT value FROM item WHERE id=1');v=cur.fetchall()[0][0];cur.close();assert r.in_transaction;return r,v
  if pin_after==0:reader,initial_read=pin()
  for n in range(1,7):
   w.execute('UPDATE item SET value=? WHERE id=1',(n,))
   if pin_after==n:reader,initial_read=pin()
   trace.append(dict(commit=n,sizes=sizes(),writer=value(w),reader=value(reader) if reader else None))
  d=wp.read_bytes();db_after_writes=path.read_bytes();page_size=struct.unpack_from('>I',d,8)[0];frame_size=24+page_size
  hdr=dict(magic=d[:4].hex(),format=struct.unpack_from('>I',d,4)[0],page_size=page_size,header_bytes=32)
  frames=[]
  for start in range(32,len(d),frame_size):
   pg,commit_size=struct.unpack_from('>II',d,start)
   frames.append(dict(index=len(frames)+1,offset=start,page=pg,commit_db_pages=commit_size))
  fresh=sqlite3.connect(path,isolation_level=None,timeout=.1);fresh_value=value(fresh);fresh.close()
  passive=w.execute('PRAGMA wal_checkpoint(PASSIVE)').fetchone();after_passive=sizes()
  db_after_passive=path.read_bytes();old_again=value(reader) if reader else None
  reader_before_commit=reader.in_transaction if reader else None
  if reader:reader.execute('COMMIT');reader_after_commit=reader.in_transaction;reader.close()
  else:reader_after_commit=None
  after_release=w.execute('PRAGMA wal_checkpoint(PASSIVE)').fetchone();after_release_size=sizes()
  db_after_release=path.read_bytes();updated=value(w)
  if pin_after==0 and not auto:
   (P/'observed-wal.bin').write_bytes(d)
   assert db_init==db_after_writes==db_after_passive and db_init!=db_after_release
  truncated=w.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone();after_truncate=sizes()
  w.close()
 return dict(pin_after=pin_after,auto=auto,initial=initial,db_sha=[hashlib.sha256(v).hexdigest() for v in [db_init,db_after_writes,db_after_passive,db_after_release]],trace=trace,header=hdr,frames=frames,fresh_value=fresh_value,passive=passive,after_passive=after_passive,old_again=old_again,reader_cursor_closed_then_in_transaction=reader_before_commit,reader_after_commit=reader_after_commit,after_release=after_release,after_release_size=after_release_size,updated=updated,truncated=truncated,after_truncate=after_truncate)
a=run(0);b=run(2);c=run(None,True);d=run(0,True)
assert a['passive']==(0,6,0) and a['after_release']==(0,6,6) and a['old_again']==0 and a['fresh_value']==6
assert b['passive']==(0,6,2) and b['after_release']==(0,6,6) and b['old_again']==2
assert [x['sizes']['wal'] for x in a['trace']]==[32+4120*n for n in range(1,7)]
assert all(x['sizes']['wal']==4152 for x in c['trace'])
assert [x['sizes']['wal'] for x in d['trace']]==[32+4120*n for n in range(1,7)]
assert a['after_truncate']['wal']==0
(P/'experiment.json').write_text(json.dumps(dict(sqlite=sqlite3.sqlite_version,python=sys.version.split()[0],pinned_from_zero=a,pinned_from_two=b,auto_no_reader=c,auto_pinned=d),indent=2)+'\n')
print(sqlite3.sqlite_version, a['passive'],b['passive'],a['after_release'],a['after_release_size'],c['trace'],d['trace'])
