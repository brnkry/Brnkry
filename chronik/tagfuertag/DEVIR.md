# DEVİR: "Der Zweite Weltkrieg, Tag für Tag" (CDM, Almanca)

Yeni oturumda önce bu dosyayı oku. Kullanıcı Boran, sohbet Türkçe, içerik Almanca. Uzun tire yok.

## Fikir
Haftalık seri. Bölüm 1 = 1 - 7 Eylül 1939. Gerçek bir harita üzerinde gün gün anlatım. Objektif, kesin doğru bilgi.
Bir ülke anlatılırken o ülke öne çıkar, diğerleri soluklaşır. Yanda bilgi kartı, oklar, cephe hareketi.

## Boran'ın kuralları (v1 stil karesine tepkisi, aynen uygulanacak)
- Font: Boran'ın verdiği **Quarterback** (zip: `Quarterback Personal Use.otf` + `Quarterback - Stamp Personal Use.otf`). Umlautlar çalışıyor; ß büyük harfte B gibi görünüyor, SS yaz. Lisans "Personal Use" (ticari kullanım için lisans gerekebilir, Boran'a bir kez söylendi mi kontrol et).
- Yazılarda/arayüzde **SARI ve TURUNCU KESİNLİKLE YOK**. Bayrakta varsa bayrakta kalır.
- v1 (koyu harita + sarı çerçeveli kart) "çok Claude gibi" bulundu. Farklı renk tonları, daha gerçekçi, "Claude editi" gibi durmayan animasyonlar. İnternetten ilgi çekici animasyon tarzlarına bakılabilir.
- Haritada her ülkenin **bayrağı ülkenin şeklini alarak bütün bölgeyi kaplasın**.
- Almanya için şimdilik **gamalı bayrak** kullanılacak (tarih anlatımı).
- **Giriş sahnesi** (seslendirmesiz): uzaydan dönen Dünya, yavaşça yaklaşır, savaşın başlangıç tarihi yazılır, yaklaştıkça Polonya'ya iner. Harita **küre şeklinde** kalır (düz harita değil).
- Bilgiler kesin ve doğru olacak.
- Onay ala ala ilerle.
- Boran yeni oturumda bilgisayarını bağlayıp **örnek bir video gösterecek, "onun gibi" isteyecek**. Önce o videoyu incele, stili ona göre kur.

## Yapılanlar (kod: `chronik/tagfuertag/kod/`)
- `frame.py`: v1 stil karesi (reddedildi, sadece sınır mantığı için referans).
- `borders1939.py`: 1 Eylül 1939 sınırları. CShapes 2.0 (ETH, CC BY-NC-SA: ticari değil, dikkat) + Natural Earth.
  Düzeltmeler: Avusturya + Bohemya-Moravya + Memel -> Almanya; Slovakya ayrı; Karpat-Ukrayna -> Macaristan; Danzig Serbest Şehri ayrı (yaklaşık poligon).
- `prep.py`: NASA Blue Marble dokusunu renklendirir (okyanus koyulaştırma), Avrupa için bayrak katmanı (bayrak ülke şekline maskeli, kapsama kutusu "cover"), ülke ID haritası, sınır çizgisi haritası üretir.
- `globe.py`: numpy/cv2 küre render motoru. Gerçek perspektif kamera (D = kamera uzaklığı, Dünya yarıçapı birimi), güneş ışığı ve gece tarafı, atmosfer halkası, yıldızlar, mip seviyeleri, bayrak + rölyef karışımı, odak/soluklaştırma (`focus`, `dim`), `project()` ile yazı konumu.
- `intro.py`: 17 sn giriş. Kamera -95° boylamdan Polonya'ya (19.6E 51.6N) döner ve iner, bayraklar 6.8 ile 10.2 sn arasında belirir, 11 sn'den sonra Polonya dışı soluklaşır. Yazı: "1. SEPTEMBER 1939" + "EUROPA AM MORGEN DES KRIEGES", sonra Polonya üstünde "POLEN". Renkler: kırık beyaz ve soğuk gri-mavi.
  **Henüz hiç kare görülmedi.** İlk test (5 kare, 4 çekirdek) 8 dakikada bitmedi ve durduruldu. Muhtemel neden: her worker büyük dokuları ve 4 seviye pyrDown'u yeniden kuruyor, render 1.5x süper örneklemede (2880x1620) tam ekran trigonometri yapıyor. Hızlandır: mip'leri önceden diske yaz, ss=1.0 ile test et, gerekirse sadece küre bölgesini hesapla.
- `flags2png.js`: SVG -> PNG (Chromium, img etiketiyle, 2400 px genişlik).
- `drawflags.py`: indirilemeyen bayrakları çizer (Macaristan sade üç renk, Yugoslavya, İspanya 1939 armasız, SSCB 1936 basit çizim, İngiltere). İngiltere için gerçek SVG sonradan indi (`assets/flags_drawn/Flag_of_the_United_Kingdom.png`).
- `assets/flags_svg/`: Wikimedia'dan inen 1939 bayrak SVG'leri (Almanya 1935-45, Danzig, Slovakya 1939-45, İtalya 1861-1946, Arnavutluk 1939-43, Litvanya 1918-40 ve modern olanlar).

## Intro v2 + Tag 1 (Aralık 2026, `kod/v2/`)
- `tl.py`: zaman çizelgesi. Duraklar sadece cümle sonlarında (CUTS), daktilo zamanlaması `quote_times()` (görüntü ve ses aynı tablo), geçiş P0..TAG1_0, `T1(v)` = Tag 1 ses zamanı.
- `intro_v2.py`: siyah açılış yok (alıntı doğrudan küreye geçer), tarih kutusu büyümez (sadece rakam dönmesi + parlama), etiket titremesi giderildi (blit: mip seviyeleri aynı pencereye hizalı + 2x süper örnekleme), medya paneli hedefin karşı tarafına konur (x = (lon, lat)), geçişte oklar ve bayraklar çekilir, kamera dünyaya döner, "DER ZWEITE WELTKRIEG / TAG FÜR TAG", sonra "TAG 1 / FREITAG, 1. SEPTEMBER 1939", harita Tag 1'e iner.
- `globe_v2.py`: küre kareleri (globe/ 8.4-22 sn, trans/ geçiş kameraları `CAMS=` ile dökülür).
- `audio_t1.py`: ses katmanları (iki anlatım, intro müziği + ElevenLabs devam müziği m1 104. sn'den, daktilo, saat tiki). Miks: anlatım -16, müzik -28.5 + 2.5 kHz -3 dB, son -14 LUFS.
- Tag 1 klipleri: UFA Tonwoche 470 ve Universal Newsreel 803 (NARA, kamu malı). Kartlar: Franz Krause/Grass, 1998 kararları, Reichstag "seit 5.45", ilk atışlar 4.45, Krojanty efsanesi.
- Süre 4:16.7. Sonraki adım: Boran'ın kulak/göz kontrolü, sonra Tag 2.

## Tag 2-4 (Aralık 2026)
- Ses: `ww2_wbw_t2_3_4.mp3` (195.5 sn), SPL1 52.15 / SPL2 154.45'te bölünür; her gün arası DG 3.4 sn "TAG n" kartı (`tl.py`: `T2`, `DAYCARDS`). Süre 7:42.9.
- Düzeltmeler (Boran notları): 0:42 nefes kesiği (CUTS sessizliğe), gün sayısına göre tik sesi (`date_ticks()`: 1-3 gün tek tek tik, çok gün yumuşak tarama + son tik), arka plan mozaiği 2:00 sıçraması (`t % 120` kaldırıldı), intro müziği "Der Zweite Weltkrieg"den önce biter (M0 = 7.32), devam müziği m1 19. sn'den, 80 sn döngü (57.7-137.7), müzik -30 LUFS, başlıkların arkasında koyu bant, medya paneli okları ve kartları kapatmaz (`media_x` puanlama), gün geçişinde haftanın günü de değişir.
- Klipler: UFA Tonwoche 471 (archive.org 1939-09-14-UfA-Tonwoche-471), Castle Films "War in Europe" 1940 (archive.org 51424-war-in-europe-mos, Periscope filigranı kırpıldı 496:372:179:0), Universal 803. Stutthof, Bromberg ve Tschenstochau katliamı için görüntü yok: harita + kart.
- Render: FPS 25 (12088 kare), 10 parça `FR=a:b`, 3 paralel (~45 dk). Küre kareleri OUT klasöründe `globe/` ve `trans/` olmalı (yoksa symlink). İlk tam sürüm 18.12.2026 teslim edildi (8:03.5, 6 parça); sonraki adım: Boran'ın kontrolü, sonra kapak ve metadata.

## Tag 5-7 + 1. hafta sonu (Aralık 2026)
- Ses: `ww2_wbw_t5_6_7.mp3` (144.5 sn), SPL3 35.66 / SPL4 81.75 gün kartları, SPL5 140.0'da 1.2 sn ara ve tarih 8 Eylül'e yuvarlanır ("Am nächsten Morgen"). `tl.py`: `T3`, `END0..ENDTV`, toplam 10:23.
- Kapanış: tarih ortaya gelip büyür, harita küreye uzaklaşır (arka planda mozaik), tarih küreden önce kaybolur, küre ENDG'de (D 6) durur ve çok yavaş döner, ENDS'ten sonra görüntü karartılarak kapanır (TV efekti yok, `tv_off` kullanılmıyor). Küre kareleri `CAMS=` ile döküm, 15000 üstü kareler `globe_v2.py` (ONLYTRANS=1) ile `t1/render/trans`'a.
- Genel düzeltmeler: harita katmanları homografi ile aynı geometriye oturtulur (çift çizgi ve zoom bozulması bitti), sesler işlenmez (`debreath` kapalı: kelime arası pegel düşürme kesik kesik, makineli tüfek gibi duyuluyordu; Boran istemedi, tekrar açma), ay değişiminde tarih genişliği yumuşak, etiket parlaklığı yumuşak geçer, oklar cv2 vektör (şekil değiştirmez), medya paneli şehir/ülke etiketlerini kapatmaz, sabit panel tarafı için `(lon, lat, 'L'/'R')`. Bayraklar yalnızca ilgili cümlede (FLAGS listesi).
- USA sapması (T3 24.8-32.9): harita küreye uzaklaşır, küre ABD'ye döner (1939 cshapes sınırları + Alaska, `usa_layer`), Roosevelt paneli, sonra aynı haritaya geri. 1939 ABD bayrağı (48 yıldız) prosedürel. Westerplatte beyaz bayrağı direkte dalgalanan bez (`white_flag_sprite`). Tuval karışımı rampası 0.015 (uzun yarı karışım = çift harita görüntüsü, 9:45 hatası).
- 1 Eylül tarih geçişi "Wenige Stunden später"de kalır: "1. September, 4.45 Uhr" emrin saldırı zamanıdır, Gleiwitz akşamı hâlâ 31 Ağustos.
- Klipler: UFA Tonwoche 472 (archive.org 1939-09-20-UfA-Tonwoche-472) ve öncekiler. Görüntüsü olmayanlar (Krakau, Bromberg infazları, Güney Afrika, Barking Creek, Heydrich): harita animasyonu + kart (radar yayları, Varşova'dan doğuya oklar, Saar oku).
- Yazı tipinde Ś ve Ł yok: RYDZ-SMIGLY, MLAWA.

## Veri indirme (yeni makinede)
```
# Sınırlar ve kıyılar
curl -sSL -o cshapes.geojson https://icr.ethz.ch/data/cshapes/CShapes-2.0.geojson
for f in ne_50m_admin_0_countries ne_10m_land; do curl -sSL -o $f.geojson https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/$f.geojson; done
# NASA Blue Marble karoları (GIBS, kamu malı). Seviye 4: 20x10 karo dünya; seviye 6: Avrupa satır 4-12, sütun 36-49
B=https://gibs.earthdata.nasa.gov/wmts/epsg4326/best/BlueMarble_ShadedRelief_Bathymetry/default/2004-08-01/500m
# $B/{seviye}/{satır}/{sütun}.jpeg -> earth_l4.jpg (10240x5120) ve eu_l6.jpg (7168x4608, lon -18..45, lat 72..31.5) olarak birleştir
```
Wikimedia büyük dosyalarda 429 veriyor. SVG'ler `upload.wikimedia.org/wikipedia/commons/{md5[0]}/{md5[:2]}/{ad}` ile, aralarında 7 sn+ bekleyerek iniyor.

## 1. hafta: doğrulanmış bilgiler (web araştırması)
- **31 Ağustos akşamı, Gleiwitz:** SS'in sahnelediği sahte saldırı (Naujocks, Heydrich'in emri), radyo istasyonu. Franciszek Honiok öldürülüp "kanıt" yapıldı. Ayrıntılar tartışmalı, genel ifade kullan.
- **1 Eylül:** Schleswig-Holstein Westerplatte'ye yaklaşık 04:45'te ateş açtı (seyir defteri 04:48; "kurz vor 5 Uhr / gegen 4.45 Uhr" de). Westerplatte'de 182 asker + 27 sivil, yani **rund 200**. Wieluń bombalaması (Polonya kaynakları 04:40, kesin değil; ölü sayısı 127 doğrulanmış ile 1.200 arası; "Hunderte Zivilisten" de). Hitler Reichstag'da "Seit 5.45 Uhr wird jetzt zurückgeschossen" dedi; saat de iddia da yanlış.
  Krojanty: 1 Eylül akşamı 18. Pomeranya Ulanları piyadeye hücum etti, sonra Alman zırhlı araçlarının ateşine girdi. Tanklara mızrakla saldırı **efsanedir**; Alman propagandası kullandı (İtalyan gazeteci Montanelli kökeni tek kaynak, kullanma).
- **3 Eylül:** İngiliz ültimatomu 11:00'de doldu, Chamberlain 11:15'te radyoda. Fransa 17:00. Avustralya ve Yeni Zelanda aynı gün. Akşam U-30 (Lemp) Athenia'yı batırdı (yaklaşık 19:40); ölü sayısı kaynaklara göre 112 ile 117 arası ("mehr als 110 Menschen"). Dönitz U-30'un seyir defterini değiştirtti.
- **4 Eylül:** RAF'ın Wilhelmshaven'daki filoya ilk saldırısı. Blenheim'lardan 5'i düştü, toplam kayıp yaklaşık 7 uçak, ciddi isabet yok. Patlamayan bomba bilgisi **doğrulanmadı**, kullanma.
- **5 Eylül:** Roosevelt tarafsızlık bildirisi (Proclamation 2348).
- **6 Eylül:** Güney Afrika savaş ilan etti (Kanada 10 Eylül). Krakau'ya Alman 14. Ordusu girdi (yaygın tarih 6 Eylül, ikinci kaynakla teyit et). Barking Creek: radar hatası, RAF kendi Hurricane'lerini düşürdü, Pilot Officer Montague Hulton-Harrop öldü (savaşta ölen ilk İngiliz savaş pilotu).
- **Polonya hükümeti:** 4 Eylül'den itibaren Varşova'dan tahliye, birkaç günlük süreç. Kesin gece verme.
- **7 Eylül:** Westerplatte teslim oldu (cephane ve erzak bitti). Polonya kaybı 15-20 ölü ("mindestens 15"). Fransız Saar taarruzu 7 Eylül'de başladı, sınırlı ve kararsız.
- Polonya nüfusu 1939: rund 35 Millionen.
- Bromberg (3 Eylül) konusu Boran'a soruldu, cevap gelmedi.

## Yarım kalan başka iş: Stuka paketi (chronik/stuka/metadata.md)
- Askerlerin Stuka'ya baktığı yeni kapak (Stuka silüeti: rare.mp4 9.40 sn).
- Facebook ve Instagram metinleri İngilizce, İspanyolca, Portekizce.
- Ayrı `**Facebook-Tags** (ohne #, Feld "Tags")` bloğu.

## Woche 2 (8. bis 14. September 1939), Aralık 2026
- Senaryo: `script_woche2.md`. Kapak seçenekleri A-J: `thumbnails/Woche2_*_1280.jpg` (seçim Boran'da).
- Seslendirme TAMAM: `assets/audio_w2/` (Jon - Catalyst `dSByRdUbTGloB7TFA1qD`, eleven_v4, etiket "[National Geographic documentary narration, deep, serious and steady, calm measured pace]", her parça tek deneme).
  Dosyalar: `w2_intro_tag08.mp3` (intro 0 ile 29.75 sn, sonra Tag 8), `w2_tag09.mp3` ... `w2_tag14.mp3`, dinleme için `w2_anlatim_komplett.mp3`.
  Senaryodan sapmalar (güvenli seçenekler): "viele Gefangene" (Tausende değil), Raginis "Nach ihren Berichten nimmt er sich ... das Leben", Tag 14 "Gdingen" (1. haftadaki Almanca adlarla tutarlı), Rosch ha-Schana cümlesi kaldı (Yom Kippur 23.9.1939 → 1 Tischri 14.9, akşamı 13.9, doğru).
- Kelime zamanları: `kod/w2/*.words.json` (faster-whisper small, yerel; Whisper yazımı isimleri yanlış yazar, zamanlar doğru).
- Zaman çizelgesi: `kod/w2/tl_w2.py` (soğuk açılış 7 sn, intro OFF 9.5, başlık 41.0, Tag 8 47.9, gün kartları DG 3.4, toplam 8:03.5).
- Başlık: soğuk açılış Molotow telgrafı (daktilo, 9.9.1939), küre, intro, küre üstünde "DER ZWEITE WELTKRIEG / DIE ZWEITE WOCHE", sonra "TAG 8 / FREITAG, 8. SEPTEMBER 1939", gün kartları TAG 9-14.
- Kod (`kod/w2/`): `render_w2.py` (intro_v2'den; kullanım `python3 render_w2.py WK CV ARCH MED OUT part nparts [zamanlar]`, `ONLY` test kareleri, `CAMS=dosya` küre kameraları, `FR=a:b` kare aralığı), `globe_w2.py` (küre kareleri `out/globe` + `out/trans`), `rivers_w2.json` (Natural Earth: Weichsel, Narew, Bzura, San, Bug), `canvases.py` C7-C10 (Varşova, orta Polonya Bzura-Radom, doğu Brest-Lemberg-Frampol, Wizna/Narew).
  Yeni katmanlar: Polonya hareket okları ('pl' kırmızı), nehirler, Varşova 1939 şehir alanı, semt etiketleri (Ochota, Wola, Praga), Wizna bunker noktaları, yangınlar, Moskova telgraf kartları (daktilo, `TCARDS`), Frampol şeması, Kanada sapması (ABD sapması gibi küre dönüşü, Red Ensign).
- Ses: `audio_w2.py RAWDIR OUT` (mp3'ler 48 kHz float raw'a çevrilir) + `mix_w2.sh STEMDIR OUT.wav` (anlatım -16, müzik -30 + 2.5 kHz -3 dB, son -14 LUFS). Intro müziği dosyada 66.25 sn'den başlar, doruk başlıktan önce biter; devam müziği **A** (Boran seçti), 19. sn'den, 80 sn döngü 58.2-138.2. Daktilo `daktilo_3`, tik `saat_tik_1`.
- Render: 12 parça `FR=a:b`, `xargs -P3` (kare başına ~0.5 sn/işlem, toplam ~45 dk).
- Render ortamı (scratchpad, kalıcı değil): `wk/`, `cv/` C1-C10, `arch2/*.raw` klipler, `med2/mosaic.png`, küre kareleri.

## Woche 3 (15. bis 21. September 1939), Aralık 2026
- Senaryo: `script_woche3.md`. Seslendirme: `assets/audio_w3/` (w3_intro, w3_tag15 ... w3_tag21). Kelime zamanları `kod/w3/*.words.json`.
- Zaman çizelgesi `kod/w3/tl_w3.py`: alıntı (Sovyet notası 17.9.1939) 0-7.2 sn, ses OFF 7.3, başlık N(38.3), Tag 15 55.5 sn, gün arası 1.2 sn, toplam 8:20.6. Holocaust uyarısı (Inter, sol üst) TD(21, 4.4) ile TD(21, 29.4) arası.
- Kod `kod/w3/`: `render_w3.py` (w2'den), `globe_w3.py` (küre alıntıdan Moskova'ya döner; kareler QX0'dan), `audio_w3.py ASSETS SFXRAW OUT` + `mix_w3.sh` (-14.0 LUFS). Müzik: intro (dosyada 61.6 sn'den, doruk başlıktan önce biter) + devam **B** (tek hafta B, çift hafta A).
- Görseller: U 29'un Wilhelmshaven'a dönüşü ve Courageous'un havadan görüntüsü archive.org `20354auboatsinkscourageousmos` (Periscope, 26.2-31.4 ve 40.3-48.2 sn; Hitler ve bayrak kareleri kullanılmadı). Rydz-Śmigły fotoğrafı Polona (kamu malı, `thumbnail?type=large` 800x1200; tam çözünürlük giriş istiyor). DE bayrağındaki gamalı haç yumuşak daireyle bulanık (`_soft_blur`).
- EKSİK FOTOĞRAFLAR (Wikimedia 429, NAC Incapsula, IWM 403): ORP Orzeł (Commons "ORP Orzel.jpg", "ORP Orzeł w Gdyni.jpg"), Courageous'un batışı, Grudziński, Grzybowski, Chalchin Gol, Dąbek, Piskor, Călinescu. Kod bunları `med3/` içinde bulursa kendisi gösterir (p_orzel1.jpg tam ekran, p_orzel2, p_cour_sink, p_grudz, p_grzyb, p_khalkhin, p_dabek, p_piskor, p_calin). Gelirse yalnızca ilgili gün `FR=a:b` ile yeniden render edilir.
- Teslim: `WK3_Dritte_Woche.part0-5` (1.46 GB). Render ~45 dk (12 parça, -P3).

## Woche 1 in 9:16 (23.12.2026, teslim edildi)
`kod/v2/dik_w1.py ZIEL` dikey kodu üretir; önce haritalar (`canvases.py`), küre kareleri (`globe_v2.py`), sonra `intro_v2.py` 260 karelik parçalar halinde (4 paralel, tam render yaklaşık 60 dk). Parçalar bt601 etiketsiz çıkar, birleştirirken bt709'a çevrilir (`scale=in_color_matrix=bt601:out_color_matrix=bt709`). Ses bitmiş 16:9 filmden aynen kopyalanır. Altyazı gömülmez, SRT ayrı (de, en, es, pt).
