"""Haalt foto's en tekeningen van de Gevangenpoort (Bergen op Zoom) van Wikimedia Commons naar referentie/."""
import json,re,time,os,urllib.request,urllib.parse
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/referentie')
UA={'User-Agent':'building-model-script/1.0'}
def api(**k): return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(k,action='query',format='json')),headers=UA),timeout=60))
F={}
for c in('Gevangenpoort (Bergen op Zoom)','Gevangenpoort, Bergen op Zoom','Gevangenpoort Bergen op Zoom','Lievevrouwepoort (Bergen op Zoom)'):
    for p in api(generator='categorymembers',gcmtitle='Category:'+c,gcmlimit=200,gcmtype='file',prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=1280).get('query',{}).get('pages',{}).values(): F[p['title']]=p
    print(c,len(F))
json.dump(list(F.values()),open('commons.json','w')); print(len(F))
for k,p in sorted(F.items()):
    n=re.sub(r'[^\w.\-]+','_',k[5:]); m=re.search(r'(20\d{6}) - RCE',k); n=m.group(1)+'.jpg' if m else n
    if os.path.exists(n): continue
    for t in range(4):
        try: open(n,'wb').write(urllib.request.urlopen(urllib.request.Request(p['imageinfo'][0].get('thumburl') or p['imageinfo'][0]['url'],headers=UA),timeout=60).read()); break
        except Exception as e: print(n,e); time.sleep(6)
    time.sleep(.5)
