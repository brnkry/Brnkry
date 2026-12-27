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

## Narben (Mensur, CDM 16:9, yaklaşık 5:56): kaba kurgu aşaması
Klasör `chronik/narben/`. Metin `script_de.txt` / `script_tr.txt`, okumalık hali `SENARYO_v2.md`; plan `KURGU_PLANI.md`, sahneler `SAHNE_LISTESI.md`, istenen görseller `GORSEL_PROMPTLARI.md`, kaynaklar `recherche.md`.
- Stil (Boran'ın kararı): canlanan çizim (`kod/a2.py`) ve derinlikli gerçek fotoğraflar (`kod/mpi.py`); B ve C stilleri elendi. Giriş Skorzeny'nin yakın planıyla başlar. Yaralar büyütülmez, yalnızca ışıkla gösterilir.
- Kurgu: `kod/kurgu.py k|t|r` (`NB`, `W`, `AUS`, `FINAL=1`). Süreler tahmini; seslendirmeden sonra `kod/zaman.json` gerçek kelime zamanlarını verir.
- Kapak denemeleri: `kod/kapak/kapak_narben.py` (görseller depoya konmaz). Skorzeny'de kuru kafa ve yaka kadraj dışında.
- Sırada: metin onayı, seslendirme (Boran onayından sonra, tek üretim), renkli fotoğraflar ve R sahneleri, müzik, final 1080p, yükleme paketi.
- Canlanan kapak (örnek): `kod/kapak/kapak_canli.py`; filmin ilk karesi kapağın aynısı, sonra kamera ve yaradaki ışık hareket eder. YouTube'da akış içi oynatma açıksa film baştan oynar; kapalıysa YouTube ilk yarıdan 3 saniyeyi kendisi seçer. Boran 3D fotoğraf görünümünü çok beğendi: vereceği görüntüler de aynı yöntemle (mpi.py) işlenecek. Kaliteli Skorzeny görselini sonra verecek.
- Giriş (Boran'ın kararı): filmin girişinde kapak yazısı YOK. İki deneme `kod/kapak/giris.py`: A = renkli film karesi (Wochenschau 683, F1 kare 56) canlanır, renk çekilir; B = renkli portre, yumuşak geçişle filme. Renkler yer tutucu; Boran 18 ve 19 numaralı kareleri renklendirecek (19 daha geniş kadraj: portre fotoğrafında x 0..905, y 190..699; giris.py'ye bağlanırken buna göre hizalanacak). Yazılı kapak taslakları `kapak_taslak.py`. Film karesinin kapakta kullanım hakkı belirsiz.
- Araştırma: yöntemin adı "hover hook"; vidIQ testinde ilk videoda izlenme süresi payı 53,7'ye 46,3, ikinci test sürüyordu.
- Narben giriş filmi (Aralık 2026): Boran film parçasının baştan sona renkli ve net olmasını istedi. `kod/kapak/enhance.py film` (nomos8k + real_esrgan_x2, yüzü yeniden çizmez), `film_ab.py` (DDColor renkleri), `giris_a.py` (1080p, GERÇEK HIZ, 2,2 sn; Boran ağır çekim istemedi). Yara ışıkla çok belirgin ve baştan sona ışıldar (yalnızca gerçek izin üstünde ışık, iz büyütülmez). Kapak = ilk kare + "WARUM NARBEN?" (`kapak_giris.py`). Fotoğraflara dokunma: renkli ve kaliteli hallerini Boran verecek, yalnızca film/video bizim işimiz.
- Narben giriş 3D (güncel): `spur.py` (yara takibi) → `tiefe.py` (derinlik) → `giris_3d.py CIKTI A|B|K`. A: film parçası 2,2 sn; B: kamera yaraya girer, ışıktan sk_por portresinin aynı yarasından çıkar, 4,88 sn; K: kapak karesi 2560x1440 (`kapakkare.py` 7 kareyi birleştirir). Işık yalnızca gerçek yara çizgilerinde, gölge/kabartı abartılmaz (gerçek kişi). Boran'ın seçimi bekleniyor; portre yerine onun renkli görseli gelecek.
- Narben giriş C (Boran'ın fikri, en güncel): `giris_3d.py CIKTI C`, 5,08 sn. Kıvılcımlı ışık çizgisi filmdeki yarayı çizer, ekranda kalır, portredeki aynı yaraya oturur (yer, boy, açı eşli); portre yaradan dışa doğru açılır, kamera 3D geri çekilir, çizgi söner. Yeni portre gelince `_p` çizgi noktaları yeniden ölçülür.
- Narben giriş D (Boran'ın kararı, GÖRSEL BEKLENİYOR): C'deki çizgi istenmiyor, iki görüntüdeki izler aynı biçimde değil. Boran yaranın aynı göründüğü fotoğrafı bulup kalitesini artıracak. Sonra: (1) yaklaşırken çizgi yok, yaranın KENDİSİ görüntüden alınıp ön plana çıkar (3D, öne gelir) ve giderek daha çok ışıldar; (2) bir anda, HIZLI geçişle yeni görseldeki aynı yaraya geçilir (yer, boy, açı eşli); (3) baş aynı yöne bakmıyorsa yeni görsel derinlikle 3D yapılıp çevrilir; (4) geçişten sonra videonun genelindeki 3D kamera hareketleri (çok beğenildi). Görsel gelmeden render yok.
- Narben giriş D2 reddedildi (yara geçişte değişiyordu, kesilmiş parça ve bulanık arka plan gerçekçi değildi): `giris_3d.py CIKTI D`, 6,32 sn, 158 kare. Boran'ın düzeltmesi: KAFA DÖNMEZ, yüz eğilip bükülmez, geçişten sonra yüz kaymaz; yalnızca ayrılmış YARA parçası döner ve portredeki yaraya oturur; ışıltı portrede yavaş yavaş söner. Portre tek noktadan yavaş geri çekilir. Boran'ın portresi `d3/sk_neu.jpg` (2000x1125) ve `sk_neu_d.png` yalnızca çalışma klasöründe, repoda değil (oturum kapanırsa Boran'dan yeniden istenir).
- Narben giriş E (Boran: "güzel", ama 1. saniyede titreme): `giris_3d.py CIKTI E`, 6,92 sn, 173 kare. Kamera yaranın içine girer, ortam kararır, ışığı yalnızca yara verir; parlayan yara (portre yarasının kendi kabartısı) iki görüntüde birebir aynı kalır, yüz karanlıkta TC=48 çevresinde değişir, sonra yavaş geri çekilme ve ışığın yavaş sönmesi. Kesik parça, bulanık arka plan, yüz dönüşü yok.
- Narben: R sahneleri (üretilecek canlı sahneler) İPTAL, Boran 27.12.2026. Yalnızca gerçek fotoğraf ve film. Boran 20 ile 26 arası yeni fotoğrafları renklendirip verecek; değişecek yerler `SAHNE_LISTESI.md` başında.
- Narben giriş E2 (eski): aynı `giris_3d.py CIKTI E`. Titremenin sebebi eski filmin sarsıntısıydı (yakınlaşınca 4-5 kat büyüyor; çıktı kareleri 18-21'de 62 px sıçrama). Çözüm: ilk karelerde kafa takibi (ECC), sonra yaraya kilit, 17-38. kareler arasında tek temiz film karesine geçiş, tek sürekli kamera hız eğrisi (KC), geçiş 46-60. karelerde yaralar üst üste binince, ışık ve ten rengi eşli (ANG). Ölçüm: `titreme_olc.py VIDEO ILK SON` (karanlık karelerde güvenilmez).
- Narben giriş E3 (eski), 5,60 sn, 140 kare. Boran'ın E2 notları: ağız doğal değil, yara oynuyor, geçiş yavaş. Sıra: `film_echt.py` (gerçek zamanlama: her 6 karede 1 tekrar atılır, eksik kareler akışla; komşu kareler netleştirmeden ÖNCE birleşir) → `spur_echt.py` (yara takibi, dudak ve ten rengi komşudan) → `giris_3d.py KLASOR E`. Yara ışığı baştan sona tek ve sabit (GR), gezen ışık yok, film tarafında da aynı ışık. TC=40, aydınlanma yaklaşık 1 sn. Kontrol: `licht_olc.py` (ışık ile ten farkı, çoğu karede 2 pikselin altında, yaklaşmanın en hızlı anında en çok 8,5).
- Narben giriş E4 (REDDEDİLDİ, kullanma), 7,08 sn, 177 kare. Boran: ağız ile kamera aynı anda oynamasın, kamera sabit kalsın; ikinci yüzün teni birden açılmasın. Çözüm: ilk 1,7 sn kamera SABİT (her kare arka plandan hizalı, `_bg`), adam konuşur; 62. ham karede ağız kapanır, görüntü durur, kamera ancak o zaman yaraya girer; geçiş neredeyse siyahta, yalnızca yara parlar (TC); ikinci yüz yaradan dışa yayılan ışıkla yaklaşık 2,5 sn'de açılır (HF, HR, DU), kamera aynı anda uzaklaşır. Film tozu `sauber` ile temizlenir. AÇIK SORU: girişten önce 2-3 sn başka görüntü (F4, askerlerin önünde) olsun mu?
- **Narben giriş ve kapak (güncel karar, Boran):** Film parçası, geçiş, yaraya yakınlaşma, beyaz ışık ve çizgi YOK (C, D, E1 ile E4 hepsi iptal). Giriş = renkli portre (`sk_neu`), aynı görüntü kapakta da var. `kod/kapak/giris_portre.py PORTRE TIEFE CIKTI [t]`: 5 sn, 1080p; perde, omuz ve baş derinliğe göre ayrı kayar, ışık yüzde yavaşça döner. Yara kırmızıyla öne çıkar (miğfer kapağındaki gibi renk vurgusu): yalnızca yara etinin RENGİ değişir, dokusu fotoğraftan kalır, güç `ROTK=.7` (1.2 ve üstü kalem çizgisi gibi duruyor). Renk 3D'den ÖNCE görsele işlenir, bu yüzden tenle birlikte hareket eder. Kapak: `kapak_portre.py` = videonun ilk karesi + "WARUM NARBEN?".
- Narben devam (27.12.2026): Boran girişi ve kırmızıyı onayladı (tonu sonra ayarlanabilir), uçuşan tozları beğendi. Video açılınca kırmızı 0,9 ile 4,3. sn arasında yavaşça söner, gerçek iz kalır. Kapakta yazı büyütüldü, araya az boşluk kondu, sağ alttan gelen kırmızı ok var (`Kapak_Portre`, Boran'ın SEÇTİĞİ kapak; yazıdan çıkan ok denemelerini `kapak_ok.py` beğenmedi). `kapak/maus_vorschau.py` = fareyle üstüne gelme denemesi. Filmdeki uzun giriş: `NG=178 giris_portre.py` -> `Giris_Film.mp4`.
- Narben fotoğrafları: Boran'ın 16 renkli görseli geldi; `kod/tiefe_foto.py` bunları `d3/<ad>_c.jpg` ve derinliğe çevirir; kurgu `FARBE=1 FINAL=1` ile onları kullanır (kendi renkleriyle, soldurmadan). Hâlâ siyah beyaz: hirsch, vor (eski çizimler), roehm, rh33, schul. Kurgu artık 82 çekim, Burda dahil. Seslendirme HENÜZ YOK (yaklaşık 5.600 kredi, Boran'ın onayı gerekir). Yayından önce fotoğraf 20, 22 ile 26 arası ve portrenin hak durumu kontrol edilecek.

## Sıradaki işler (Narben'den sonra)
- Balkenkreuz uzun videosu: `balkenkreuz/KURGU_TASLAK.md` (senaryo v1 DE + TR, bilgi kontrolü). Boran onayı bekliyor.
- Renkli portre serisi, sinematik 3D, altyazısız, 4 dil: `portraets/STIL_PLAN.md`. İlk örnek Hans Philipp, Narben bitince.
