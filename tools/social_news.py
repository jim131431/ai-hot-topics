"""Archive publisher-provided headline metadata. Never fetch article bodies."""
import concurrent.futures as cf, datetime as dt, email.utils, html, json, re, sys, time
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
feeds=[
('IT之家','www.ithome.com/rss/','f0'),('极客公园','www.geekpark.net/rss','f10'),
('爱范儿','www.ifanr.com/feed','f6'),('少数派','sspai.com/feed','f7'),
('小众软件','www.appinn.com/feed/','g4'),('虎嗅','www.huxiu.com/rss/0.xml','g7'),
('钛媒体','www.tmtpost.com/rss.xml','g8'),('36氪','www.36kr.com/feed','l3')]
feeds.extend([('中国新闻网','www.chinanews.com.cn/rss/'+section+'.xml','cn'+str(i)) for i,section in [(0,'finance'),(1,'world'),(5,'sports'),(6,'culture')]])
seed='--seed' in sys.argv
def collect(feed):
    name,host,file=feed
    if seed:raw=Path('work/'+file).read_bytes()
    else:
        request=urllib.request.Request('https://'+host,headers={'User-Agent':'HotTrends/1.0 (RSS reader; https://jim131431.github.io/ai-hot-topics/social/)'})
        with urllib.request.urlopen(request,timeout=15) as res:raw=res.read(8000000)
    if b'<!ENTITY' in raw:raise ValueError('Unexpected XML')
    rows=[]
    for item in ET.fromstring(raw).findall('.//item')[:300]:
        try:
            title=' '.join(html.unescape(item.findtext('title')).split())
            url=urllib.parse.urlsplit(item.findtext('link').strip())
            if not title or len(title)>240 or url.scheme not in ('https','http') or url.hostname.removeprefix('www.')!=host.split('/')[0].removeprefix('www.'):continue
            if re.search('优惠券|京东红包|领券|天猫超市|补贴价|凑单|淘口令|返现|抢购入口',title):continue
            when=item.findtext('pubDate').strip()
            try: t=email.utils.parsedate_to_datetime(when)
            except ValueError:t=dt.datetime.strptime(when,'%Y-%m-%d %H:%M:%S %z')
            ts=int(t.timestamp())
            if ts>time.time()+300 or ts<time.time()-86400*35:continue
            rows.append([ts,name,title,'https://'+url.hostname+url.path])
        except (TypeError,ValueError,AttributeError):continue
    return rows
def key(row):return re.sub(r'[\W_]','',row[2]).casefold()
if __name__=='__main__':
    out=Path('outputs/social/news.json' if seed else 'social/news.json')
    old=json.loads(out.read_text(encoding='utf8')) if out.exists() else []
    fresh=[]
    with cf.ThreadPoolExecutor(6) as pool:
        for f,task in [(i,pool.submit(collect,i)) for i in feeds]:
            try:
                result=task.result()
                print(f[0],len(result))
                fresh.extend(result)
            except Exception as e: print(f[0],type(e).__name__)
    if not fresh:raise RuntimeError('No valid feed available, preserving archive')
    seen=set()
    merged=[]
    for row in sorted(old+fresh,key=lambda r:-r[0]):
        if key(row) in seen or row[3] in seen:continue
        seen.update([key(row),row[3]])
        merged.append(row)
    print('total',len(merged[:2500]))
    out.write_text('[\n'+',\n'.join(json.dumps(i,ensure_ascii=False) for i in merged[:2500])+'\n]\n',encoding='utf8')
