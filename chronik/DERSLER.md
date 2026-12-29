# Chronik der Macht: Boran'ın düzeltmelerinden kalıcı kurallar

Her yeni video (Shorts veya uzun) başlamadan önce bu dosyayı oku.

## Senkron (en önemli)
- Yazı, ses o kelimeyi söylediği anda gelir. Erken ya da geç gelmez.
- Sahne, önceki cümle bitmeden değişmez: her sahne kendi cümlesinin ilk kelimesine bağlanır (0,15 sn önce).
- Her yazı ekranda en az ~1,5 sn kalır; kalamıyorsa yazı cümlenin başında gelir ya da sonraki sahne biraz bekler.
- Animasyonlar bittikten sonra sahne ~1 sn daha ekranda kalır, hemen geçmez.
- Kelime eşleştirmesi: `werkzeuge/align_ps.py` (pocketsphinx, akustik modelle zorlamalı hizalama). align3.py duraklamalardan cümleyi yanlış bölebiliyor ve 0,5 sn kayıyor (Yamamoto'da "warned", "oil"). Kulakla/enerjiyle elle düzeltme de güvenilir değil; hizalayıcıya güven, sonra kritik kelimeleri önizlemede kontrol et. Almanca için pocketsphinx Almanca modeli gerekir; yoksa align3 + kelime kelime kontrol.
- Ses parça parça gelirse birleştirince cümle araları kısaltılır ama cümleler birbirine yapışmaz (~0,4 sn).

- Almanca hizalama: `werkzeuge/align_de.py` (pocketsphinx + CMU VoxForge Almanca modeli, SourceForge'dan indirilir). Sözlükte olmayan kelimeler sayılarla/parçalarla açılır veya fonem olarak eklenir. `free` argümanı kaydın senaryoya uyduğunu da kontrol eder.

## Yerleşim
- Yazılar birbirinin, okların ve harita etiketlerinin üstüne binmez. Tarih/yıl yazıları rotanın ve şehir etiketinin olmadığı yere konur.
- Hiçbir yazı ekranın dışına taşmaz (sol kenardaki etiketler sağa açılır).
- Harita kadrajı: okun gittiği yer ekranda olmalı (ör. Helsinki → Wien).
- Rota bitince varış noktasında bir nokta/işaret kalır, boşluk kalmaz.
- Önce söylenen önce görünür (ör. "1949" sonra "SCHWEDEN").
- Bölüm kartları ekranın en üstünde, ~3 sn kalır, kendiliğinden kaybolur. Seslendirmeye sessizlik eklenmez.

## Fotoğraflar
- Aynı fotoğraf iki kez kullanılmaz. Fotoğraf yetmezse fotoğrafsız animasyon (belge, damga, sayaç, çizim, zaman çizgisi).
- Her fotoğraf hareket eder (sabit durmaz); kare fotoğraflar hafif yakınlaştırılıp kaydırılır. Zoom titremez.
- Kişinin kafası kesilmez; gerekirse kadraj aşağı kaydırılır.
- Grup fotoğrafında anlatılan kişi okla gösterilir (ok yazıların üstüne gelmez, yanına kısa isim).
- Nazi sembolleri küçük blur.

## Animasyon dili
- Her şey haritayla anlatılmaz; farklı animasyonlar (Mannerheim-Kreuz çizimi gibi çizim animasyonları Boran'ın favorisi).
- Logo fontu (Anton) kullanılır ama logo birebir kopyalanmaz: video içinde sarı kutu + kırmızı çizgi yok, vurgu kelimesi sarı yazı.
- Dikey fotoğraf: tamamı net ortada, kenarlar bulanık kopya. Çapraz/zig-zag hareket yok.
- Shorts'ta fotoğraflar her zaman tam ekran 9:16 (ekranı kaplar). Bulanık arka planlı geniş bant sadece uzun videolarda; Shorts'ta Boran istemedikçe yok.
- İşaret halkaları (harf, yüz) nesneyi tamamen ve rahatça içine alır; kenardan taşma olmaz.
- Ekranı karartıp dar yarık bırakma gibi anlaşılmayan efektler yok; anlatımı ok, yazı, çizim ile yap.
- Bir animasyon, ait olduğu cümle boyunca sürer; cümlenin son kelimesinde başlayıp hemen geçmez (ör. batan gemi ikonları "verlor" ile başlar).
- Ok uçları tam çizilir.
- Ses efektleri bol: her ok, rota, damga, sayaç, geçiş kendi sesini alır.

## Ses ve müzik
- Arka plan müziği hiç düşmez, sonu sönen parçalar kesilip döngüyle birleştirilir.
- Kanal logo animasyonu son cümleyle ("abonniert Chronik der Macht...") birlikte başlar, ayrı en sona eklenmez.
- Kapanışta "Wir sehen uns" yok.

## Altyazı ve ekran metni (Manstein'dan itibaren)
- Shorts'ta altyazı var: İngilizce kanaldaki gibi Oswald 600, 64 px, söylenen kelime sarı, y≈1520.
- Altyazı olduğu için ekrana altyazıyı tekrar eden başlık konmaz. Sahne başına en fazla bir-iki önemli kelime, mümkünse görselin içine yazılır (harita kâğıdı, gökyüzü, kapı, kumaş, perde).
- Altyazıda ß büyük harfte ẞ olarak kalır (Oswald'da var), sıra sayıları ("20.") ifadeyi bölmez.
- Render öncesi `kod/uicheck.py` ile her 0,2 sn'de metin katmanının sağ butonlara, üst bara ve alt başlık alanına girmediği ölçülür.
- Görsel içine yazı: kafa, el ve rozetlerden uzak, yüzeyin eğimini takip eden quad (üniforma göğsü, şapka yanı, omuz, kapı, tepe yamacı, panel).
- Haber filmindeki filigran (arşiv logosu) kadraja girmez; kırpma o bölgeden uzak tutulur.

## Metinler
- İsimler tam yazılır (Heinrich Lehmann-Willenbrock gibi).
- Kanal açıklaması/etiketleri kanaldaki tüm içeriği kapsar, sadece birkaç asker türüyle sınırlanmaz.
- Uzun tire yok. Övgü yok.

## Render öncesi kontrol (zorunlu)
- Render'dan ÖNCE her sahnenin önizlemesi alınır ve şunlar tek tek kontrol edilir: üst üste binen yazı (bölüm kartı ile tarih satırı dahil), ekran dışına taşan yazı, UI alanları (9:16), bulanıklaştırma yerleri.
- Özellikle sahne geçişleri ve bölüm başları için ayrıca kare alınır (kart görünürken + kart kaybolurken).
- Hata render bittikten sonra bulunursa bu bir süreç hatasıdır: önce önizleme, sonra render.

## Kapak ve story (Manstein'dan)
- Kapakta bütün yazılar ve logo y 330..1450 bandında; isim en büyük satır, ortanın biraz altında (y ≈ 1100..1300). Üst 330 ve alt 470 piksel telefonda kesiliyor.
- Kapakta kahramanlaştırma yok: zafer ve övgü yazısı konmaz; olgu (mahkeme, ceza) veya sorgulayan cümle kullanılır.
- Story kartında arka plan durmaz ve bulanıklaşmaz: kesitin son çekimi (Manstein'da Stuka'lar) kartın arkasında karartılmış olarak oynamaya devam eder. Bir sonraki sahneye geçilmez.
- Story çağrısı: "Schnell ins Profil und ansehen!" ("Jetzt ansehen" değil). Düzeltme istenince yalnız istenen değişir, gerisi aynı kalır.

## Knispel yeniden çekimi (Ekim 2026) dersleri
- El yazısı kelimeler (ör. "unbequem", "ausgeschmückt?", üstü çizilen "Ritterkreuz") için Caveat yazı tipi: Boran bunu beğendi, el yazısı gereken her yerde kullan.
- Yazıyı nesnenin üstüne yaz: tank yazısı taretin kavisine kazınır (metal uçla çizik), plaka yazısı plakanın açısına boyanır, miğfer yazısı miğferin ovaline oturur. Düz başlık yerine bunu tercih et ama yazı yüzü kapatmayacak kadar küçük kalsın.
- Animasyonun arkasındaki film hafif bulanık olur, izlenebilir kalır; ağır çekim yok, film normal hızda akar. Film biterse sahne biraz daha erken başlatılır, kare donmaz.
- Ekran kayıtlarında durdurulan yerler ve tekrarlanan kareler çıkarılır (kare farkı ile tespit), video pürüzsüz akar.
- Bir video ya da fotoğraf bir kez kullanılır; aynı videonun farklı kesitleri bile ayrı sahnelerde tekrar edilmez, uzun kaynak videodan yeni kesit bulunur.
- Sondaki "Kanntet ihr diese Geschichte? Schreibt es in die Kommentare!" kutusu küçük ve hareketli: balon sallanır, soru işareti zıplar, yazılar soldan sağa açılır.
- Yanlış kişi gösterilmez: grup fotoğrafında kadraj anlatılan kişiye ortalanır; başka birinin fotoğrafı (ör. SS subayı) kahramanmış gibi kullanılmaz.
- Documentary_Show.mp3 2,27 sn sessizlikle başlar: müzik her zaman 2,27 sn'den kesilir, video başlar başlamaz duyulur. Sonda müzik son 2,5 sn'de azalarak biter.
- Videoların başında siyahtan açılma (fade-in) yok: video ilk karede doğrudan görüntüyle başlar (kaydırırken siyah ekran görünmesin).
- Story'nin arka plan filmi, kartın süresinden uzun bir kesitten alınır; sonda video donmaz.
- Kapakta kanalda daha önce kullanılmış fotoğraf kullanılmaz (aynı kişinin uzun videosu dahil).
- Küçük bir düzeltmede bütün videoyu yeniden render etme: sadece etkilenen saniyeleri render edip parçaları birleştir.

## Unternehmen Greif (Ekim 2026) dersleri
- Boran yan duran kırmızı dikdörtgenli damga yazılardan (stamp) sıkıldı: artık kullanılmaz. Vurgu yazıları düz durur ve sahneye göre değişir (alt çizgi akan başlık, üstü çizilip elle düzeltilen kelime, zıplayan soru işareti, iki ince çizgi arasında karar yazısı).
- Boran'ın çok beğendiği efekt: "GEKAPPT" yazısı, önce ince kırmızı bir çizgi kelimenin ortasından geçer, sonra üst yarı kayıp kelime ikiye bölünür (`sliced` fonksiyonu, chronik/greif/kod/_gscenes.py). Kesme, kopma, bölünme anlatılan yerlerde tekrar kullan.
- Kâğıtlar, defterler, mahkeme kâğıtları düz durur (eğik koyma).
- Grafik efekt scripte uymalı: "Passwort" için giriş kutusu fazla süslü ve uyumsuz bulundu; sade başlık tercih edilir.
- Boran'ın verdiği bir görselin renklendirilmiş hali varsa siyah beyaz film yerine o kullanılır. Drive'daki bütün görseller bir şekilde kullanılır.
- Bir çizim (üstünü çizme vb.) bittikten sonra geçişten önce en az yarım saniye görünür kalır; işaret oku da nesneyle birlikte kısa bir süre ekranda kalır.
- Haritalar kontrol noktalarıyla (bilinen şehirlerin koordinatları) doğrulanır ve kadraj anlatılan bölgeye daraltılır.

## Başlık ve kapak (Ekim 2026)
- Başlık kısa: yaklaşık 40-45 karakter (mobil akışta sonrası kesiliyor). İsim, sayı veya tarih içersin.
- Başlık ile kapak yazısı aynı şeyi söylemez: kapak bir vaat, başlık başka bir merak açar.

## Otto Kretschmer (Ekim 2026) dersleri
- Bulanıklaştırma sadece gamalı haçın üstüne, küçük ve tam yerinde: kartalın tamamı, nişanın tamamı, kasket bulanıklaştırılmaz. Her nokta yakın çekimde kontrol edilir; filmde haç merkezi kare kare takip edilir.
- Ekranda büyük yazıyla söylenen cümle (hook, ünvan cümlesi) altyazıda tekrar görünmez; o aralıkta başlayan altyazı ifadeleri gizlenir.
- Her sahneye büyük yazı konmaz: görüntünün öne çıkacağı yerlerde yazı yok. Yazı yüzü veya başı kapatmaz; yer seçerken görsel kontrol edilir.
- Yazı stillerini değiştir: el yazısı (Caveat), italik Anton, zıplayan sayaç, kayan italik sayaç, nesneyi gösteren oklar. Hep aynı yer ve aynı tarz sıkıcı.
- İsimler mümkünse yüzeye yazılır (gemi adı geminin önündeki denize perspektifle, denizaltı adı denize).
- Animasyonun arkasındaki blur film sahneden kısa olursa donar: her animasyon sahnesine kendi uzunluğunda ayrı klip. Render öncesi tüm sahneler için süre kontrolü (FV ve BG).
- Haritalar: kaynakta göller yok; gerekli göl (ör. Ontario) elle çizilir, anlatılan ülke renkle vurgulanır, noktalar bilinen şehirlerle doğrulanır.
- Geçiş sesleri eskisinin yarısı seviyede.
- Tarih aralığı "1912 - 1998" (normal tire, uzun tire değil), italik.
- Story: giriş kesiti bir kelimenin ortasında kesilmez; kesim kelimenin bittiği sessizliğe konur (ses enerjisiyle kontrol). Müzik kesintisiz devam eder, sesin altından yükselir ve sonda yavaşça azalarak biter.

## Stil A (referans a.mov) dersleri, Egon Mayer (Kasım 2026)
- Tek masa: bütün fotoğraflar aynı masada durur, kamera sağa, sola, yukarı ve aşağı kayarak bir gruptan ötekine gider. "Başka ekrana geçiyor" hissi olmamalı. Her geçişte kameraya yakın, büyük ve bulanık bir kart ters yönde geçer (Laconia testindeki 15. saniye).
- Animasyonlar yavaş olmalı: kart girişi ~1,15 sn, kamera kayması ~1,3 sn.
- Kartlar piksel altı hassasiyetle yerleştirilir (afin kaydırma). Tam sayı piksele yuvarlamak yavaş kaymada titreme yapar.
- Tüm yazılar ortada (x=540). Sığmazsa küçülür, sola çekilmez. Genişlik ≤700 px olunca sağ kenar ≤900'de kalır (like butonu). Uzun sarı satırlarda sayı üstte, sarı satırlar altta, alt sınır 1530.
- Ekrana gelen ana fotoğraf ve videolar tekrar etmez. Arka plandaki koyu foto yığınında tekrar sorun değil.
- Gun camera kliplerinde pilot isim kartları ve kararan kareler parlaklık testiyle ayıklanır. Siyah bant, zaman kodu ve filigran kırpılır.
- Geçiş = kamera masada kayar (sağ, sol, yukarı, aşağı) ve bir sonraki grubun fotoğrafları bu kaymayla BİRLİKTE gelir: kameranın gittiği yönden, büyük ve dönerek, arka arkaya savrulup yerine oturur (a.mov 16. sn). Fotoğraflar önceden masada hazır durmaz; uzaktan uçan tek bir bulanık kart da değildir.
- Arka plandaki foto yığını tek tek hareket eden kartlardan oluşur. Ana fotoğraflardan sönük ama görünür, mavi tonlu. Boş gökyüzü kareleri kullanılmaz.
- Fotoğraflar büyük olur (ekranın çoğu), alt kısım yazıya kalır. Beyaz kenarlar ince.

## Senaryo dili
- Her cümleye yıl ya da tarih verilmez, akışı bozuyor (Boran). Başta bir zaman çapası yeter ("Im Sommer 1942"); sonrası "im März", "wenig später", "Wochen später" gibi ifadelerle akar. Yıl sadece hikâye için gerçekten önemliyse verilir.
- CDM anlatım tarzı (Boran: "Claude videosu olduğu belli olmasın"):
  - Kanca: paradoks içeren tek, uzun, düz bir cümle; soru sorulmaz. Sonra "Sein Name war…" ya da "Der Plan hieß…".
  - Gövde: kronolojik, somut isim, sayı ve yerlerle. Cümleler "und", "doch", "denn" ile bağlanır.
  - Bitiş: sessiz, olgusal bir kapanış ("Offiziell hieß es…", "zwischen Gefallenen, deren Namen kaum noch jemand kennt").
  - Yasak: retorik sorular ("Worum ging es?"), "drehte den Spieß um" gibi kalıplar, süslü dramatizasyon, "Was steckt dahinter" tarzı YouTube klişeleri (Ein-Foto serisinin sabit açılışı hariç).

## Stil A, tam ekran film versiyonu (Bismarck, Kasım 2026)
- Her sahne ekranı dolduran bir film; aslında masadaki büyük bir baskı. Yeni cümlede kamera geri çekilir (baskı masada görünür, etrafında hareketli mavi tonlu yığın), bir sonraki gruba kayar; sıradaki film-baskı hareket yönünden büyük ve dönerek gelir, kamera ona zoom yapar (`chronik/bismarck/kod/bm.py`).
- Yazılar, ek baskılar ve dekupe portre film-baskının üzerinde durur, onunla birlikte hareket eder.
- 1080p yatay kaynaktan 9:16 kesit yaklaşık 608 px genişlik demek; 4K kaynaklar ve 1080p kaynaklar tam ekran için kullanılır, 480p/360p klipler (Pathé, AP) sadece masadaki küçük baskı olur.
- Kanal filigranları: kırpma merkezini filigranın dışına kaydır (01'de "@Archives_Reloaded" ortadaydı, kesit sağa alındı); yazılı başlık/harita kartı olan saniyeleri atla.
- Klip sesi: önce spektral düzlüğe bak (müzik tonal, düzlük ~0.05; deniz/rüzgar/top sesi gürültü gibi, 0.4 ve üstü). 00 ve 02'nin sesi görüntüyle senkron savaş sesiydi, sahnelerinin altına kondu; 01 ve 12 müzik, 07 ve 08 anlatım: kullanılmaz. Pocketsphinx ile "konuşma var mı" testi müziği ayırt etmez.
- Boran (v2): geçişte kamera çok uzaklaşmasın, "aynı yerdeymiş gibi" olsun. Filmler masada yan yana (aralık ~120 px), kamera sadece hafif geri çekilir (zoom 0.80) ve sağa/sola/yukarı/aşağı kayar. Çok derin zoom out ve her sahnede ileri-geri zoom sıkıcı ve garip.
- Yazı sahne değişmeden önce bitmeli: geçiş cümlenin başında başlar (PRE 0.1 s); sayaçta "überlebten drei" gibi sırada küçük satırı önce ("ÜBERLEBENDE"), sayıyı kelimesinde yaz.
- Bir cümlede ikinci baskı geliyorsa (KGV ve Rodney) sahneyi bir sonraki cümleye kadar uzat, baskı gelir gelmez geçiş yapılmasın.
- Kapak: 16:9 kaynaktan 9:16 kesit bulanık kalıyor; kareyi tam genişlikte keskin bir baskı olarak koy, arkası aynı karenin bulanık hali.
- Boran (v3): videonun sonunda kararma yok, video direkt biter. Klip sesleri seslendirmenin önüne geçmesin: düşük kazanç (0.38) ve sesle güçlü sidechain (eşik 0.05, oran 3). Kapakta görsel tam ekran istendi (baskı yerine).
- Donma kontrolü: finish() gren eklediği için ffmpeg freezedetect donmayı kaçırır. Her sahne için "gereken süre (sahne + geçiş) <= klip süresi" hesabını yap; story'nin arka plan filmi de kesimden sonra 5 sn daha akmalı (Bismarck story 7. saniyede donmuştu).
- Boran (Bismarck v4): tam ekran film denemesi tutmadı; geçişler "saçma" bulundu. Ana yöntem Egon Mayer v6'nın birebir aynısı (tek masa, gruplar kamera hareketiyle dağılarak gelir); ön plandaki baskılarda fotoğraf yerine film oynar (`chronik/bismarck/kod/bm2.py`). Hook: mavi tonlu film tam ekran, kelimeler sesle gelir; isimde konunun baskıları düşer (Bismarck'ta uçak fotoğrafı istenmedi).

## Uzun filmler, izleyiciyi tutma ve ses (Panzer üniforması, Aralık 2026)
- Ekranda başlık ve bölüm kartı yok (Boran: "sanırım yavaşlatıyor"). Bölüm geçişi görüntü ve hafif bir sesle anlaşılır.
- İlk 45 saniyede kitap ya da uzun belge yok; vaat en başta verilir, kaynak tek cümlede geçilir. "Nasıl okunur" bölümleri uzun olabilir, orada izleyici kaçmıyor.
- Yazı belge metninin üstüne bindirilmez; işaretli satır yeter. Siyah kumaş vurguda griye açılmaz.
- Nişan ve yama tahminle çizilmez: ölçü basılı levhadan (TM-E 30-451, Tafel XX/XXI) ya da gerçek parçadan alınır (`panzeruniform/kod/kurgu/yama.py`).
- Ses seviyeleri `panzeruniform/SES_SEVIYELERI.md` tablosuna göre ölçülerek ayarlanır, kulakla değil.
- Teslimden önce yalnız donuk ve siyah kare değil, tek karelik SIÇRAMA da ölçülür (komşu karelere göre fark tepesi) ve her geçiş panoda gözle görülür. Aynı fotoğrafta süren sahnede kamera, derinlik kayması, parlaklık ve vurgu kesintisiz olmalı.
- Arşiv klibinin kendi iç kesmesi ölçülür (Narben v4, 39. sahnede render sonrası yakalandı); klip geçişin sonuna kadar o kesmeye varmamalı (`son=` sınırı). 25 karenin altına düşen ağır çekim ara karelerle doldurulur.
- Boran düz geçiş istemiyor: duman, ışık, netlik kayması, içine süzülme gibi film geçişleri, art arda aynısı gelmeden. AI gibi duran masa görseli yerine gerçek belge.
- Aynı görsel bir filmde iki kez geçmez (Boran, Narben v3). Dosya adı değil görüntünün kendisi karşılaştırılır: aynı levha iki ayrı adla durabilir. Eksik kalırsa önce dönemin kitaplarındaki gravürler (archive.org) aranır.
- "Sağa sola oynamasın" demek 3D'yi kapatmak değildir: tek yönde, sakin ama açıkça görülen derinlik hareketi ister. Yeni film için yeni basit motor yazma, `narben/kod/film4/motor.py` kullan.
- Sese sessizlik eklenince kelime ortasından bölünebilir (Narben v4, 57. sn: "Wun...n"). Whisper cümle başını yarım saniye erken verebilir. Kesim yalnız -70 dB altındaki gerçek boşlukta yapılır; her ses teslimden önce `narben/kod/ses/tarama.py` (tek başına kalan heceler, boşluklar) ve `hoer.py` (baştan sona yazıya dökme) ile kontrol edilir, dublajlar dahil.
- Kaldırılan cümlelerden kalan hece kırıntıları seste aranır; cümleler arası boşluk en çok 1 saniye.
- Nişanı elle çizme: gerçek fotoğrafı büyüt, kes, çizgilerin tam ortasına iki yakada eşit boyda koy.
- Ekran yazısı sahnenin son kelimesine bağlanınca okunmadan kayboluyor (Panzer v2, 23. sn). Render'dan önce her yazının okunur süresi ölçülür, en az yaklaşık 1,5 sn olmalı.
- Dublajda ses hızlandırma: ffmpeg `rubberband` sesi robotikleştirir, kullanılmaz. `atempo` (WSOLA) kullanılır; her cümle Almanca cümlenin tam saniyesinde başlar, kayma kabul edilmez (Boran, Panzer filmi).
- Başlıkta, açıklamada, etiketlerde ve gönderilerde "SS" geçmez; başlık kısa olur (yaklaşık 55 işaret).

## İzleyici tutma: Kragen ve Stahlhelm istatistiklerinden (25 Aralık 2026)
- Kayıp ilk 1:20'de oluyor, sonrası neredeyse düz. Kragen'de düşüş girişin uzun cümlelerinde ve 0:48 ile 1:36 arasındaki iki kitap (yayınevi, yazar, yer) bölümünde. Kural: ilk 30 saniyede cevabın ilk parçası verilir; kaynak, yayınevi, yazar bilgisi en erken 2. dakikadan sonra gelir.
- Görüntülemelerin çoğu ana sayfadan, büyük kısmı küçük resim tıklaması olmadan geliyor (muhtemelen ana sayfada kendiliğinden, sessiz oynatma). İlk 3 saniye sessizken de anlaşılmalı: yüz, parlayan parça, en çok üç kelimelik bir yazı.
- (Tahmin, henüz sınanmadı) Uzunluk hedefi 5 ila 7 dakika. Önerilen videolardan gelen izleyici en uzun izleyen; video sonunda bir sonraki "Warum" videosu gösterilir.

## Dört videonun izlenme eğrisi (29 Aralık 2026)
- En büyük kayıp 10 ile 40. saniye arasında; 1:20'den sonra eğri neredeyse düz. İlk 10 saniye (yakın plan nesne ya da yüz) iyi tutuyor.
- "Am Ende dieses Videos ..." cümlesi ve hemen ardından tarih anlatmaya başlamak düşüşle aynı yerde; Narben'de ikisi de yok ve ilk dakikası en iyisi (izleyicisi az, kesin sayılmaz). Kural: bu cümle kullanılmaz, girişten sonra doğrudan olay anlatılır.
- Kapakta parlayan tek nesne ve kısa soru ("Warum diese Form?") en çok tıklanan; yüzü öne alan Narben kapağı en az.
