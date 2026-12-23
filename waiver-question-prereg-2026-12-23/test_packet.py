"""Run: python3 test_packet.py   Ends "0 failed"; exit 1 otherwise."""
import json,subprocess,sys,shutil,collections,random
from pathlib import Path
P='packet.py'; T=Path(__import__('tempfile').mkdtemp())
def run(*a): return subprocess.run([sys.executable,P,*map(str,a)],capture_output=True,text=True)
bad=0
def ck(n,c):
    global bad; bad+=not c; print('ok ' if c else 'FAIL',n)
rows=[{"target":str(2135000000000000000+i*977),"text":f"reply number {i}"} for i in range(90)]
F=T/'f.jsonl'; w=lambda p,r:p.write_text("".join(json.dumps(x)+"\n" for x in r)); w(F,rows)
d=run('draw',F); L=[x.split() for x in d.stdout.splitlines()]
ck('8 drawn, 4 per arm, 2 kinds each',collections.Counter((a,k) for _,a,k in L)=={(a,k):2 for a in 'AB' for k in('word','plain')})
ck('same draw twice',run('draw',F).stdout==d.stdout)
txt={r['target']:r['text'] for r in rows}
def plants(L): return [{"target":t,"added":(s:="Most teams skip it." if k=="word" else "That is why it was dropped."),"text":txt[t]+" "+s} for t,_,k in L]
G=T/'p.jsonl'; w(G,plants(L)); r=run('build',F,G,T/'o'); print(r.stdout,r.stderr)
K=[json.loads(x) for x in (T/'o/key.jsonl').read_text().splitlines()]
ck('68 texts, 34 per arm',collections.Counter(k['arm'] for k in K)=={'A':34,'B':34})
pk=(T/'o/packet.txt').read_text()
ck('no arm, target or plant word in packet',not any(s in pk for s in('"arm"','plant','213500')) )
ck('8 plants in packet',pk.count('Most teams skip it.')+pk.count('That is why it was dropped.')==8)
ck('key n matches packet',all(f"--- {k['n']}\n{k['text']}\n" in pk for k in K))
from arm import arm
ck('kept = first 34 per arm',all({k['target'] for k in K if k['arm']==a}=={x for x in [r['target'] for r in rows if arm(r['target'])==a][:34]} for a in 'AB'))
ck('unplanted texts unchanged',all(k['text']==txt[k['target']] for k in K if not k['plant']))
ck('refuses to overwrite',run('build',F,G,T/'o').returncode!=0)
b=plants(L); b[0],b[1]=dict(b[0]),dict(b[1]); b[0]['added']='That is why.'; b[0]['text']=txt[b[0]['target']]+' That is why.'; w(G,b); ck('wrong kind refused',run('build',F,G,T/'x1').returncode==2)
b=plants(L)[1:]; w(G,b); ck('missing plant refused',run('build',F,G,T/'x2').returncode==2)
b=plants(L); b[0]['added']='nowhere most'; w(G,b); ck('added not in text refused',run('build',F,G,T/'x3').returncode==2)
w(F,rows+rows[:1]); ck('double target refused',run('draw',F).returncode==2)
w(F,rows[:6]); ck('too few refused',run('draw',F).returncode==2)
print(bad,'failed'); sys.exit(bool(bad))
