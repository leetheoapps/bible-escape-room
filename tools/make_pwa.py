# Usage: python3 make_pwa.py <folder> <short name> <theme color> <cache prefix>
import sys,os,shutil,hashlib,re
d,short,theme,pref=sys.argv[1:5]
src=open(f'{d}/index.html',encoding='utf-8').read()
i=src.lower().find('<!doctype html>',1); h=src[i:src.rindex('</html>')+7] if i>0 else src
title=re.search(r'<title>(.*?)</title>',h).group(1)
HEAD=f'''<link rel="manifest" href="manifest.webmanifest">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="{short}">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="apple-touch-icon" href="icon-180.png">
'''
h=re.sub(r'<link[^>]*rel="(?:manifest|apple-touch-icon)"[^>]*>\s*','',h)
h=h.replace('</title>','</title>\n'+HEAD,1)
TAIL='''<script>if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});</script>
'''
if 'serviceWorker' not in h:
    k=h.rindex('</body>');h=h[:k]+TAIL+h[k:]
out=f'{d}/pwa';os.makedirs(out,exist_ok=True)
# Safety check: home-screen settings must sit inside <head>, or Safari makes a plain bookmark instead of an app.
_e=re.search(r'</head\s*>',h,re.I)
for _k in ('apple-mobile-web-app-capable','rel="manifest"','apple-touch-icon'):
    assert _e and 0<=h.find(_k)<_e.start(), 'STOP: '+_k+' is missing or outside <head>; Safari will not install this as an app'
open(f'{out}/index.html','w',encoding='utf-8').write(h)
ver=hashlib.sha1(h.encode()).hexdigest()[:10]
sw=open(os.path.expanduser('~/wtc/tools/sw.template.js')).read().replace('wtc-',pref+'-').replace('__VER__',ver).replace(", './weeks/index.json'","")
open(f'{out}/sw.js','w').write(sw)
import json
json.dump({"name":title.replace('&#39;',"'"),"short_name":short,"start_url":"./","scope":"./","display":"standalone","orientation":"any","background_color":theme,"theme_color":theme,
 "icons":[{"src":"icon-180.png","sizes":"180x180","type":"image/png"},{"src":"icon-512.png","sizes":"512x512","type":"image/png"}]},open(f'{out}/manifest.webmanifest','w'),ensure_ascii=False)
open(f'{out}/.nojekyll','w').close()
print(d,'built',len(h)//1024,'KB cache',ver)
