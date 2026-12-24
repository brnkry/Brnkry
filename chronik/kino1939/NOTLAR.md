# September 1939, sinematik (CDM)
Boran istedi: "Tırmanış" (lol/tirmanis) gibi sinematik, dünya görseli ve haritalarla savaşın ilk ayı. Önce örnek kareler, sonra 30 saniyelik örnek video.
Durum: 30 saniyelik deneme filmi bitti ve Boran'a gönderildi (24 Aralık 2026), geri bildirim bekleniyor. Müzik: Hafta 1/2 müziği (Documentary Show istemedi).

## Kurallar
Harf harf beliren yazı yok; tek yazı en sonda. Yazılarda sarı/turuncu yok. Kredi harcanmaz (müzik/ses için önce sor).

## Kod (build/)
`npm i`, `python3 bake.py SCRATCH`, `python3 bake_globus.py SCRATCH`, `DATA=SCRATCH/sin/data ./bogen.sh KLASOR` (7 kare + tabaka, ~20 sn).
- Hepsi kodla: hazır görüntü ve AI yok. Kabartma: AWS terrarium z7 (dl/dem) ve z4 (dl/d4). Yer dokusu NASA Blue Marble (wk/eu_l6, earth_l4). Bulut: NASA GIBS VIIRS 2022-09-01 (dl/cl). Nehir, göl, şehir: Natural Earth 10m (dl). Sınırlar: tagfuertag/kod/borders1939.py.
- Cephe: `DEU` ve `SOW` listeleri (şehir + ulaşıldığı gün), aradaki yerler enterpolasyon. Yaklaşık gidişat, kesin mevzi hattı değil.
- 28 Eylül hattı: Narew, Bug, San gerçek nehir yatağını izler, arası yaklaşık.
- Uzay karesinde güneş, 1.9.1939 saat 4.45 (MEZ) konumunda: terminatör gerçekten Polonya'dan geçiyor.
- Şehir ışıkları 1939 nüfusuna göre; görsel yorumdur.

## 30 saniyelik film
Sıra: `bake.py`, `bake_globus.py`, `bake_detail.py SCRATCH farbe|relief|licht` (Polonya için 122 m ayrıntı: NASA GIBS Landsat WELD 1999+2000 `dl/ls9`, `dl/ls0`; kabartma terrarium z9 `dl/d9`), sonra `node render.js KLASOR all 4 N` (N=0..3, toplam ~12 dk), `python3 audio.py KLASOR`, `./mux.sh KLASOR`.
- Kesmeler müziğin vuruşunda (3,333 sn): 11,667 ateş, 15 ilerleyiş, 18,333 Varşova ve Bzura, 21,667 Sovyet cephesi, 25 bölünme, 26,667 başlık. `film.js` içindeki `CUT`; aynı değerler `audio.py` başında.
- `./bogen.sh KLASOR 1,5,11.7 3`: istenen saniyelerden kontrol tabakası.
- Müzik: `intro_musik` (1,62 sn'den) + `devam_musik_A` (20,0 sn'den); 0,3 sn sessizlik 4.45 vuruşundan önce. Efektler kodla, krediyle üretim yok.
- Bilinen kalıntı: ülke sınırları yakından biraz köşeli.
