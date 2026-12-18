"""Posts JP's app pictures and videos through Buffer, on its own, once a day (GitHub Actions).
Needs one secret: BUFFER_API_KEY. Without it the robot only prints its plan and posts nothing.
Stop it: put {"paused": true} in robot/settings.json. What it may post: robot/posts.json."""
import os, sys, json, time, datetime as dt, urllib.request, urllib.error
from zoneinfo import ZoneInfo
HERE=os.path.dirname(os.path.abspath(__file__)); KEY=os.environ.get('BUFFER_API_KEY','').strip()
load=lambda n,d: json.load(open(os.path.join(HERE,n),encoding='utf-8')) if os.path.exists(os.path.join(HERE,n)) else d
S=load('settings.json',{}); POSTS=load('posts.json',[]); STATE=load('state.json',{'used':{},'log':[]})
ORG=S['organization']; TZ=ZoneInfo('Europe/Dublin'); DAYS=7; MAXQ=9
# weekday numbers: Monday = 0
PLAN={'youtube':dict(days=[1,3,5],at='14:30',kinds=['video'],gap=28),
      'instagram':dict(days=range(7),at='14:30',kinds=['video','image'],gap=14),
      'facebook':dict(days=range(7),at='14:30',kinds=['video','image'],gap=14),
      'linkedin':dict(days=[0,3],at='12:15',kinds=['image'],gap=28,field='linkedin',langs=['en']),
      'bluesky':dict(days=range(7),at='14:30',kinds=['video','image'],gap=14,field='short'),
      'threads':dict(days=range(7),at='14:30',kinds=['video','image'],gap=14,field='short'),
      'twitter':dict(days=range(7),at='14:30',kinds=['video','image'],gap=14,field='short')}
def http(url,body,headers={}):
    r=urllib.request.Request(url,json.dumps(body).encode(),{'Authorization':'Bearer '+KEY,'Content-Type':'application/json','User-Agent':'jp-social-robot',**headers})
    try:
        with urllib.request.urlopen(r,timeout=90) as f: return json.load(f)
    except urllib.error.HTTPError as e: raise RuntimeError(f'{url} answered {e.code}: {e.read()[:300]!r}')
def gql(q):
    r=http('https://api.buffer.com',{'query':q})
    if r.get('errors'): raise RuntimeError(json.dumps(r['errors'])[:400])
    return r['data']
q=lambda s: json.dumps(s,ensure_ascii=False)
def channels(): return gql('query{channels(input:{organizationId:%s}){id name service isQueuePaused}}'%q(ORG))['channels']
def queued(cid):
    d=gql('query{posts(input:{organizationId:%s,sort:[{field:dueAt,direction:asc}],filter:{status:[scheduled],channelIds:[%s]}}){edges{node{id dueAt}}}}'%(q(ORG),q(cid)))
    return [e['node']['dueAt'] for e in d['posts']['edges'] if e['node'].get('dueAt')]
def upload(url):
    a=http('https://uploads.buffer.com/uploads/url',{'url':url,'metadata':{'name':url.split('/')[-1],'organizationId':ORG}},{'Prefer':'wait=30'})
    if a.get('status')=='processing': time.sleep(45)
    return a['id']
def pick(service,cid,plan,day):
    used=STATE['used'].setdefault(cid,{}); field=plan.get('field','captions'); best=None
    last=max(used.values(),key=lambda u:u['date'],default={})
    for i,p in enumerate(POSTS):
        if p['kind'] not in plan['kinds'] or not p.get(field) or p['lang'] not in plan.get('langs',[p['lang']]): continue
        u=used.get(p['id'])
        if u and (day-dt.date.fromisoformat(u['date'])).days<plan['gap']: continue
        # longest unused first; change of app and of picture/video comes before list order
        score=(u['date'] if u else '0', p['app']==last.get('app'), p['kind']==last.get('kind'), i)
        if best is None or score<best[0]: best=(score,p)
    return best and best[1]
def make(service,cid,plan,p,when):
    n=STATE['used'][cid].get(p['id'],{}).get('n',0); texts=p[plan.get('field','captions')]; text=texts[n%len(texts)]; title=None; meta=''
    if service=='youtube':
        title=p['titles'][n%len(p['titles'])]
        meta='metadata:{youtube:{type:short,title:%s,categoryId:"28",madeForKids:false,privacy:public,isAiGenerated:%s}}'%(q(title),str(bool(p.get('ai'))).lower())
    elif service=='instagram': meta='metadata:{instagram:{type:%s,shouldShareToFeed:true,isAiGenerated:%s}}'%('reel' if p['kind']=='video' else 'post',str(bool(p.get('ai'))).lower())
    elif service=='facebook': meta='metadata:{facebook:{type:%s}}'%('reel' if p['kind']=='video' else 'post')
    print(f"  {when:%a %d %b %H:%M}  {p['app']} · {p['kind']} · {title or text.splitlines()[0][:70]}")
    if KEY:
        aid=upload(p['url']); asset='{video:{id:%s}}'%q(aid) if p['kind']=='video' else '{image:{id:%s,metadata:{altText:%s}}}'%(q(aid),q(p['alt']))
        r=gql('mutation{createPost(input:{channelId:%s,text:%s,schedulingType:automatic,mode:customScheduled,dueAt:%s,assets:[%s] %s}){... on PostActionSuccess{post{id}} ... on MutationError{message}}}'%(q(cid),q(text),q(when.astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')),asset,meta))['createPost']
        if r.get('message') or not r.get('post'): raise RuntimeError(r.get('message') or 'no answer from Buffer')
        STATE['log'].append(dict(when=when.isoformat(),service=service,app=p['app'],id=p['id'],buffer=r['post']['id']))
    STATE['used'][cid][p['id']]=dict(date=when.date().isoformat(),n=n+1,app=p['app'],kind=p['kind'])
def main():
    if S.get('paused'): print('Paused in settings.json. Nothing posted.'); return 0
    if not KEY: print('TEST RUN: no BUFFER_API_KEY yet, so nothing is posted. This is what the robot would do:')
    chans=channels() if KEY else S['test_channels']; now=dt.datetime.now(TZ); bad=0
    for c in chans:
        plan=PLAN.get(c['service'])
        if not plan or c.get('isQueuePaused'): print(f"{c['service']} {c['name']}: left out"); continue
        print(f"{c['service']} · {c['name']}")
        try:
            due=queued(c['id']) if KEY else []
            taken={dt.datetime.fromisoformat(d.replace('Z','+00:00')).astimezone(TZ).date() for d in due}; room=MAXQ-len(due)
            for k in range(DAYS):
                day=now.date()+dt.timedelta(k); h,m=map(int,plan['at'].split(':')); when=dt.datetime(day.year,day.month,day.day,h,m,tzinfo=TZ)
                if day.weekday() not in plan['days'] or day in taken or when<now+dt.timedelta(minutes=20): continue
                if room<=0: print('  queue is full'); break
                p=pick(c['service'],c['id'],plan,day)
                if not p: print(f'  {day:%a %d %b}: everything was used recently, day left free'); continue
                make(c['service'],c['id'],plan,p,when); room-=1
        except Exception as e: bad=1; print('  PROBLEM:',e)
    if KEY:
        if not bad: STATE['last_ok']=now.isoformat()
        STATE['log']=STATE['log'][-400:]; json.dump(STATE,open(os.path.join(HERE,'state.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    return bad
sys.exit(main())
