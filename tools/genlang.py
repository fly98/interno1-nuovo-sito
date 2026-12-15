#!/usr/bin/env python3
# Genera le pagine statiche in lingua (/en/, /es/, ...) a partire dalle pagine italiane e da assets/translations.js.
# Uso: python3 tools/genlang.py   (dalla radice del repo). Va rilanciato dopo ogni modifica ai testi.
import re,json,subprocess,os,html,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.path.join(ROOT,'tools'))
from meta_lang import M
LANGS=['en','es','fr','de','pt','zh']
LOC={'it':'it_IT','en':'en_US','es':'es_ES','fr':'fr_FR','de':'de_DE','pt':'pt_PT','zh':'zh_CN'}
PAGES=list(M.keys())
SITE='https://interno1.it'
def url(lang,page):
    p=('/'+page+'/') if page else '/'
    return SITE+(p if lang=='it' else '/'+lang+p)
def load_dict():
    out=subprocess.run(['node','-e',"global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));console.log(JSON.stringify(window.IU_I18N))",ROOT+'/assets/translations.js'],capture_output=True,text=True,check=True).stdout
    return json.loads(out)
def replace_elements(t,d,missing):
    out=[];pos=0
    op=re.compile(r'<(\w+)\b[^>]*?\sdata-i18n="([^"]+)"[^>]*>')
    while True:
        m=op.search(t,pos)
        if not m: out.append(t[pos:]);break
        tag,key=m.group(1),m.group(2)
        out.append(t[pos:m.end()])
        # trova la chiusura corrispondente (conteggio annidamento)
        depth=1;i=m.end();tp=re.compile(r'<(/?)'+tag+r'\b[^>]*?(/?)>')
        end=None
        while depth:
            n=tp.search(t,i)
            if not n: break
            if n.group(1): depth-=1
            elif not n.group(2): depth+=1
            if depth==0: end=n.start()
            i=n.end()
        if end is None or key not in d:
            if key not in d: missing.add(key)
            pos=m.end();continue
        v=d[key]
        if 'data-i18n-html' not in m.group(0): v=html.escape(v,quote=False)
        out.append(v); pos=end
    return ''.join(out)
def translate(t,d,missing):
    def el(m):
        open_,key,close=m.group(1),m.group(3),m.group(5)
        if key not in d: missing.add(key); return m.group(0)
        v=d[key]
        if 'data-i18n-html' not in open_: v=html.escape(v,quote=False)
        return open_+v+close
    t=replace_elements(t,d,missing)
    def at(m):
        tag=m.group(0)
        for pair in m.group(1).split(','):
            a,_,k=pair.partition(':'); a=a.strip(); k=k.strip()
            if k not in d: missing.add(k); continue
            v=html.escape(d[k],quote=True)
            if re.search(r'\s'+a+'="',tag): tag=re.sub(r'(\s'+a+'=")[^"]*(")',lambda mm:mm.group(1)+v+mm.group(2),tag,1)
            else: tag=tag.replace(' data-i18n-attr=',' '+a+'="'+v+'" data-i18n-attr=',1)
        return tag
    return re.sub(r'<[^>]*data-i18n-attr="([^"]*)"[^>]*>',at,t)
def hreflang_block(page):
    L=['<!--hreflang-->']
    for l in ['it']+LANGS: L.append(f'<link rel="alternate" hreflang="{l}" href="{url(l,page)}">')
    L.append(f'<link rel="alternate" hreflang="x-default" href="{url("it",page)}">')
    L.append('<!--/hreflang-->')
    return '\n'.join(L)
def set_head(t,lang,page,title,desc):
    t=re.sub(r'<!--hreflang-->.*?<!--/hreflang-->\n?','',t,flags=re.S)
    t=re.sub(r'<html lang="[^"]*"','<html lang="%s"'%lang,t,1)
    if title is not None:
        e=html.escape(title,quote=True); d=html.escape(desc,quote=True)
        t=re.sub(r'<title>.*?</title>','<title>'+html.escape(title,quote=False)+'</title>',t,1,flags=re.S)
        for pat,val in [(r'(<meta name="description" content=")[^"]*','%s'),(r'(<meta property="og:description" content=")[^"]*','%s'),(r'(<meta name="twitter:description" content=")[^"]*','%s')]:
            t=re.sub(pat,lambda m:m.group(1)+d,t,1)
        for pat in [r'(<meta property="og:title" content=")[^"]*',r'(<meta name="twitter:title" content=")[^"]*']:
            t=re.sub(pat,lambda m:m.group(1)+e,t,1)
    u=url(lang,page)
    t=re.sub(r'(<link rel="canonical" href=")[^"]*',lambda m:m.group(1)+u,t,1)
    t=re.sub(r'(<meta property="og:url" content=")[^"]*',lambda m:m.group(1)+u,t,1)
    t=re.sub(r'(<meta property="og:locale" content=")[^"]*',lambda m:m.group(1)+LOC[lang],t,1)
    t=t.replace('</head>',hreflang_block(page)+'\n</head>',1)
    return t
def relink(t,lang):
    for p in PAGES:
        if p: t=t.replace(f'href="/{p}/"',f'href="/{lang}/{p}/"')
    t=t.replace('href="/"',f'href="/{lang}/"').replace("location.href='/'",f"location.href='/{lang}/'")
    t=t.replace('href="/roma/"',f'href="/roma/"')
    return t
def main():
    d=load_dict(); missing=set()
    for page in PAGES:
        src=ROOT+('/'+page if page else '')+'/index.html'
        it=open(src,encoding='utf-8').read()
        # pagina italiana: solo blocco hreflang
        it2=set_head(it,'it',page,None,None)
        if it2!=it: open(src,'w',encoding='utf-8').write(it2)
        base=it2
        for lang in LANGS:
            t=translate(base,d[lang],missing)
            title,desc=M[page][lang]
            t=set_head(t,lang,page,title,desc)
            t=relink(t,lang)
            t=t.replace('<script src="/assets/translations.js"></script>','<script>window.IU_FORCE_LANG="%s";</script>\n  <script src="/assets/translations.js"></script>'%lang,1)
            assert 'IU_FORCE_LANG' in t,(page,lang)
            out=ROOT+'/'+lang+('/'+page if page else '')+'/index.html'
            os.makedirs(os.path.dirname(out),exist_ok=True)
            open(out,'w',encoding='utf-8').write(t)
    # sitemap
    S=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    pri={'':1.0,'camere':0.9,'prenota':0.9,'contatto':0.7,'dove-siamo':0.6,'info':0.6}
    for page in PAGES:
        for l in ['it']+LANGS:
            S.append(f'<url><loc>{url(l,page)}</loc><priority>{pri.get(page,0.8)}</priority>')
            for l2 in ['it']+LANGS: S.append(f'<xhtml:link rel="alternate" hreflang="{l2}" href="{url(l2,page)}"/>')
            S.append(f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("it",page)}"/></url>')
    S.append(f'<url><loc>{SITE}/roma/</loc><priority>0.6</priority></url>')
    S.append('</urlset>')
    open(ROOT+'/sitemap.xml','w',encoding='utf-8').write('\n'.join(S)+'\n')
    print('chiavi mancanti:',sorted(missing))
main()

# rigenera anche le pagine 'vicino a' e le loro voci in sitemap
subprocess.run(['python3',os.path.join(ROOT,'tools','genvicino.py')],check=True)
