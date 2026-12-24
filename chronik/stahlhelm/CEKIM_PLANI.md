# Stahlhelm: çekim planı

Kural: tam 3D yalnızca miğferlerde. Diğer her yerde gerçek film ya da derinlik hareketli gerçek fotoğraf. Ekranda az yazı, sarı ve turuncu yazı yok, müzik Documentary Show değil.

## Filmler

| Kod | Film | Görüntü | Kaynak |
|---|---|---|---|
| A | German War Film 1914-1918 (NARA) | 720p | archive.org `yt_TfVoyq6dRz4` |
| B | Battle of the Somme, 3. makara (NARA) | 1080p | archive.org `111-m-59-r3` |
| C | Battle of the Ancre, 2. makara (NARA) | 1080p | `ancre2`, NARA 111-M-60 |
| D | Battle of the Ancre, 3. makara (NARA) | 1080p | archive.org `111-m-60-r1_HD_2Mbps` |
| E | Deutsche Wochenschau 543, 29.01.1941 | 1080p, 1416x796 kadraj (kanal adı kadraj dışında) | archive.org `youtube-WCj2iuaLruo` |
| F | Der Infanterie Nahkampf, 1918 (Bundesarchiv) | 640x480, logolu | filmportal.de |

1080p dosyalar eski filmin 1080p taramasıdır, 4:3 kareye oturur. Kurgu motoru: `kod/kurgu/` (124 sahne, her sahne senaryodaki bir ifadeye bağlı). Seslendirme gelince `kod/kurgu/zaman.json` (kelime zamanları) yazılır, kurgu sese kendiliğinden oturur: `REHBER=0 bash lauf.sh AUSGABE`, ses `python3 ton.py AUS.wav SES.mp3`.

## Sahneler

| Bölüm | Görüntü | Tür |
|---|---|---|
| 1 Giriş | Dean'in 5 numaralı miğferi (06), sonra 01: kamera yavaşça kartala, kenara, içteki isme bakar | foto, derinlik |
| 2 Tehlike | A 3:30-5:22 Pickelhaube yürüyüşü; A 14:14-16:34 huni tarlası; havada patlayan şarapnel ve siper | film; miğfersiz baş üstünde kısa 3D |
| 3 Yemek kabı | C 0:21-0:49 kaptan yemek yiyen askerler; D 0:21 Adrian miğferli asker; D 0:35 ve 4:19-4:33 Brodie | film |
| 4 Doktor | Çelik levhadan miğferin oluşması; A 19:22-19:50 M1916'lı makineli tüfekçiler; F 13:32 yakın plan; 05 Otto Dix | 3D + film + foto |
| 5 Işık deneyi | Üç baş, üç miğfer, gezen ışık | **3D ana sahne** |
| 6 Bedeli | Alın plakası takılır (3D); Dean s. 135 ve 141 çizimleri; Dean 5 (06) | 3D + belge |
| 7 Fabrika | E klibi sırayla: levha, pres, kenar, fırın, boya, arma, deneme atışı, parmakla göçük | film |
| 8 Okuma | Üç bakış: delik (M1916, M35, M40 yan yana), kenar (M40, M42), yan (02, 03, sonra armasız 07) | 3D yakın plan + foto |
| 9 Dönüş | Miğfer formu Kevlar miğfere dönüşür; Bundeswehr 2004/2005 fotoğrafları | 3D + foto |
| 10 Kapanış | 01'e dönüş: delik, kenar, kartal, kurdele, isim. Son kare isim | foto, derinlik |

## Render
Tam 3D süresi yaklaşık 90 saniyede tutulur (4, 5, 6, 8, 9). Onaydan sonra yapılacak ek model: M35, M40 ve M42 kenar ve delik ayrıntıları, alın plakası, Kevlar miğfer.

Durum: ilk kurgu (v1, 7:36, sessiz) teslim edildi. v1'de bazı fotoğraflarda sahne başında/sonunda miğfer kenarı çift görünüyor; `motor.py` içinde düzeltme yazıldı, henüz kontrol ve render edilmedi (`pruef.py` ile bak). Sıradaki render seslendirme ve renkli fotoğraflar gelince.
