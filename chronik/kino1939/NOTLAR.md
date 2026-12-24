# September 1939, sinematik (CDM)
Boran istedi: "Tırmanış" (lol/tirmanis) gibi sinematik, dünya görseli ve haritalarla savaşın ilk ayı. Önce örnek kareler, sonra 30 saniyelik örnek video.
Durum: 7 örnek kare `proben/` içinde, seçim/onay bekleniyor. 30 sn kurgu (`film.js`) ve ses onaydan sonra.

## Kurallar
Harf harf beliren yazı yok; tek yazı en sonda. Yazılarda sarı/turuncu yok. Kredi harcanmaz (müzik/ses için önce sor).

## Kod (build/)
`npm i`, `python3 bake.py SCRATCH`, `python3 bake_globus.py SCRATCH`, `DATA=SCRATCH/sin/data ./bogen.sh KLASOR` (7 kare + tabaka, ~20 sn).
- Hepsi kodla: hazır görüntü ve AI yok. Kabartma: AWS terrarium z7 (dl/dem) ve z4 (dl/d4). Yer dokusu NASA Blue Marble (wk/eu_l6, earth_l4). Bulut: NASA GIBS VIIRS 2022-09-01 (dl/cl). Nehir, göl, şehir: Natural Earth 10m (dl). Sınırlar: tagfuertag/kod/borders1939.py.
- Cephe: `DEU` ve `SOW` listeleri (şehir + ulaşıldığı gün), aradaki yerler enterpolasyon. Yaklaşık gidişat, kesin mevzi hattı değil.
- 28 Eylül hattı: Narew, Bug, San gerçek nehir yatağını izler, arası yaklaşık.
- Uzay karesinde güneş, 1.9.1939 saat 4.45 (MEZ) konumunda: terminatör gerçekten Polonya'dan geçiyor.
- Şehir ışıkları 1939 nüfusuna göre; görsel yorumdur.
