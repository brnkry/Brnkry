# Brnkry: "What the Car?" Shorts kanalı

Her oturumun başında `wtc/DEVIR_NOTU.md` dosyasını oku. Kanal kimliği, format, güvenli alanlar, teknik akış ve kullanıcı kuralları orada.

Kısa kurallar:
- Kullanıcı Boran. Sohbet Türkçe, kanal içeriği İngilizce.
- Senaryo, altyazı, başlık ve gönderilerde uzun tire (— veya –) asla kullanılmaz.
- ElevenLabs senaryosu düz metin, tek paragraf, işaretsiz.
- Kit dosyaları `wtc/` klasöründe. `npm i playwright @fontsource-variable/bricolage-grotesque` komutunu `wtc/` içinde çalıştır.
- Her video için yeni oturum aç, düzeltmeleri tek mesajda topla (kredi tasarrufu).
- Bir video bitince `wtc/DEVIR_NOTU.md` içindeki video tablosunu ve sonraki adımları güncelle.

## Yükleme paketi (Chronik der Macht ve Chronicle of Power)
Boran "video tamam, yükleme için gerekli bilgileri ver" dediğinde, o videonun `metadata.md` dosyasındaki paketin tamamını ver:
- YouTube: başlık seçenekleri, açıklama, 500 karakterlik etiketler (YouTube sayımıyla 500'e yakın, SEO odaklı, kanal adı ASLA etiketlere konmaz; etiketler geniş aranan terimler olur: Zweiter Weltkrieg, U-Boot, Kriegsmarine, deutsche Geschichte, Marinegeschichte gibi; Marineschule Mürwik gibi kimsenin aramadığı dar terimler konmaz; olayın geçtiği ülke ya da yer (Dänemark gibi) konu o ülke değilse konmaz; her etiket "insanlar bu konuyu izlemek için bunu arama çubuğuna yazar mı?" sorusundan geçer), sabitlenmiş yorum, YouTube topluluk gönderisi (görsel + metin + anket).
- Facebook: başlıksız metin, 7-8 hashtag; dublajlı videolarda metin Almancaya ek olarak EN, ES ve PT de verilir. Instagram: metin, en fazla 5 hashtag (Instagram Aralık 2025'ten beri 5 ile sınırlıyor). Hashtagler genişten dara sıralanır: önce #ZweiterWeltkrieg ve #WW2, sonra konu (#Luftwaffe, #UBoot, #Panzer), en sonda dar konu (#Bf109, #TigerI). Kanal adı, yer adı ve kimsenin aramadığı terimler hashtag olmaz.
- Thumbnail (sabit Yamamoto düzeni, `chronicle/brand/covers4.py`).
- Facebook 9:16 thumbnail yalnızca Almanca verilir, başka dilde 9:16 yapılmaz. EN, ES, PT için yalnızca YouTube 16:9 kapağı.
- Almanca kanal (CDM) için ayrıca: senkron İngilizce SRT (`untertitel/captions.en_US.srt`), story görseli (video değil; 1080x1920, altta HIER KLICKEN ve link çerçevesi), YouTube gönderi görseli (1080x1080) ve her açıklamada CDM uyarı metni.
- İngilizce kanal (CoP) için aynı paket; SRT ve story hariç.

## Foto gönderileri (CDM)
Boran bir fotoğraf paylaşınca: kısa Almanca açıklama (tarih, yer, olay; gerçekleri kontrol et), "📸 Hinweis: Die historische Originalaufnahme wurde von uns restauriert, in der Qualität verbessert und koloriert." ve CDM uyarı metni. YouTube topluluk gönderisinde hashtag yok; Facebook 7-8 hashtag; Instagram en fazla 5 hashtag. Kanal adı hiçbir yerde (metin ya da hashtag) kullanılmaz. Kayıt: `chronik/fotos/`.

## Sembol bulanıklaştırma (videolar, kapaklar, görseller)
Yalnızca gamalı haçın kendisi küçük, yumuşak bir daireyle bulanıklaştırılır: kasket ve göğüs kartalının altındaki gamalı haç, Şövalye Haçı ve Demir Haç ortası, rozetlerdeki gamalı haç, uçak kuyruğundaki gamalı haç. Kartalın tamamı, nişanın tamamı ya da göğüs bölgesi bulanıklaştırılmaz. Gamalı haç fotoğrafta gerçekten seçilemiyorsa (küçük, bulanık, karanlık) hiç bulanıklaştırılmaz; yalnızca açıkça görünenler gizlenir. Konum yakın plan ızgarayla ölçülür, sonuç yakın planda kontrol edilir.

## Render hızı ve takip
- Render her zaman makinedeki tüm çekirdeklerle yapılır (`nproc`): sahneler paralel üretilir, son işlem video parçalara bölünüp paralel kodlanır, sonra birleştirilir.
- 1080p görüntüye kare kare karıştırılan toz katmanı gibi ağır filtreler kullanılmaz; eski film görünümü hafif filtrelerle verilir (eq, titreme, kumlanma, vinyet).
- Uzun render başlarken süre tahmini verilir; ilerleme düzenli kontrol edilir, bir adım beklenenden uzun sürerse hemen incelenir (çıktı dosyası büyüyor mu, işlem takıldı mı). Boran sormadan sorun bulunur.


## Teslim (büyük dosyalar)
- 240 MB'tan büyük videolar `split -b 240m` ile parçalanır. Birleştirme komutu her zaman Masaüstü klasörüyle verilir:
  - Mac: `cd ~/Desktop && cat X.part0 X.part1 > X.mp4`
  - Windows: `cd %USERPROFILE%\Desktop && copy /b X.part0 + X.part1 X.mp4`
- Shorts müziği: Documentary Show (`chronik/musik/documentary_show.mp3`, -14 LUFS; anlatım altında volume 0.12 + sidechain, müzik ilk saniyeden başlar (fade-in yok)).
