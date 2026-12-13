#!/usr/bin/env python3
"""kanallar.json dosyasini acik IPTV listelerinden (iptv-org/iptv, streams/*.m3u) yeniler.

Kullanim:  python3 guncelle.py /yol/iptv-org/iptv/streams [--test]

- Sadece https ve icinde .m3u8 olan kaynaklar, YouTube yok, "Geo-blocked" isaretliler yok.
- Uygulamada zaten bilinen kaynaklar (kanal-adlari.json) eklenmez.
- --test: her kaynagin oynatma listesini (#EXTM3U) indirmeyi dener. Kaynak sunucudan 4xx/5xx
  veya bos/yanlis cevap gelirse listeye alinmaz. Ag erisimi bu makineden kapaliysa
  (proxy 403, zaman asimi) test yapilamaz; o kaynaklar "denenmedi" diye yine eklenir.
- Onceki kanallar.json'daki kaynaklar silinmez, sadece yeni bulunanlar eklenir (kanal basina en fazla 8).
"""
import sys,re,glob,json,unicodedata,datetime,urllib.request,urllib.error,collections

def norm(n):
    n=re.sub(r'\[[^\]]*\]|\([^)]*\)','',n).lower()
    n=n.translate(str.maketrans('çğıöşüâîû','cgiosuaiu'))
    n=unicodedata.normalize('NFKD',n)
    return re.sub(r'[^a-z0-9]','',n)

def probe(url):
    """True: calisiyor, False: olu, None: denenemedi."""
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=8) as r:
            head=r.read(2048).decode('utf-8','ignore')
            return head.lstrip().startswith('#EXTM3U')
    except urllib.error.HTTPError:
        return False
    except Exception as e:
        text=str(e)
        if 'Tunnel connection failed' in text or '403' in text and 'proxy' in text.lower(): return None
        return None

def main():
    streams=sys.argv[1]; test='--test' in sys.argv
    names=json.load(open('kanal-adlari.json',encoding='utf-8'))['channels']
    have={norm(n):(n,set(u)) for n,u in names.items()}
    try: old=json.load(open('kanallar.json',encoding='utf-8')).get('channels',{})
    except Exception: old={}
    cands=collections.defaultdict(list)
    for f in sorted(glob.glob(streams+'/*.m3u')):
        lines=open(f,encoding='utf-8',errors='ignore').read().splitlines()
        for i,l in enumerate(lines):
            if not l.startswith('#EXTINF'): continue
            name=l.split(',',1)[1] if ',' in l else ''
            if 'geo-blocked' in name.lower(): continue
            j=i+1
            while j<len(lines) and lines[j].startswith('#'): j+=1
            if j>=len(lines): continue
            k=norm(name)
            if k in have: cands[k].append(lines[j].strip())
    out={}; dead=0; checked=0
    for k,(nm,known) in have.items():
        kept=[u for u in old.get(nm,[]) if u not in known]
        for u in cands.get(k,[]):
            low=u.lower()
            if not low.startswith('https://') or '.m3u8' not in low or 'youtu' in low: continue
            if u in known or u in kept: continue
            if test:
                r=probe(u)
                if r is not None: checked+=1
                if r is False: dead+=1; continue
            kept.append(u)
        if test:   # onceki kaynaklardan artik olenleri ele (sadece test edilebiliyorsa)
            kept=[u for u in kept if probe(u) is not False]
        if kept: out[nm]=kept[:8]
    doc={"version":1,"updated":datetime.date.today().isoformat(),"channels":out}
    json.dump(doc,open('kanallar.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('kanal',len(out),'kaynak',sum(len(v) for v in out.values()),'test edilen',checked,'olu',dead)

main()
