# Local stand-in for the Worker, for tests only.
import json, random, re, string, sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
HTML=open('/home/claude/site/index.html','rb').read()
LAND=open('/home/claude/site/landing.built.html','rb').read()
import hashlib
db=sqlite3.connect(':memory:',check_same_thread=False)
db.executescript("CREATE TABLE copies(id TEXT PRIMARY KEY,parent TEXT,payload TEXT,hands INT);CREATE TABLE signups(email TEXT UNIQUE,source TEXT);CREATE TABLE clubs(id TEXT PRIMARY KEY,name TEXT);CREATE TABLE club_marks(club TEXT,reader TEXT,marks TEXT,PRIMARY KEY(club,reader));")
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,code,body,ct='application/json'):
        self.send_response(code); self.send_header('content-type',ct); self.end_headers(); self.wfile.write(body if isinstance(body,bytes) else body.encode())
    def do_GET(self):
        if self.path=='/' : return self.send(200,LAND,'text/html')
        if self.path.startswith('/woolf/') or self.path.startswith('/?'): return self.send(200,HTML,'text/html')
        m=re.match(r'^/api/clubs/([a-z0-9]{6,12})$',self.path)
        if m:
            c=db.execute('select name from clubs where id=?',(m[1],)).fetchone()
            if not c: return self.send(404,'{}')
            rows=db.execute('select reader,marks from club_marks where club=?',(m[1],)).fetchall()
            return self.send(200,json.dumps({'name':c[0],'readers':[{'reader':r,'marks':json.loads(mk)} for r,mk in rows]}))
        m=re.match(r'^/api/copies/([a-z0-9]{6,12})$',self.path)
        if m:
            r=db.execute('select payload from copies where id=?',(m[1],)).fetchone()
            return self.send(200,r[0]) if r else self.send(404,'{}')
        if self.path=='/api/signups': return self.send(200,json.dumps(db.execute('select * from signups').fetchall()))
        self.send(404,'nf','text/plain')
    def do_PUT(self):
        n=int(self.headers.get('content-length',0)); p=json.loads(self.rfile.read(n) or b'{}')
        m=re.match(r'^/api/clubs/([a-z0-9]{6,12})/marks$',self.path)
        if not m: return self.send(404,'{}')
        r=hashlib.sha256((m[1]+':'+p['secret']).encode()).hexdigest()[:16]
        db.execute('insert or replace into club_marks values(?,?,?)',(m[1],r,json.dumps(p['marks']))); return self.send(200,json.dumps({'reader':r}))
    def do_POST(self):
        n=int(self.headers.get('content-length',0)); p=json.loads(self.rfile.read(n) or b'{}')
        if self.path=='/api/copies':
            i=''.join(random.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(7))
            db.execute('insert into copies values(?,?,?,?)',(i,p.get('parent'),json.dumps({'m':p['m'],'i':p.get('i',''),'h':p.get('h',1)}),p.get('h',1))); return self.send(200,json.dumps({'id':i}))
        if self.path=='/api/clubs':
            i=''.join(random.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(8)); db.execute('insert into clubs values(?,?)',(i,p.get('name',''))); return self.send(200,json.dumps({'id':i}))
        if self.path=='/api/join':
            db.execute('insert or ignore into signups values(?,?)',(p['email'].lower(),p.get('from'))); return self.send(200,'{"ok":true}')
        self.send(404,'{}')
ThreadingHTTPServer(('127.0.0.1',8790),H).serve_forever()
