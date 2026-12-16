from pathlib import Path as P
import requests,time,json,re,bs4,datetime,sys
from urllib.parse import urljoin
def get(u,p):
 if p.exists():return p.read_bytes()
 for i in range(2):
  time.sleep(1+i)
  try:
   r=requests.get(u,timeout=6);r.raise_for_status()
   if len(r.content)<500:raise ValueError('short')
   p.write_bytes(r.content);return r.content
  except Exception as e:
   with open('logs/http.txt','a',encoding='utf8') as f:print(datetime.datetime.now(),u,str(e)[:180],file=f)
 return b''
if 'fx' in sys.argv:
 root='https://www.fengxian.gov.cn/fgw/jbsj/'
 folder=P('data/raw/fengxian')
 urls=set(u for f in folder.glob('*.json') for u,l in json.loads(f.read_text(encoding='utf-8-sig')))
 for i in range(100):
  u=root+('index.html' if not i else f'index_{i}.html')
  s=bs4.BeautifulSoup(get(u,folder/f'list{i}.html'),'html.parser')
  found={urljoin(u,a['href']) for a in s.select('a[href]') if '主副食品价格监测表' in a.text and re.search(r'202[3-6]',a.text) and '2026年12' not in a.text}
  if not found:break
  urls.update(found)
 for u in sorted(urls):
  dest=folder/u.split('/')[-1]
  s=bs4.BeautifulSoup(get(u,dest),'html.parser')
  if not s.title:continue
  rows=[s.title.text]+[' | '.join(c.get_text(strip=True) for c in tr.select('td,th')) for tr in s.select('tr')]
  dest.with_suffix('.json').write_text(json.dumps([[u,rows]],ensure_ascii=False),encoding='utf8')
else:
 for day in sys.argv[1:]:
  for code,suf in [('130010',''),('170020','/2')]:
   get('https://s.askci.com/data/price/'+code+'/'+day+suf,P('data/raw/wholesale')/(code+'_'+day+'.html'))
