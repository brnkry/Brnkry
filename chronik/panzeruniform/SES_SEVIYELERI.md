# Ses seviyeleri: araştırma ve bu filmde uygulanan değerler

## Kural tablosu
| Öğe | Hedef | Neden |
|---|---|---|
| Seslendirme | -15 LUFS | Her şeyin ölçüsü ses, diğerleri ona göre ayarlanır |
| Müzik, konuşma varken | sesten 16 ile 20 LU aşağıda | Uzmanların alt sınırı 10 LU, uzman olmayan izleyici yaklaşık 4 LU daha fazlasını istiyor. Almanca bilgi yoğun olduğu için payı büyük tuttuk |
| Müzik, konuşma yokken (0,85 sn üstü boşluk) | sesin 8 LU altına kadar yükselir, yavaşça (yaklaşık 1,2 sn) | Boşluk ölü kalmaz, ama ses geri gelince sıçrama olmaz |
| Ortam sesi (rüzgâr, uzak motor) | sesten 20 LU aşağıda | Araştırmada alt sınır 15 LU |
| Efektler (kâğıt, damla, vuruş) | tepe -14 dBFS civarı, kısa, az sayıda | Konuşmanın üstüne çıkmaz |
| Müzik tonu | 3,2 kHz çevresinde -3 dB | Ünsüzler 2 ile 4 kHz arasında, anlaşılırlık orada |
| Bütün film | -14 LUFS, gerçek tepe en çok -1,5 dBTP | YouTube'un normalleştirme düzeyi |

## Bu filmin ölçümü (ebur128, `kod/kurgu/ton.py`)
Ses -15,0 | konuşma altında müzik -31,9 (17 LU aşağıda) | boşlukta müzik -25,8 | ortam -35,0 | efekt tepesi -14,0 dBFS | bütün -14,0 LUFS, tepe -1,7 dBTP.

## Kaynaklar
- Torcoli ve diğerleri (Fraunhofer / FAU, JAES 2019, 22 dinleyici): konuşma müzikten en az 10 LU, ortamdan en az 15 LU yüksek; uzman olmayanlar 4 LU fazlasını istiyor. https://cris.fau.de/publications/234640600
- EBU R 128 s4, konuşma anlaşılırlığı: https://tech.ebu.ch/docs/r/r128s4.pdf
- WCAG G56, arka plan sesi konuşmadan en az 20 dB aşağıda: https://www.w3.org/TR/WCAG20-TECHS/G56
- YouTube düzeyi: https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/ , https://productionadvice.co.uk/youtube-music/
- Netflix karışım kuralları: https://backlothelp.netflix.com/hc/en-us/articles/360001794307-Netflix-Sound-Mix-Specifications-Best-Practices-v1-5
- Konuşma için EQ: https://www.prosoundweb.com/in-the-studio-balancing-dialog-in-post-production/
- NPR, müzik duyulur ama yarışmaz: https://www.npr.org/sections/npr-training/2025/05/31/g-s1-67442/how-to-mix-8-steps-to-master-the-art-of-mixing-audio-stories

Müziğin iniş ve çıkış süresi için yazılı bir standart bulunamadı; o değerler kulak ve denemeyle seçildi.
