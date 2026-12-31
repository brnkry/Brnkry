# Devir notu: Chronik der Macht (CDM), Teil 2 ve Helmut Wick

Yeni oturum önce bu dosyayı, sonra `CLAUDE.md` ve `chronik/DERSLER.md` dosyalarını okusun. Branch: `claude/admiring-fermat-o69lm8`.

## Boran'ın kuralları (özet)
- Sohbet Türkçe, kanal içeriği Almanca (CDM) veya İngilizce (CoP). Uzun tire (— –) asla yok.
- Tarafsız, doğrulanmış bilgi. CDM üslubu: paradoks kancası, "Sein Name war …", sakin bitiş, retorik soru yok.
- Gamalı haç ve bayraklar küçük ve tam yerinde bulanık. Hitler görünebilir.
- API anahtarı sohbete yazılmaz. Bot korumaları aşılmaz (Google, Yandex, DuckDuckGo kapalı; Wikimedia ve Bundesarchiv yavaşlatıyorsa beklenir).
- ElevenLabs: Robert Ranger – Cool Storyteller (voice_id ML23UVoFL5mI6APbRAeR), eleven_v4, stability 0, similarity 0.75, TEK üretim.
- SHORTS (9:16): metnin başına MUTLAKA "[quickly reads]" eklenir. Uzun videolarda (Teil 2 gibi) eklenmez, hız kesilmez, sadece aşırı duraklamalar kısaltılır.
- Bir seferde bir iş. Yükleme paketi istendiğinde sohbete de yazılır.
- Sayfa geçişlerinde uzun bekleme yok: anlatım bitince yaklaşık yarım saniye, sonra sayfa döner (Teil 2 v3'teki gibi).
- Seri (Deutschland im Zweiten Weltkrieg) Facebook ve Instagram'a yüklenmiyor, sadece YouTube.
- Gamalı haç kontrolü HER görselde ve kapakta: Ritterkreuz ve Demir Haç ortası (kapak portresinde büyük görünür!), şapka ve göğüs kartalları, uçak kuyrukları, bayraklar. Kapak üretildikten sonra haç merkezi yakından kontrol edilir.
- Dosyalar GitHub'a yüklenir; küçük olanlar (kapak, görsel) ayrıca sohbete de gönderilir. Küçük düzeltmeler hızlı yapılır: önce isteneni düzelt ve teslim et, ek kontrol ve ek işler sonra ve kısa.
- Büyük videolar sohbete 400 MB altında, tercihen küçük parçalar halinde gönderilir (40 MB'lık parçalar test ediliyor).

## Teil 2 "Der Überfall auf Polen" (16:9, 10:42) — bitti, v3
- Kod: `chronik/serie/teil02_kod/` (teil2b.py ana motor, t2core.py, drawings2.py, gaps.py, mix2.py, render_v2.sh, srt_t2.py, thumbs_t2.py, story_t2.py, post_t2.py).
- Paket: `chronik/serie/teil02/metadata.md` (3 başlık + 3 thumbnail, bölümlü açıklama v3 sürelerine göre, etiketler, sabit yorum, topluluk gönderisi + anket, FB, IG, story'ler, EN çeviri). Thumbnail, story, post görseli, DE/EN SRT aynı klasörde.
- Render çıktısı (mp4) repoda yok; bulut bilgisayarı kapanınca silinir. Yeniden üretmek için: ses `teil02_stimme_a/b.mp3` → vcut.wav (a + 0,6 s sessizlik + b), gaps.py, mix2.py, render_v2.sh (8 paralel parça), concat + mux.
- Kalan: Boran videonun geri kalanını kendisi kontrol edecek; gelen düzeltmeler v4 olur.

## Helmut Wick (CDM, sıradaki)
- Senaryo: `chronik/wick/script_de.txt` (tarihsiz başlıyor). Boran'ın onayı bekleniyor, sonra tek seslendirme.
- Materyal kataloğu: `chronik/wick/material.md`, arama kodu `chronik/wick/kod/`.
  - Bundesarchiv: Wick'in 10 fotoğrafı (Porträt 101I-404-0512-17, Cockpit 101I-404-0546-09, Sperrle ile 146-2015-0025 …) ve 22 çevre fotoğrafı. `bild.bundesarchiv.de` arama sayfasındaki JSON'da DC5FileURL tam çözünürlük veriyor.
  - Film: Deutsche Wochenschau Nr. 531 (6.11.1940) yaklaşık 17:27–17:52, Göring Kanal kıyısında, "Major Wick … meldet dem Reichsmarschall das Richthofengeschwader". Nr. 532 HD (archive.org youtube-zUU-LNi7FBc) 14:01–17:06 Bf 109 ve Spitfire. Why We Fight: Battle of Britain (gemeinfrei) RAF sahneleri. Kamera-MG Bf 109.
  - Eksik: Commons'tan 16 dosya (Wick'in kupası ve nişanı, Dundas portresi ve anıtı, 609 Squadron, Isle of Wight), Bundesarchiv'den 6 dosya. İndirilen materyal Boran'a `Wick_Material.zip` olarak gönderildi; bulut bilgisayarı kapanınca kopyası silinir, gerekirse katalogdan yeniden indirilir.

## "Die zwei Streifen am Kragen" (CDM, 16:9, 9:27): yedi kısım, tam film v2
- Klasör `chronik/kragen/`: senaryo `SENARYO_v4.md`, üslup kararları `PLAN_v2.md`, kaynaklar `RAPOR.md` ve `gorsel/KAYNAKLAR_yeni.tsv`.
- Görüntü: three.js (headless Chromium), `kod/teilN_3d.js` + ortak `motor3d.js`, `ortak.js`; doku üretimi `hazirla*.py`; render `render3d.mjs` (60 karelik parçalar, 4 işlem). Bütün film siyah beyaz, yalnızca armalar renkli. Bu videoda gamalı haç bulanıklaştırılmaz (Boran'ın kararı).
- Ses: Jon (Catalyst), `musik/jon_teil*.mp3`; `ses_film.py` bütün filmin tek miksini yapar (Kısım 1 için `musik/jon_teil1_vcut.flac`). Cümle araları 0,73 ile 0,75 sn (`ara_olc.py` ile ölçülür). Müzik A/B dönüşümlü, geçişler kısım başlarında.
- Kısım süreleri (kare): 2665, 2160, 2225, 1830, 1920, 1480, 1900 (25 fps).
- Doğruluk düzeltmeleri: Camp Ritchie "etwa 2.000 jüdische Flüchtlinge aus Deutschland" (USHMM); savaş sonrası Reibert için yıl verilmez.
- Kapak (Boran'ın seçtiği tasarım): `thumbnails/Kragen_FINAL.jpg` (WAS BEDEUTET DAS?) ve `Kragen_FINAL_2.jpg` (WAS BEDEUTEN DIESE STREIFEN?): renkli adam, savaş arka planı, kırmızı kutudan çıkan siyah kenarlı ok. Kod: `kapak3_katman.py` (adam + savaş), `kapak3d_yazi.mjs` (three.js ile 3D yazı ve ok: yıpranmış çelik, koyu lake kırmızı), `kapak3d_birlestir.py`. Boran 3D'den vazgeçti: yeni yön `kapak4.py` (gerçek asker, gerçek yıkıntı, gerçek ateş, yırtık kağıtta düz yazı), Boran kepli eri seçti ve yakanın daha belirgin olmasını istedi: güncel `Kragen_Ruinen_Nah_1/2`, Boran onayladı, `Kragen_FINAL` ve `Kragen_FINAL_2` olarak kaydedildi; story ve topluluk görseli aynı tarzda (`story.mjs`, katmanlar `KATMAN=<klasör> kapak4.py`).
- Yükleme paketi hazır: `metadata.md`, `untertitel/` (DE + EN SRT, `srt.py`, metin `zeilen.txt`), `social/` (topluluk görseli, story görseli; story videosu `story.mjs` ile üretilir, mp4 depoya girmez).
- Kalan: Boran'ın yüklemesi.

## Stahlhelm filmi (CDM, 16:9, 7:35)
- Klasör `chronik/stahlhelm/`: senaryo `script_de.txt`, Türkçesiyle `SENARYO_v4.md`. Ses Jon (Catalyst) `musik/stimme_jon_v2.mp3`, müzik `musik/stahlhelm_musik.mp3` (sessiz girişi kesilir).
- Kurgu kodu `kod/kurgu/`: `sahneler.py` (çekim listesi), `motor.py` (görüntü türleri), `kurgu.py` (geçişler, yazılar), `ton.py` (ses miksi), `lauf.sh` (parça parça render). Üç başlı ışık testi ve vuruş: `kod/licht_einschlag.py` (Blender).
- Boran'ın kuralları: altyazı yok, whoosh az, aynı fotoğraf kendi üstüne bindirilmez, yabancı dildeki kitap satırının Almancası kâğıda yazılır.
- v3: girişte ve sondaki asker fotoğrafında yaka videosu tarzı vurgu (`glanz.py`: siyah beyaz zemin, renkli ve parlayan parça), kitap sayfaları okunacak kadar uzun kalır. Sıradaki: Boran onaylayınca Facebook için 9:16 (üst alt siyah yok).
- Kapak ve başlık: `stahlhelm/thumbnails/README.md` (2 kapak, sarı ve kırmızı sürüm; Quarterback yazı tipi, alt çizgi yok).
- Yükleme paketi hazır: `stahlhelm/metadata.md` (açıklama, etiket, topluluk gönderisi), görseller `stahlhelm/social/` (story yalnızca görsel).
- 9:16 (Facebook): `kod/kurgu/dik.py` + `dik_kamera.py` (aynı sahne listesi ve ses, sahne başına dikey kadraj; siyah bant yok). Render: `KG=... KOD=dik.py CRF=22 MAXR=9M bash lauf.sh KLASÖR 0 11379 4`, sonra parçalar birleştirilir, ses 16:9 ana dosyadan kopyalanır.
- Altyazı: `stahlhelm/untertitel/captions.{de_DE,en_US,es_LA,pt_BR}.srt` (iki sürüme de uyar), üreten `kod/srt.py`.

## Diğer açık işler
- Wainwright v2, Balck v2 düzeltmeleri, Bismarck CDM Short (eski görev listesinden).

## 9:16 sürümler (Aralık 2026)
- Kragen filmi 9:16: `kragen/kod/dik.py` (kodu dikeye çevirir) + `dik_ek.py` + `dik_kamera.json` (sahne başına kamera). Altyazı videoya gömülmez, İngilizce SRT ayrı verilir (`kragen/untertitel/captions.en_US.srt`). Ses 16:9 filmden aynen kopyalanır.
- Hafta 1 9:16: `tagfuertag/kod/v2/dik_w1.py ZIEL` 16:9 kodundan dikey kod üretir (haritalar yüksek tuval, görüntü ve kartlar üstte, yer altta: OY kayması). Klipler yüklenen 720p filmden eşleştirildi (`dik_klips/`): 26 klip UFA 470/471/472 ve War in Europe'tan, 10 klip ve 6 fotoğraf filmin kendisinden.
- Bellek: render sürerken yanında en fazla bir ağır iş çalıştır (15 GB, aksi halde parçalar ölüyor).

## Sinematik harita filmi
- `kino1939/`: "September 1939", 30 sn deneme (uzaydan Polonya'ya, cephe, bölünme). Tamamen kodla, ayrıntılar `kino1939/NOTLAR.md`. Geri bildirim bekleniyor.

## Siyah Panzer üniforması (film v3, Boran'ın görmesi bekleniyor)
Klasör: `chronik/panzeruniform/`. Senaryo `SENARYO_v5.md`, 5:29, 1920x1080, 95 sahne, başlık kartı yok. Kod `kod/kurgu/` (ses.py, gorsel.py, yama.py, sahneler.py, lauf.sh, ton.py, srt.py), ses ölçüleri `SES_SEVIYELERI.md`, altyazılar `untertitel/`.
- v2: kurukafa Boran'ın gönderdiği gerçek "Danziger" rozet fotoğrafından (elle çizim reddedildi). Fotoğrafın kaynağı ve hakkı belli değil: rozet kesiti ve yeni kapaklar DEPOYA KONMAZ (depo herkese açık), yüklemeden önce kaynağı sorulacak.
- Aynı fotoğrafta süren sahneler (`'g'`) `kurgu.py` içindeki `Yol` ile tek kesintisiz kamera; geçişler `DUR` tablosunda (duman, ışık, netlik, gölge, hızlı kayma, silah parlaması).
- v3: yakadaki iki kurukafa gerçek çiftteki gibi (aynı kalıp, ayna gibi zıt eğik: bizde sol yaka `rozet_r`, sağ yaka `rozet_l`; Boran onayladı). Yazılar `plan()` ile sahneden bağımsız, her biri yaklaşık 1,5 sn okunur; "GEHEIM" kaldırıldı.
- `F6_zeitlupe.mp4`: F6 klibinin ilk 4,5 saniyesi ffmpeg minterpolate ile 90 kareye çıkarıldı.
- Sırada: Boran'ın onayı, sonra `metadata.md` yükleme paketi. Portre CC BY-SA: açıklamada kaynak yazılacak; 11 ve 12 numaralı fotoğrafların hakları kontrol edilecek.

## Panzer filmi: yükleme paketi ve dublajlar
- Film v3 onaylı, ana kapak 2 (Totenkopf; EN, ES, PT sürümleri `SPRACHE=en|es|pt`) ve B başlığı (Schwarz und Totenkopf). Paket: `panzeruniform/metadata.md`. Kurukafa fotoğrafının kaynağı ve LOC 1s49855 / 3c36088 hak notu açık.
- Dublaj EN, ES (Latin Amerika), PT (Brezilya): `metadata_dublaj.md`, altyazılar `untertitel/dublaj.*.srt`, metin `kod/ses/{en,es,pt}.txt`, ham ses `musik/stimme_jon_{en,es,pt}.mp3` (Jon, eleven_v4, birer üretim, toplam 7.358 kredi).
- Yöntem: `kod/ses/wl.py` (kelime zamanı) → `kod/ses/dublaj.py DIL` (cümleler Almanca cümlenin saniyesine oturur, atempo ile, kayma yok; rubberband robotik yapıyor, YASAK) → `STIMME=... kod/kurgu/ton.py` (müzik, ortam, efekt içinde, 5:29, -14 LUFS). Çeviri satırları Almanca satırdan uzun yazılmaz.
- 9:16 sürüm teslim edildi (25.12.2026): `KG=... KOD=dik.py CRF=22 MAXR=9M bash kod/kurgu/lauf.sh KLASÖR 0 8219 4`, 20 dk. Facebook kapağı, story, topluluk görseli: `FORM=dik|story|post kod/kapak/kapak_panzer.py`. Boran videoları paylaştı (25.12.2026). Sıradaki konu: `IDEEN.md` son bölüm, Boran seçecek.

## Narben (Mensur, CDM 16:9, 5:42): film v5 (27.12.2026; v4 + bölünen "Wunden" düzeltildi, dublajlar v2), yükleme paketi verildi
Klasör `chronik/narben/`. Metin `script_{de,en,es,pt,tr}.txt`, yükleme paketi `metadata.md`, kaynaklar `recherche.md`.
- Üretim sırası (`kod/film/`, `NB`=çalışma klasörü): `stimme.py` → `bilder.py` (fotoğraf + derinlik), `farbe_hand.py` (12 ve 13'ün elle maskeli renkleri) → `hoch.py UP` (küçük film parçaları 1080p) → `ruhig.py` (tekrar kareleri atar, hareketi eşitler, sarsıntıyı yumuşatır) → `film.py r KLASÖR` (79 sahne) → `ton.py`.
- **v4 (geçerli olan): `kod/film4/`**. `motor.py` katmanlı gerçek 3D, eğik kitap sayfası ve altı film geçişi (t derinliğe dalış, q netlik, s duman, l ışık, k gölge, p içine süzülme); `film.py` 74 sahne, aynı görsel iki kez geçemez ve aynı geçiş art arda gelemez (assert); `neue_bilder.py` 1886 ve 1880 kitaplarının levhaları (archive.org jp2: heidelbergerstud00mays, trampabroadillus00twaiuoft; sayfalar `NB/buch/j`); `ruhig.py` film parçaları -> `NB/glatt4`. Sıra: `neue_bilder.py` → `ruhig.py` → `film.py r NB/r4`. `kod/film/film.py` ortak yardımcılar için durur. Ses miksi `ton.py` artık v4 sahnelerini okur.
- v3 neden olmadı (Boran): 18 fotoğraf 2 ya da 3 kez geçti, 3D hareket görünmeyecek kadar azaltılmıştı, her yerde aynı düz geçiş vardı.
- Müzik: `chronik/stahlhelm/musik/stahlhelm_musik.mp3`, ilk saniyeden; konuşma altında 17 LU aşağıda.
- Dublaj EN, ES, PT: `kod/ses/zeilen.txt` (DE|EN|ES|PT), `wl.py`, `dublaj.py DIL`; Jon, eleven_v4, birer üretim, toplam 7.588 kredi.
- Boran'ın kuralları: R sahnesi yok, çizgi/beyazlatma yok, sağa sola oynayan kamera yok, toz yalnız girişte, sonda takip ve beğeni cümlesi, Röhm fotoğraflarında kol bandı kadraj dışında.
- Fotoğraflar, kapak ve film kareleri depoya KONMAZ (hakları belli değil: kapak portresi, 20, 22 ile 26).
- Ders: ayrı kare sayısını filmde ölç (480 px, fark < .35 x çevre = tekrar kare); arka planda `pgrep -f` ile bekleyen döngü kendini bulur, kullanma.
- Sırada: Boran'ın notları, sonra Balkenkreuz (`balkenkreuz/KURGU_TASLAK.md`) ve portre serisi (`portraets/STIL_PLAN.md`).

## Otto Carius (CDM, 9:16, 1:47): foto filmi, 4 dil (29.12.2026)
Senaryo `portraets/CARIUS_SENARYO.md` (v3), kullanılan fotoğraflar ve hak durumu `portraets/CARIUS_FOTOS.md`, kod `portraets/kod/kino/` (sahneler `f1.py` ile `f4.py`, zaman çizelgesi `ablauf.py`, ses `ton.py`) ve `portraets/kod/foto/` (fotoğraf hazırlama).
- Boran'ın isteği: yalnız gerçek fotoğraflar, 2.5D, film gibi, sinematik geçişler. **Bilgisayar yapımı insan ya da tank modeli YOK** ("manken gibi kötü durmuşlar"). Eski CG modülleri (`mensch, tiger, wald3d, s01, s02, s04, s09`) kullanılmaz.
- Akış: fotoğraf → `gross.py` (büyütme) → `ab.py` (renk) → elle çizilen ya da SAM maskeleri (`plan.py`) → LaMa ile arka plan tamamlama → derinlik → `bau.py NAME` (`.npz` katmanlar) → `kino/foto.py` gerçek 3D kamera. Film: `kino/voll.sh de 0 3210 4` (dil, ilk kare, son kare, işlem sayısı), birleştirme `kino/fertig.sh`.
- Yüzler: büyütme ağı düşük çözünürlüklü yüzü "çizim" gibi yapar. `esr` .3 ile .5 arası ve `natur=[(x,y,rx,ry)]` ile yüzler orijinalden alınır. Kötü yüzler siluet ya da netlik dışı gösterilir.
- Fotoğraf kenarı: siyah çerçeve çizgisi `rahmen=`, toz ve saç `fleck=`, eksik kenar `ext=` ile giderilir. Teslimden önce her sahneden bir kare tam boyda incelenir; küçük panoda bu kusurlar görünmüyor.
- **Makine yeniden başlarsa `/dev/shm` tamamen silinir** (29.12.2026'da oldu; katmanlar ve bitmiş parçalar gitti). `foto/sicher.sh` biten her dosyayı scratchpad altındaki `cf/foto_stand/` klasörüne kopyalar; iş bitene kadar arka planda çalışmalı.
- Hız: işlemcide AMX var. `gross2.py` (PyTorch, aynı ağırlıklar) `gross.py`'den 7 kat hızlı; derinlik ve kesme ağları `ovnetz.py` (OpenVINO) ile 3 ile 5 kat hızlı. Çıktılar eskisiyle karşılaştırıldı, aynı.
- Çok küçük kaynaklar (sovyet IS-2, 340 px) yalnız dürbün içinden gösterilir; yakın planda insanlar heykel gibi duruyor. `kopie=` fotoğrafın bir parçasını ölçekleyip başka yere koyar (ormanda ikinci askerin ışıkta kaybolan miğferi).
- Zamanlama: `kino/zeit.py` sesin saniyesini sahne zamanına çevirir (`W(T)`), geri dönüşü `U(t)`. Yeni ses gelirse yalnız `K` listesindeki kelime saniyeleri değişir, sahneler aynı kalır. İlk 18,4 saniye doğrudan gerçek zamanda (`f1.py`).
- Ses: `python3 ton.py stimme.wav ziel.wav` (müzik, zemin ve efektler hazır, 17 sn; -14 LUFS). Anlatım -15, müzik ve efektler altında -30 LUFS civarı. Kontrol: bitmiş miks kelime tanımadan geçirilir, metinle karşılaştırılır.
- Dublaj: `ses/dublaj.py en|es|pt` (her cümle Almanca karşılığının saniyesinde başlar, atempo en çok 1,18) ve `ses/dublaj.py de` (Almanca SRT ile Almanca videoya senkron İngilizce SRT). **Boran'ın kuralı (29.12.2026): tek video çıkar, ekrandaki yazılar Almanca kalır; EN, ES ve PT için ayrı video YAPILMAZ, yalnız ses dosyası (.m4a), SRT, başlık ve açıklama verilir.**
- Boran'ın notu "bazı geçişlerde bi gariplik var": sebepler kamera kayarken görülen siyah leke, havada kalan kol, kuyruklu yıldız gibi ışık çizgileri ve cümleden önce değişen sahneydi. Ders: her geçiş ses saniyesinde kare kare şerit olarak incelenir (`kod/foto/streifen.sh`), sonra küçük tam kopyada donma ve sıçrama testi yapılır (`klein.sh`, `sprung.py`).
- Son kusur turunda bulunanlar (render'dan ÖNCE tam boy karelerde aranmalı): fotoğrafın üst kenarı gökyüzünde eğik çizgi gibi görünüyordu (`kod/foto/kombat_fix.py` gökyüzünü yukarı uzatır), tankların alt yarısı yakın zeminin içinde kalıyordu (`F(..., vor=.5)`), kesimde tüfek ucu kaybolmuştu (`angriff_fix.py`), yüzün yarısı renksiz kalmıştı (`innen_fix.py`), burun gölgesi bıyık gibi duruyordu, yakın toz parçacıkları çubuk gibi görünüyordu (`kleinfix.py`, `teilchen(..., nah=1.3)`).
- Aynı turda çıkan üç kusur daha: kesilen tankın gölgesi kayboluyor ve tank kuma yapıştırılmış gibi duruyor (gölge tankın KENDİ katmanına eklenir, yoksa tank ilerleyince geride kalır); kameraya yakın ve gökyüzünden koyu toz tanecikleri leke gibi görünüyor (`teilchen(..., nah=1.1, hell≈1)`); eski fotoğraftaki çizik hareketle baklava şekline dönüşüyor (`kleinfix.py` siler).
- Teslimden önceki son turda bulunanlar: yerin ön bölümü tankın altını düz bir çizgiyle kesiyordu (beş sahnede; `F(vor=.25, ...)` ya da `.4` tankı zeminin önüne alır, ormandaki Tiger'e ayrıca `alt_fix.py` ile yumuşak gölge eklendi); beyaz yazı açık renkli yolun üstünde telefon boyutunda okunmuyordu (yazı gelirken arka plan koyulaşır). Yazılar her zaman 360 piksel genişlikte küçültülmüş karede kontrol edilir, sağ kenar 920 pikseli geçmez.
- Boran (29.12.2026): "daha kontrol etme, artık render et ve bana ver." İlk sürüm (v1) bu yüzden bilinen küçük bir kusurla verildi: 27 ile 30. sn arası, evin önündeki tankın (`haus38`) kesiminde duvardan kalan parçalar taretin sağında köşeli koyu bir alan gibi görünüyor (düzeltme: parçalar tank katmanından silinip arka plana taşınır, sonra yalnız 780, 832 ve 884 yeniden render edilir). Boran beğenmediği yerleri söyleyecek; o görseller ona verilir, kaliteli hallerini gönderir.
- **SONUÇ (29.12.2026): Boran bitmiş filmi izledi, "çok kötü ya. iptal" dedi. Carius foto filmi (2.5D) İPTAL; yayınlanmaz, Boran istemeden devam edilmez, kapak ve paket hazırlanmaz.**
- Düzeltilen sahnenin yalnız kendi parçaları yeniden render edilir: eski parçayı `/dev/shm/kw/alt/` altına taşı, sonra `voll.sh de F0 F1 1` (52'lik parçalar, F0 52'nin katı). `e_A.mp4` ya da `e_C.mp4` varsa önce onlar silinir.

## Sıradaki işler (Narben'den sonra)
- Balkenkreuz uzun videosu: `balkenkreuz/KURGU_TASLAK.md` (senaryo v1 DE + TR, bilgi kontrolü). Boran onayı bekliyor.
- Renkli portre serisi, sinematik 3D, altyazısız, 4 dil: `portraets/STIL_PLAN.md`. İlk örnek Hans Philipp, Narben bitince.

## Balkenkreuz (CDM, 16:9, 5:00, yalnız Almanca): film bitti (30.12.2026), Boran'ın görmesi bekleniyor
Klasör `chronik/balkenkreuz/`: metin `script_de.txt`, `script_tr.txt`, yükleme paketi `metadata.md`, altyazılar `untertitel/` (üreten `kod/film2/srt.py`), kapak kodu `kod/kapak/kapak_farbe.py` (Boran 30.12.2026: siyah beyaz kapağı reddetti; renkli ve net fotoğraf, tank bütün olarak tanınsın, son Balkenkreuz sarı parlak kenar çizgisiyle (Stahlhelm kapağındaki gibi, kol uçları açık); yazı da Stahlhelm düzeni: kutusuz, WARUM / DIESES beyaz, KREUZ? büyük sarı; seçilen: T-34). Dublaj yok (Boran).
- Görüntü `kod/film2/`: `film.py` (ilk 31 sn, geçişler, render), `teil2.py` (kalan sahneler ve çekim listesi `ZWEI`), `panzer2.js` + `render3d.mjs` (3D Panzer II), `platte.py` (boyalı çelik), `ton.py` (ses). Render: `film.py r AUS.mp4 saniye saniye [parça başlangıçları]`; tek parça düzeltmesi için yalnız o parçalar yeniden işlenir.
- Klipler ve fotoğraflar Boran'dan, depoda yok. Aynı görsel tekrarı: yalnız konvoy klibi (0. ve 19. saniye).
- Dersler: 3D çekim yalnız kendi karelerinden okunur (komşu çekimin kamerası sıçrama yapar); gökyüzü önünde ince namlu olan fotoğrafta derinlik hareketi küçük tutulur, yoksa iz kalır; dalgalı maske merkezde sönmeli.

## Stuka Automatik (CDM, 16:9, 14:54, yalnız Almanca): yükleme paketi hazır (31.12.2026)
Klasör `chronik/stuka_automatik/`: `metadata.md`, `untertitel/` (DE Boran'dan, EN burada yazıldı). Videoyu ve üç kapağı Boran başka oturumda yaptı. Eksik olabilecekler: Facebook 9:16 kapak ve YouTube gönderi görseli (Boran isterse, kapak JPG'si gerekir).
