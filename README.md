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
