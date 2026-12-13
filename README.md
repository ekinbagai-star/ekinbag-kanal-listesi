# Ekinbag kanal listesi

Ekinbag Radyo TV uygulamasi bu depodaki `kanallar.json` dosyasini acilista indirir
ve kanallara ek kaynak olarak ekler. Internet yoksa cihazdaki son liste kullanilir.

## Bicim

```json
{"version":1,"updated":"2026-12-13","channels":{
  "TLC":["https://ornek.com/tlc.m3u8"],
  "TV8":{"front":["https://ornek.com/tv8-a.m3u8"],"back":["https://ornek.com/tv8-b.m3u8"]}
}}
```

- Anahtar kanal adidir (buyuk/kucuk harf fark etmez).
- Dizi yazilirsa kaynaklar mevcut kaynaklarin SONUNA eklenir.
- `front` kaynaklar ILK denenir, `back` kaynaklar sona eklenir.
- Sadece uygulamanin icinde oynayan dogrudan yayin (`.m3u8`) kabul edilir. Web sayfasi ve YouTube baglantilari yok sayilir.
- Kanal basina en fazla 8 kaynak okunur.
- Listeden gelen kaynaklarin yaninda uygulamada "·web" yazar.

## Uygulamanin kabul kurali (451)

Uygulama `kanallar.json` icindeki bir kaynagi yalniz `online-tv-tr-verified.txt`
(uygulama icinde) listesinde ayni kanal adi + tam adres ciftiyle varsa kullanir.
Yeni kaynagin gorunmesi icin o cift de uygulamaya eklenmelidir.

## Yayin akisi (EPG): epg.json

`epg.json` her 6 saatte GitHub Actions ile (`.github/workflows/epg.yml`,
`epg_olustur.py`, kanal eslemesi `epg-kanallar.json`) yenilenir. Kaynak: iptv-org/epg
(tvplus, digiturk, dsmart, turksatkablo). Uygulama acilista indirir, 3 saatte bir yeniler.

```json
{"version":1,"updated":"...Z","channels":{"Kanal D":[[baslangicEpoch,bitisEpoch,"Program adi"]]}}
```

- Anahtar uygulamadaki kanal adidir (buyuk/kucuk harf fark etmez); zamanlar saniye cinsinden UTC epoch.
- Pencere: son 1 saat ile sonraki 40 saat. Baslik en fazla 70 karakter.
- Bazi siteler (ornek: tvplus) GitHub sunucularindan 503 verebilir; kapsam o zaman daralir.
- Azerbaycan kanallari icin dogrulanmis kaynak yok.

## Zamanli gorev

Her pazar `guncelle.py --test` calisir ve `kanallar.json` dosyasini yeniler.
Yayin testi icin ag erisimi gerekir; erisim yoksa kaynaklar test edilmeden korunur.
