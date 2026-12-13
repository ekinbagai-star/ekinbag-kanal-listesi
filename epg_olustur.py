#!/usr/bin/env python3
"""Program akisi (EPG) dosyasi epg.json uretir.

Kullanim:  python3 epg_olustur.py /yol/iptv-org-epg-klonu

iptv-org/epg araciyla tvplus.com.tr, digiturk.com.tr, dsmart.com.tr, turksatkablo.com.tr
sitelerinden epg-kanallar.json'daki kanallarin onumuzdeki 2 gunluk akisini ceker ve uygulamanin
kullanacagi kucuk bir JSON'a cevirir:
  {"version":1,"updated":"...","channels":{"ATV":[[baslangic_epoch_sn,bitis_epoch_sn,"Program"],...]}}
Bir site cevap vermezse siradaki siteye gecilir; hicbir veri yoksa eski epg.json korunur.
"""
import sys,os,re,json,subprocess,datetime,xml.etree.ElementTree as ET

SITES=['tvplus.com.tr','digiturk.com.tr','dsmart.com.tr','turksatkablo.com.tr']
base=lambda i:i.split('@')[0]

def parse_time(s):
    m=re.match(r'(\d{14})\s*([+-]\d{4})?',s or '')
    if not m: return None
    t=datetime.datetime.strptime(m.group(1),'%Y%m%d%H%M%S')
    off=m.group(2) or '+0000'
    sign=1 if off[0]=='+' else -1
    delta=datetime.timedelta(hours=int(off[1:3]),minutes=int(off[3:5]))*sign
    return int((t-delta).replace(tzinfo=datetime.timezone.utc).timestamp())

def main():
    src=sys.argv[1]
    cfg=json.load(open('epg-kanallar.json',encoding='utf-8'))['channels']
    need={}   # xmltv id -> app name
    for name,ids in cfg.items():
        for i in ids: need.setdefault(i,name)
    os.makedirs('work',exist_ok=True)
    now=int(datetime.datetime.now(datetime.timezone.utc).timestamp())
    result={}; stats={}
    for site in SITES:
        left={i for i,n in need.items() if n not in result}
        if not left: break
        text=open(f'{src}/sites/{site}/{site}.channels.xml',encoding='utf-8').read()
        lines=[]
        for l in re.findall(r'<channel [^>]*>.*?</channel>',text,flags=re.S):
            found=re.search(r'xmltv_id="([^"]+)"',l)
            if found and base(found.group(1)) in left: lines.append(l)
        if not lines: continue
        chan=f'work/{site}.channels.xml'; out=f'work/{site}.xml'
        open(chan,'w',encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<channels>\n'+'\n'.join(lines)+'\n</channels>\n')
        cmd=['npm','run','grab','---',f'--channels={os.path.abspath(chan)}',f'--output={os.path.abspath(out)}',
             '--days=2','--maxConnections=5','--timeout=20000']
        try:
            subprocess.run(cmd,cwd=src,timeout=1500)
        except Exception as e:
            print(site,'hata',e)
        if not os.path.exists(out): stats[site]=0; continue
        try: tree=ET.parse(out)
        except Exception as e:
            print(site,'okunamadi',e); stats[site]=0; continue
        got=0
        for p in tree.getroot().findall('programme'):
            ident=base(p.get('channel',''))
            name=need.get(ident)
            if not name: continue
            start=parse_time(p.get('start')); stop=parse_time(p.get('stop'))
            title=(p.findtext('title') or '').strip()
            if start is None or stop is None or not title or stop<=now-3600 or start>=now+40*3600: continue
            result.setdefault(name,{}).setdefault((start,stop),title[:70])
            got+=1
        # Bu site sadece henuz verisi olmayan kanallari doldurur
        stats[site]=got
        # ayni uygulama kanali icin sonraki sitelerde tekrar aranmasin
    channels={}
    for name,items in result.items():
        rows=sorted([s,e,t] for (s,e),t in items.items())
        if rows: channels[name]=rows
    print('siteler',stats,'kanal',len(channels),'program',sum(len(v) for v in channels.values()))
    if not channels:
        print('Veri yok, eski dosya korunuyor'); return
    doc={"version":1,"updated":datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),"channels":channels}
    json.dump(doc,open('epg.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))

main()
