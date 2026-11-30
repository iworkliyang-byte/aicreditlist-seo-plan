"""Approved KD for exactly 48 priority-1 words (us/en). Cache first; append-only; stop on any ambiguity."""
import datetime, json, re, sqlite3, sys, time, math, hashlib
from pathlib import Path
BASE=Path(__file__).resolve().parent
ROOT=BASE.parents[3]
sys.path.insert(0,str(ROOT/'.codex-work/materials/gefei-kd-bulk'))
from run_gefei_queue_0800 import GeFei
from reconcile_kd import parse_report, save_reports
BUDGET=96
QUOTA=re.compile(r'积分不足|余额不足|余额不够|今天.{0,24}(?:上限|用完)|今日.{0,24}(?:上限|用完)|每日.{0,24}(?:上限|用完)|日限额|world_cap')
def now(): return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).isoformat(timespec='seconds')
def raw_text(r): return '\n'.join(c.get('text','') for c in r.get('content',[]) if c.get('type')=='text')
def cached(word):
    with sqlite3.connect((ROOT/'.codex-work/materials/gefei-kd.sqlite3').as_uri()+'?mode=ro',uri=True) as c:
        for (t,) in c.execute("SELECT report_json FROM kd_reports WHERE keyword=? AND country='us' AND language='en' ORDER BY complete DESC, id DESC",(' '.join(word.casefold().split()),)):
            r=json.loads(t)
            if isinstance(r.get('kd'),(int,float)) and r.get('reasons'): return r
def row(word,rep,src,billed):
    f=(rep or {}).get('report_fields',{}) if rep else {}
    return dict(keyword=word,kd=(rep or {}).get('kd'),level=(rep or {}).get('level'),source=src,billed=billed,search_time=(rep or {}).get('search_time'),
                weakest=(rep or {}).get('weakest_result'),weakDR=f.get('weakDR'),dedicated=f.get('dedicated'),volume=f.get('volume'),
                top3=[r[:3] for r in (rep or {}).get('positions',[])[:3]])
def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap=json.loads((BASE/'approval.json').read_text('utf-8')); assert ap['maxCredits']==BUDGET
    words=json.loads((BASE/'words48.json').read_text('utf-8'))['words']; assert len(words)==48==len(set(words))
    stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); log=(BASE/f'events-{stamp}.jsonl').open('x',encoding='utf-8',buffering=1)
    def L(ev,**k): d=dict(time=now(),event=ev,**k); log.write(json.dumps(d,ensure_ascii=False)+'\n'); print(json.dumps(d,ensure_ascii=False),flush=True)
    spent=0.0; receipts=set(); out=[]; session=None; last=0.; status='执行中'; balance=None
    # credit already spent by an earlier run of this folder (never re-pay)
    done={}
    for f in sorted(BASE.glob('response-*.json')):
        st=json.loads(f.read_text('utf-8')); raw=raw_text(st['result'])
        for v,rc in re.findall(r'本次扣\s*([\d.]+)\s*积分[^\n]*?(req_\w+)',raw):
            if rc not in receipts: spent+=float(v); receipts.add(rc)
        done[st['keyword']]=raw
    try:
        for w in words:
            rep=cached(w)
            if rep: out.append(row(w,rep,'本地缓存（不扣费）',0)); L('cache',keyword=w,kd=rep['kd']); continue
            if w in done:
                rep=parse_report({'keyword':w,'gl':'us','hl':'en'},done[w]); out.append(row(w,rep,'本目录已付费原文',0)); continue
            if spent+2>BUDGET: status='达到批准上限，停止'; L('budget_stop',spent=spent); break
            time.sleep(max(0,last+6.8-time.monotonic())); last=time.monotonic()
            try:
                if session is None: session=GeFei()
                res=session.send('tools/call',{'name':'keyword_difficulty','arguments':{'keyword':w,'gl':'us','hl':'en'}})
            except Exception as e:
                status='传输异常，扣费待核，停止不重试'; L('transport_unknown',keyword=w,errorType=type(e).__name__); break
            f=BASE/f'response-{hashlib.sha1(w.encode()).hexdigest()[:10]}-{time.time_ns()}.json'
            with f.open('x',encoding='utf-8') as h: json.dump(dict(keyword=w,result=res,receivedAt=now()),h,ensure_ascii=False)
            raw=raw_text(res); billed=0.0
            for v,rc in re.findall(r'本次扣\s*([\d.]+)\s*积分[^\n]*?(req_\w+)',raw):
                if rc not in receipts: billed+=float(v); receipts.add(rc)
            spent+=billed
            if m:=re.search(r'剩余\s*([\d,]+)\s*积分',raw): balance=int(m[1].replace(',',''))
            rep=parse_report({'keyword':w,'gl':'us','hl':'en'},raw)
            if rep:
                save_reports([rep]); out.append(row(w,rep,'本次付费查询',billed)); L('kd',keyword=w,kd=rep['kd'],billed=billed,spent=spent)
                if not re.search(r'本次扣\s*[\d.]+\s*积分|本次未扣费|不收费|未收费',raw): status='计费回执不明，停止待核'; L('billing_unknown',keyword=w); break
            else:
                out.append(row(w,None,'未返回KD',billed)); L('unparsed',keyword=w,billed=billed,head=raw[:300])
                if QUOTA.search(raw): status='额度限制，停止'; break
                if billed>0: status='已扣费但格式未解析，停止待核'; break
        else: status='48 词全部处理完'
    finally:
        rec=dict(time=now(),status=status,spent=spent,budget=BUDGET,balance=balance,results=out)
        (BASE/f'result-{stamp}.json').open('x',encoding='utf-8').write(json.dumps(rec,ensure_ascii=False,indent=1))
        L('finished',status=status,spent=spent,n=len(out),balance=balance); log.close()
if __name__=='__main__':
    import msvcrt
    lockfile=ROOT/'.codex-work/materials/gefei-kd-bulk/queue-run.lock'
    with lockfile.open('a+b') as lock:
        lock.seek(0); msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try: main()
        finally: lock.seek(0); msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1)
