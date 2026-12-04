"""Super SAM Publisher Resolution Factory - local, stdlib-only prototype."""
import csv, io, json, os, sqlite3, datetime, re, threading, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from pathlib import Path
ROOT=Path(__file__).parent
DB=ROOT/'super_sam.db'
SETTINGS_FILE=ROOT/'settings.json'
def settings():
 defaults={'program_name':'Super SAM Publisher Resolution Factory','target_publishers':1000,'deadline':'2027-12-31','story_system':'Agile backlog'}
 if SETTINGS_FILE.exists():
  try: defaults.update(json.loads(SETTINGS_FILE.read_text(encoding='utf-8')))
  except (ValueError,OSError): pass
 return defaults

COLUMNS=['publisher_id','publisher','product','version','source','issue_type','lane','status','priority','owner','evidence','notes','decision','reviewer','updated_at']
ISSUES={'normalization':'Inspect cmdb_sam_sw_install source attributes, normalization results, publisher/product/version mapping, software model and content coverage. Confirm content applicability before customizing.','discovery':'Review Discovery status, credentials, MID Server, classifier, pattern execution logs, and source attributes. Confirm whether a pattern change is necessary.','duplicate_ci':'Review CMDB CI identifiers, IRE identification/reconciliation rules, source precedence, and ingestion history before any merge.','asset_ci':'Inspect alm_hardware, linked CI, serial/model identifiers, lifecycle synchronization and source authority.','entitlement':'Validate entitlement records, software model relationships, license metrics and reconciliation scope.','unknown':'Collect representative source records and clarify observed versus expected behavior; classify before recommending remediation.'}
def conn():
 c=sqlite3.connect(DB);c.row_factory=sqlite3.Row;return c
def init():
 with conn() as c:
  c.execute('CREATE TABLE IF NOT EXISTS publishers (publisher_id TEXT PRIMARY KEY,publisher TEXT NOT NULL,product TEXT,version TEXT,source TEXT,issue_type TEXT,lane TEXT,status TEXT,priority TEXT,owner TEXT,evidence TEXT,notes TEXT,decision TEXT,reviewer TEXT,updated_at TEXT)')
  c.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT,publisher_id TEXT,when_at TEXT,action TEXT,details TEXT)')
def classify(row):
 text=' '.join(str(row.get(k,'') or '') for k in ['issue_type','notes','product','source']).lower()
 issue=str(row.get('issue_type','') or '').strip().lower()
 if issue not in ISSUES:
  if re.search(r'ire|duplicate|identification|reconciliation rule',text):issue='duplicate_ci'
  elif re.search(r'asset.ci|hardware|lifecycle|stockroom',text):issue='asset_ci'
  elif re.search(r'entitlement|license metric|license position',text):issue='entitlement'
  elif re.search(r'pattern|mid server|credential|discovery|classifier|sensor',text):issue='discovery'
  elif re.search(r'normaliz|publisher|mapping|software model|content',text):issue='normalization'
  else:issue='unknown'
 state=str(row.get('status','') or '').lower()
 if state in ('validated complete','accepted','resolved','already correct'): lane='Fast'
 elif issue in ('duplicate_ci','entitlement','asset_ci'):lane='Expert'
 elif issue in ('normalization','discovery'):lane='Pattern'
 else:lane='Unclassified'
 if str(row.get('lane','')) in ('Fast','Pattern','Expert','Unclassified'):lane=row['lane']
 return issue,lane

def save(row,action='update'):
 row={k:str(row.get(k,'') or '').strip() for k in COLUMNS}
 if not row['publisher_id']:raise ValueError('publisher_id required')
 if not row['publisher']:raise ValueError('publisher required')
 issue,lane=classify(row);row['issue_type']=issue;row['lane']=lane
 if row['status'] not in ['Untriaged','Ready for analysis','Blocked','Ready for validation','Ready for remediation','Ready for acceptance','Validated complete','Accepted','Exception','Out of scope']:
  row['status']='Untriaged'
 if row['status'] in ('Validated complete','Accepted') and (not row['evidence'] or not row['reviewer']):raise ValueError('Completion requires evidence and reviewer')
 row['updated_at']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
 with conn() as c:
  c.execute('INSERT INTO publishers ('+','.join(COLUMNS)+') VALUES ('+','.join('?'*len(COLUMNS))+') ON CONFLICT(publisher_id) DO UPDATE SET '+','.join(f'{k}=excluded.{k}' for k in COLUMNS if k!='publisher_id'),[row[k] for k in COLUMNS])
  c.execute('INSERT INTO events (publisher_id,when_at,action,details) VALUES (?,?,?,?)',(row['publisher_id'],row['updated_at'],action,json.dumps({'status':row['status'],'lane':row['lane'],'decision':row['decision']})))
 return row

def list_rows():
 with conn() as c:return [dict(r) for r in c.execute('SELECT * FROM publishers ORDER BY publisher COLLATE NOCASE')]
def summary():
 rows=list_rows(); counts={}
 for r in rows:
  for k in ['lane','status','issue_type']:
   counts.setdefault(k,{});counts[k][r[k]]=counts[k].get(r[k],0)+1
 completed=sum(r['status'] in ('Validated complete','Accepted') for r in rows)
 cfg=settings(); deadline=datetime.date.fromisoformat(cfg['deadline']); target=int(cfg['target_publishers'])
 cfg=settings(); deadline=datetime.date.fromisoformat(cfg['deadline']); target=int(cfg['target_publishers'])
 today=datetime.date.today(); remaining=sum((today+datetime.timedelta(days=i)).weekday()<5 for i in range(max(0,(deadline-today).days+1)))
 return {'total':len(rows),'completed':completed,'remaining':len(rows)-completed,'target':target,'deadline':str(deadline),'program_name':cfg['program_name'],'weekdays_remaining':remaining,'required_per_day':round(max(0,target-completed)/remaining,1) if remaining else None,'counts':counts,'note':'Forecast is target-based; no actual historical velocity is inferred.'}
def export_csv(rows):
 out=io.StringIO();w=csv.DictWriter(out,fieldnames=COLUMNS,extrasaction='ignore');w.writeheader();w.writerows(rows);return out.getvalue().encode('utf-8-sig')
def import_csv(data):
 s=data.decode('utf-8-sig');reader=csv.DictReader(io.StringIO(s));head=reader.fieldnames or []
 if not {'publisher_id','publisher'}.issubset(set(head)):raise ValueError('CSV must contain publisher_id and publisher columns')
 ok=0;errors=[]
 for n,row in enumerate(reader,2):
  try:save(row,'import');ok+=1
  except Exception as e:errors.append({'row':n,'error':str(e)})
 return {'imported':ok,'errors':errors[:50]}
HTML=(ROOT/'index.html').read_text(encoding='utf-8') if (ROOT/'index.html').exists() else ''
class Handler(BaseHTTPRequestHandler):
 def send(self,status,data,kind='application/json',headers=None):
  b=data if isinstance(data,bytes) else (json.dumps(data).encode() if kind=='application/json' else data.encode())
  self.send_response(status);self.send_header('Content-Type',kind+'; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control','no-store')
  for k,v in (headers or {}).items():self.send_header(k,v)
  self.end_headers();self.wfile.write(b)
 def do_GET(self):
  p=urlparse(self.path)
  if p.path=='/':self.send(200,(ROOT/'index.html').read_text(),'text/html')
  elif p.path=='/api/rows':self.send(200,list_rows())
  elif p.path=='/api/summary':self.send(200,summary())
  elif p.path=='/api/settings':self.send(200,settings())
  elif p.path=='/api/settings':self.send(200,settings())
  elif p.path=='/api/diagnostic':
   pid=parse_qs(p.query).get('id',[''])[0]
   r=next((x for x in list_rows() if x['publisher_id']==pid),None)
   if not r:self.send(404,{'error':'Not found'});return
   self.send(200,{'publisher_id':pid,'classification':r['issue_type'],'lane':r['lane'],'evidence_status':'Supplied evidence present' if r['evidence'] else 'No evidence supplied','recommendation':ISSUES[r['issue_type']],'next_action':'Architect review required before implementation; verify on the authorized instance.','suggested_story':f"Investigate {r['publisher']} {r['product']} — {r['issue_type']}",'acceptance':'Source evidence attached; root cause verified; remediation reviewed; validation results recorded; customer acceptance captured.'})
  elif p.path=='/api/export':self.send(200,export_csv(list_rows()),'text/csv',{'Content-Disposition':'attachment; filename="super_sam_publishers.csv"'})
  elif p.path=='/api/stories':
   rows=list_rows();o=io.StringIO();w=csv.writer(o);w.writerow(['Number','Short description','Description','Acceptance criteria','Priority','State','Source publisher ID'])
   for r in rows:w.writerow(['',f"{r['publisher']} - {r['issue_type']} validation",f"Publisher ID: {r['publisher_id']}; product: {r['product']}; version: {r['version']}; source: {r['source']}; evidence: {r['evidence']}; investigation: {ISSUES[r['issue_type']]}",'Given authorized environment access, validate source evidence, establish root cause, document approved solution, capture test results and acceptance.',r['priority'] or '2 - High','Draft',r['publisher_id']])
   self.send(200,o.getvalue().encode('utf-8-sig'),'text/csv',{'Content-Disposition':'attachment; filename="super_sam_story_drafts.csv"'})
  elif p.path=='/api/template':self.send(200,export_csv([]),'text/csv',{'Content-Disposition':'attachment; filename="publisher_import_template.csv"'})
  else:self.send(404,{'error':'Not found'})
 def do_POST(self):
  try:
   length=int(self.headers.get('Content-Length',0));data=self.rfile.read(length)
   if length>10_000_000:raise ValueError('File exceeds 10 MB prototype limit')
   if self.path=='/api/import':res=import_csv(data)
   elif self.path=='/api/save':res=save(json.loads(data),'manual update')
   elif self.path=='/api/settings':
    inp=json.loads(data); cfg=settings()
    for k in ('program_name','story_system'): 
     if k in inp: cfg[k]=str(inp[k])[:120]
    if 'target_publishers' in inp: cfg['target_publishers']=max(1,int(inp['target_publishers']))
    if 'deadline' in inp: cfg['deadline']=datetime.date.fromisoformat(inp['deadline']).isoformat()
    SETTINGS_FILE.write_text(json.dumps(cfg,indent=2),encoding='utf-8');res=cfg
   elif self.path=='/api/settings':
    inp=json.loads(data); cfg=settings()
    for k in ('program_name','story_system'): 
     if k in inp: cfg[k]=str(inp[k])[:120]
    if 'target_publishers' in inp: cfg['target_publishers']=max(1,int(inp['target_publishers']))
    if 'deadline' in inp: cfg['deadline']=datetime.date.fromisoformat(inp['deadline']).isoformat()
    SETTINGS_FILE.write_text(json.dumps(cfg,indent=2),encoding='utf-8');res=cfg
   elif self.path=='/api/sample':
    if list_rows():raise ValueError('Sample data only available when inventory is empty')
    for i,(p,issue,note) in enumerate([('Adobe','normalization','publisher mapping needs validation'),('Microsoft','entitlement','license reconciliation question'),('Oracle','discovery','pattern execution issue'),('IBM','duplicate_ci','duplicate CI investigation'),('Dell','asset_ci','hardware lifecycle mismatch'),('Atlassian','normalization','content coverage question')],1):save({'publisher_id':f'DEMO-{i:03}','publisher':p,'issue_type':issue,'notes':note,'status':'Untriaged','source':'SYNTHETIC DEMO'},'sample')
    res={'created':6}
   else:self.send(404,{'error':'Not found'});return
   self.send(200,res)
  except Exception as e:self.send(400,{'error':str(e)})
 def log_message(self,*args):pass
if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);a=parser.parse_args();init()
 print(f'Super SAM running at http://localhost:{a.port}',flush=True)
 ThreadingHTTPServer(('127.0.0.1',a.port),Handler).serve_forever()
