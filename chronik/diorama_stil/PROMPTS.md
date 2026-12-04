# Diorama stili: referans edit (Ferrari / Lamborghini, 67 sn) 8 saniyelik promptlara bölündü

Referans: X'ten gelen 9:16 video, 67,2 sn. Her sahne küçük bir 3D maket gibi: kesilmiş fotoğraflar gerçek bir mekânın içinde, kamera hep hareket ediyor, geçişler hep "bir şeyin içinden geçerek" yapılıyor (halka, delik, kapı aralığı).

Görsel referanslar (her blok için başlangıç, 3 ara kare, bitiş): `blok1.jpg` ... `blok9.jpg`. Tam çözünürlüklü başlangıç/bitiş kareleri: `kare_0.jpg`, `kare_8.jpg`, `kare_16.jpg` ... `kare_67.1.jpg`.

## Nasıl kullanılır
- **Araç:** 8 saniyelik klip üreten bir model (Veo 3.1 "Frames to Video" ideal: ilk kare + son kare + prompt). Format 9:16, 8 sn, 1080p.
- **Süreklilik:** Her bloğun **son karesi**, bir sonraki bloğun **ilk karesi** olur. Böylece 9 klip arka arkaya eklenince tek plan gibi akar.
- **Yazılar yapay zekâya yazdırılmaz.** Modeller harfleri bozar. Tüm yazılar (1963, başlıklar, daktilo etiketleri) sonradan bizim motorla eklenir. Promptlarda bu yüzden hep "no text" var.
- **Ses yapay zekâdan alınmaz** (ya da kapatılır). Anlatım ElevenLabs, müzik ve efektler bizim miksle.
- **Bizim konuya uyarlarken:** Ferrari ve Lamborghini yerine bizim kişiler, araba yerine uçak/tank, debriyaj yerine o hikâyenin "kilit parçası" (pervane, motor, madalya). Başlangıç karesini biz hazırlarız: rembg ile kesilmiş fotoğraf + mekân görseli. Prompttaki köşeli parantezli yerler değişir.

## Her prompta eklenecek stil bloğu (STYLE)
```
STYLE: vertical 9:16 cinematic documentary diorama. Real archival photographs cut out like thin cardboard and placed inside small physical 3D sets. Warm tungsten light through a gridded factory window, volumetric haze, dust particles, shallow depth of field with smooth rack focus, slow motorized camera moves, subtle film grain and vignette. People stay as still photographs (no facial animation, no lip movement). Palette: sepia and warm amber for the past, deep black with saturated red accents for drama. Photoreal 3D render quality, Unreal Engine look. No text, no letters, no logos, no captions, no watermark.
```

---

## Blok 1 (0 - 8 sn): açılış, iki adam, ilk parça
Referans: `blok1.jpg` · ilk kare `kare_0.jpg` · son kare `kare_8.jpg`
```
[STYLE] Shot 1 (0-2.5s): extreme close-up of a sepia cutout photograph of a 1960s Italian industrialist in profile, standing in front of a large gridded factory window with soft backlight. The camera slowly pulls back and cranes up, revealing a wooden table covered with an old road map right in front of him; his body is hidden behind the table edge so he looks connected to it. Two printed photographs (an orange vintage farm tractor, a red 1960s sports car) fall and land flat on the map. Rack focus from the man to the photos.
Shot 2 (2.5-6.3s): fast lateral whip to the right, same dark space: a colour cutout photograph of an elderly man in dark sunglasses and a navy suit, looking upward, against black smoke with a faint red glow above. Slow push-in.
Shot 3 (6.3-8s): hard cut to pure black: a 3D exploded view of a car clutch assembly on a vertical steel shaft, discs floating apart and slowly rotating, one friction disc glowing red-hot with tiny sparks. Camera orbits slightly.
```
Sonradan eklenecek yazılar: "BOUGHT A FERRARI" (1,5-2,5 sn, alt orta, beyaz), "ENZO FERRARI" (3,5-4,5), kırmızı parlayan büyük "1963" (5-6,3, üst), "FAR MORE THAN A REPAIR" (5-6,3), daktilo etiketi "[ CLUTCH SLIPPING ]" çizgiyle kırmızı diske bağlı (7-8).
Ses: kâğıt düşme, hızlı whoosh, düşük drone, metal tıkırtı, kıvılcım cızırtısı.
Bizim konuda: tamirci/pilot portresi, masaya düşen uçak fotoğrafları, "kilit parça" 3D (ör. pervane göbeği).

## Blok 2 (8 - 16 sn): fabrika kapısı, plan, halka geçişi
Referans: `blok2.jpg` · ilk kare `kare_8.jpg` · son kare `kare_16.jpg`
```
[STYLE] Shot 1 (0-1s): the exploded clutch with the red-hot disc keeps rotating, the camera orbits and whips right.
Shot 2 (1-4.5s): dark blue riveted steel factory doors with a weathered red circular no-entry sign, slightly open. Through the narrow gap, a sepia archival photograph of mechanics working on a racing car inside a workshop. Warm sunlight from a gridded window sweeps across them, moving shadows. Silhouettes of men behind small wire-mesh windows in the doors. Slow push-in, then the doors close a little.
Shot 3 (4.5-6.5s): the camera tilts down onto an aged paper engineering blueprint of an exploded clutch lying on a table under a single spotlight. A red pen line draws a circle around one disc.
Shot 4 (6.5-8s): a red rubber ring rises toward the lens; the camera flies through the ring into a dark garage with a backlit gridded window wall: a red 1960s sports car on a round spotlit platform, two orange vintage tractors slide in on both sides.
```
Sonradan eklenecek yazılar: "NEVER LET HIM WATCH" (11-13), "BUT IT STILL SLIPPED" (13-14,5).
Ses: ağır kapı gıcırtısı, uzaktan atölye sesi, kalem çizme, halkadan geçerken derin whoosh.

## Blok 3 (16 - 24 sn): parçalar yerine oturuyor, test pilotu
Referans: `blok3.jpg` · ilk kare `kare_16.jpg` · son kare `kare_24.jpg`
```
[STYLE] Shot 1 (0-0.5s): the red sports car between two orange tractors on the spotlit platform.
Shot 2 (0.5-3s): top-down macro on a green workbench mat: 3D metal clutch parts (gear ring, pressure plate, friction disc) drop one by one onto a vertical shaft and click into place; the camera descends until the friction disc fills the frame.
Shot 3 (3-5s): through the centre hole of the disc, a colour cutout photograph of a smiling older man with grey hair in a dark jacket, softly lit, the metal edge of the hole framing him. Slow push-in.
Shot 4 (5-8s): pull back to a top-down view: the clutch disc lies on the green mat between two printed photographs (orange tractor above, red sports car below); light rays burst from its centre and rotate slowly.
```
Sonradan eklenecek yazılar: daktilo etiketi "VALENTINO BALBONI, HIS TEST DRIVER" ince çizgiyle (19,5-21).
Ses: metal parçalar oturuyor (klik, tok vuruş), hafif parlama sesi.

## Blok 4 (24 - 32 sn): fiyat etiketi, gece, neon
Referans: `blok4.jpg` · ilk kare `kare_24.jpg` · son kare `kare_32.jpg`
```
[STYLE] Shot 1 (0-2.5s): top-down, the camera glides from the glowing clutch disc to the tractor photograph; a small machined metal cap drops onto the photo and wobbles.
Shot 2 (2.5-4s): the camera pans down: a paper price tag on a string swings into frame above the red sports car photograph; a wooden rubber stamp slams down onto the tag, leaving a red ink mark.
Shot 3 (4-4.5s): whip into the dark centre hole of the disc, motion blur.
Shot 4 (4.5-8s): night street: a blurred red neon sign on a dark factory building with warm lit windows. In the foreground a sepia cutout of the industrialist from shot 1 is slowly revealed by a light from the left. From the right, a red-lit cutout of the elderly man in sunglasses slides into the background.
```
Sonradan eklenecek yazılar: etikette kırmızı "1000" (27,5). Neon tabeladaki marka adı yapay zekâya bırakılmaz, gerekirse sonradan bulanık neon olarak eklenir.
Ses: metal düşme, ip sallanması, damga "tok", gece ambiyansı, neon vızıltısı.

## Blok 5 (32 - 40 sn): karşı karşıya, "anlattığı gibi"
Referans: `blok5.jpg` · ilk kare `kare_32.jpg` · son kare `kare_40.jpg`
```
[STYLE] Shot 1 (0-2s): two-shot under the red neon: sepia industrialist in the foreground left, the elderly man in sunglasses in the background right, tinted red. Very slow push.
Shot 2 (2-4.5s): the street and the second man fade to black; only the industrialist remains, lit by a single soft pool of warm light, slow push-in toward his face.
Shot 3 (4.5-8s): the neon street returns; rack focus to the elderly man in sunglasses, now in full colour, standing tall and looking up; the industrialist is a dark blurred shape in the foreground.
```
Sonradan eklenecek yazılar: "AS HE TOLD IT" (36-37).
Ses: drone düşer, sessizlik, tek piyano notası ya da düşük vuruş.

## Blok 6 (40 - 48 sn): "asla", arşiv fotoğrafı
Referans: `blok6.jpg` · ilk kare `kare_40.jpg` · son kare `kare_48.jpg`
```
[STYLE] Shot 1 (0-1.5s): hold on the elderly man in sunglasses under the neon.
Shot 2 (1.5-4.5s): rack focus back to the sepia industrialist in the foreground, the man in sunglasses blurs behind him.
Shot 3 (4.5-8s): a large sepia archival photograph of a 1960s motor show: men in suits standing behind the curved bonnets of sports cars, mounted like a stage set against a dark wall with a strip of warm orange glowing tiles. Slow push-in, slight parallax between the cars and the men.
```
Sonradan eklenecek yazılar: "NEVER" (41,5), sonra "NEVER HANDLE A FERRARI" kelime kelime (42,5-45).
Ses: kalabalık uğultusu (uzak), flaş patlaması.

## Blok 7 (48 - 56 sn): 1963, harita, yeni araba
Referans: `blok7.jpg` · ilk kare `kare_48.jpg` · son kare `kare_56.jpg`
```
[STYLE] Shot 1 (0-3s): the same motor show photograph; the empty dark wall above the men glows with a soft red light (space for a title).
Shot 2 (3-4.5s): a vintage paper road map of northern Italy slides and tilts into frame on a table; a red line draws itself between two red map pins.
Shot 3 (4.5-5s): black.
Shot 4 (5-7s): low-angle close-up of a sports car wheel with a bronze magnesium rim slowing to a stop on dark wet asphalt.
Shot 5 (7-8s): an orange 1960s mid-engine sports car on a spotlit stand in front of the blue riveted factory doors from before; then cut to black.
```
Sonradan eklenecek yazılar: kırmızı büyük "1963" (48,5), "LAMBORGHINI" harfler tek tek uçarak (49,5-50,5), harita etiketleri "[ SANT'AGATA - 34 KM ]" ve "[ MARANELLO ]", "MIURA" (55).
Ses: harita kâğıdı, kalem, motor sesi yükselip duruyor, lastik.

## Blok 8 (56 - 64 sn): motor, yıllar, rekabet
Referans: `blok8.jpg` · ilk kare `kare_56.jpg` · son kare `kare_64.jpg`
```
[STYLE] Shot 1 (0-2.5s): top-down: a white chalk outline of a car drawn on black asphalt; a detailed 3D V12 engine block drops into the outline, rotates 90 degrees into a transverse position behind the cabin, two red seats pop up in front of it.
Shot 2 (2.5-3.5s): the camera tilts down to a low angle of the engine and seats.
Shot 3 (3.5-6.5s): high angle on a parking lot with white painted lines: the orange sports car floats slightly above the ground, slowly turning; a red wedge-shaped 1970s sports car slides in beside it.
Shot 4 (6.5-8s): black background: a red clutch disc spinning fast; the camera pushes toward its centre hole.
```
Sonradan eklenecek yazılar: yerdeki yıllar sayar: 1967, 1968, 1970, 1971, 1973 (zemine yazılı gibi, perspektifli).
Ses: motor parçaları oturuyor, V12 marş, dönen disk vızıltısı.

## Blok 9 (64 - 67,2 sn): döngü, başa dönüş
Referans: `blok9.jpg` · ilk kare `kare_64.jpg` · son kare `kare_0.jpg` (videonun ilk karesi: döngü)
```
[STYLE] Shot 1 (0-1.8s): through the centre hole of the spinning red clutch disc, the elderly man in sunglasses in colour; the camera flies through the opening.
Shot 2 (1.8-3.2s): on the other side, the same extreme close-up of the sepia industrialist in profile in front of the gridded window, exactly like the first frame of the film.
```
Not: son kare videonun ilk karesi olduğu için Shorts döngüde başa sarınca kesintisiz görünür.

---

## Bizim kanal için ne değişir
- **İlk kareleri biz üretiriz:** arşiv fotoğrafını rembg ile keser, mekân görselinin (pencereli oda, hangar, karlı pist) içine koyarız; model bu kareden hareketi üretir.
- **Yazılar ve senkron:** Stil A'daki gibi sesle senkron, bizim motorda eklenir; güvenli alan (x 140-930, y < 1530) korunur.
- **Gamalı haç:** model fotoğrafı değiştirebilir; çıktı kontrol edilir, gerekirse bulanıklık sonradan eklenir.
- **Maliyet:** 67 sn için 9 klip, her biri genelde 2-3 deneme ister; yani yaklaşık 20-25 üretim.
