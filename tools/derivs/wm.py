import sys,json,urllib.request,urllib.error,urllib.parse,time,os,re
UA={'User-Agent':'StudyNotes/1.0 (personal physics study notes)'}
def get(url):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(8*(k+1))
    raise RuntimeError('429')
def search(q,n=10):
    u='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',generator='search',gsrnamespace=6,gsrsearch=q,gsrlimit=n,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=640,format='json'))
    d=json.loads(get(u))
    out=[]
    for p in d.get('query',{}).get('pages',{}).values():
        ii=p['imageinfo'][0];m=ii.get('extmetadata',{})
        out.append(dict(title=p['title'],thumb=ii.get('thumburl'),w=ii['width'],h=ii['height'],lic=m.get('LicenseShortName',{}).get('value'),artist=re.sub('<[^>]+>','',m.get('Artist',{}).get('value',''))[:60],page=ii.get('descriptionurl')))
    return out
if __name__=='__main__':
    q,tag,outdir=sys.argv[1],sys.argv[2],sys.argv[3]
    os.makedirs(outdir,exist_ok=True)
    res=search(q,int(sys.argv[4]) if len(sys.argv)>4 else 8)
    meta=[]
    for i,r in enumerate(res):
        if not r['thumb'] or r['thumb'].endswith(('.tif','.pdf')): continue
        fn=f'{outdir}/{tag}_{i:02d}.jpg'
        try:
            open(fn,'wb').write(get(r['thumb']));r['file']=fn;meta.append(r);print(fn,r['lic'],r['title'][:70])
        except Exception as e: print('ERR',e)
        time.sleep(1)
    json.dump(meta,open(f'{outdir}/{tag}.json','w'),ensure_ascii=False,indent=1)
