import json, urllib.request, urllib.parse, datetime, pathlib, concurrent.futures
from xml.etree import ElementTree as ET
P=pathlib.Path('data'); P.mkdir(exist_ok=True)
TOPICS={'POTS':'"postural orthostatic tachycardia"','Dysautonomia':'dysautonomia OR "autonomic dysfunction"','ME/CFS':'"myalgic encephalomyelitis" OR "chronic fatigue syndrome"','Long COVID':'"long COVID" OR "post-acute sequelae of SARS-CoV-2"','EDS':'"Ehlers-Danlos"','MCAS':'"mast cell activation syndrome"','PANS/PANDAS':'"pediatric acute-onset neuropsychiatric syndrome" OR "pediatric autoimmune neuropsychiatric disorders"','Autoimmunity':'autoimmunity AND (neurological OR postinfectious)','Neuroinflammation':'neuroinflammation AND (infection OR autoimmune)','IACI':'"infection-associated chronic illness" OR "post-infectious syndrome" OR "postviral syndrome"'}
def get(url,params=None):
 if params: url+='?'+urllib.parse.urlencode(params)
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ResearchHub/1.0'}),timeout=40) as r:return r.read()
def js(url,params):return json.loads(get(url,params))
def collect(topic,q,start):
 out=[]; errors=[]
 try:
  cursor='*'
  for _ in range(10):
   d=js('https://www.ebi.ac.uk/europepmc/webservices/rest/search',{'query':f'({q}) AND FIRST_PDATE:[{start} TO {today}]','format':'json','resultType':'core','pageSize':100,'cursorMark':cursor})
   for x in d.get('resultList',{}).get('result',[]):
    key=x.get('doi') or x.get('pmid') or x.get('id'); src=x.get('source','MED'); ident=x.get('id','')
    if not key:continue
    out.append(dict(id='paper:'+str(key).lower(),title=x.get('title',''),date=x.get('firstPublicationDate',''),source=x.get('journalTitle') or src,kind='Preprint' if src=='PPR' else 'Research publication',summary=x.get('abstractText',''),url='https://europepmc.org/article/'+src+'/'+ident,topics=[topic]))
   nxt=d.get('nextCursorMark');
   if not nxt or nxt==cursor or not d.get('resultList',{}).get('result'):break
   cursor=nxt
  else:errors.append(topic+': literature pagination cap reached')
 except Exception as e:errors.append(topic+' literature: '+str(e))
 try:
  root=ET.fromstring(get('https://news.google.com/rss/search',{'q':q+' when:30d','hl':'en-US','gl':'US','ceid':'US:en'}))
  import email.utils
  for x in root.findall('./channel/item'):
   url=x.findtext('link',''); date=email.utils.parsedate_to_datetime(x.findtext('pubDate')).date().isoformat(); out.append(dict(id='news:'+url,title=x.findtext('title',''),date=date,source=x.findtext('source','News'),kind='News',summary='',url=url,topics=[topic]))
 except Exception as e:errors.append(topic+' news: '+str(e))
 try:
  d=js('https://clinicaltrials.gov/api/v2/studies',{'query.term':q,'pageSize':50,'sort':'LastUpdatePostDate:desc'})
  for x in d.get('studies',[]):
   p=x['protocolSection']; i=p['identificationModule']; s=p.get('statusModule',{}); ident=i['nctId']; out.append(dict(id='trial:'+ident,title=i.get('briefTitle',''),date=s.get('lastUpdatePostDateStruct',{}).get('date',''),source='ClinicalTrials.gov',kind='Clinical trial',summary=s.get('overallStatus','')+' — '+p.get('descriptionModule',{}).get('briefSummary',''),url='https://clinicaltrials.gov/study/'+ident,topics=[topic]))
 except Exception as e:errors.append(topic+' trials: '+str(e))
 return out,errors
now=datetime.date.today(); today=now.isoformat(); path=P/'archive.json'; old=json.loads(path.read_text()) if path.exists() else {'items':[]}; start=(now-datetime.timedelta(days=30 if old['items'] else 365)).isoformat(); items={x['id']:x for x in old['items']}; errors=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for batch,err in pool.map(lambda t:collect(*t,start),TOPICS.items()):
  errors+=err
  for x in batch:
   if x['id'] in items:x['topics']=sorted(set(x['topics']+items[x['id']]['topics']))
   items[x['id']]=x
result=sorted(items.values(),key=lambda x:x['date'],reverse=True)
(P/'archive.json').write_text(json.dumps({'updated':today,'errors':errors,'items':result},ensure_ascii=False))
print(len(result),'records;',len(errors),'warnings'); print('\n'.join(errors))
