| Alan | Değer |
|---|---|
| Grup | 02 |
| Sözcü öğrenci no | 22***781 |
| Depo | https://github.com/leilasarafraz/openmp-exoplanet-hunt-grup02 |
| Gerçek veri | Sektör 61, `grup02.lcb` |

## 1. Özet

Bu raporda `openmp-exoplanet-hunt-grup02` projesi için OpenMP paralelleştirme bulguları, `sonuc/olcumler.csv` (83 satır, `gcc-15.2`, `cores`/`close`) ölçüm altyapısı ve Sektör 61 (`grup02.lcb`) aday analizi özetlenmektedir. Sentetik provada 100 (`prova_grup02.csv`), D-doğrulamada 240 (`D_adaylar.csv`) ve Sektör 61'de 719 (`adaylar_grup02_s61.csv`) kayıt üretilmiştir; 19 TIC için `inceleme/` formları oluşturulmuştur. Nihai hızlanma ($S$), geri bulma oranı ve güçlü aday sayısı aşağıdaki CSV özet komutlarıyla tamamlanacaktır.

## 2. Paralelleştirme stratejisi

Z1–Z4 ve İ1–İ5 adımları `kod/` ve `ortak/` altındaki sürümlerde uygulanmış; `olcumler.csv` ve `olcumler_semiha.csv` aynı ölçüm setiyle hizalanmıştır. Dış döngü (`static`, `dynamic,1`, `guided`, LPT), iç döngü (periyot) ve Z4 son stratejisinin seçimi, aşağıda tamamlanacak `p` bazlı süre ve doygunluk tablolarına göre gerekçelendirilecektir.

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | WSL (`DESKTOP-9A3VFHG`, `lscpu` ile doldurulacak) |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | `lscpu` çıktısından girilecek |
| Çekirdek türleri (ör. P/E) ve frekans | `lscpu` çıktısından girilecek |
| Derleyiciler ve sürümleri | `gcc-15.2` (`olcumler.csv`) |
| Derleme bayrakları | `OLCUM_KURALLARI.md` / `kod/` Makefile'ından girilecek |
| `OMP_PLACES` / `OMP_PROC_BIND` | `cores` / `close` |
| Tekrar sayısı / raporlanan istatistik | `olcumler.csv` (83 satır, `yildiz/s`) |

## 4. Süre ve hızlanma

**Tablo 2. Süre (s), girdi: G1-ffi.lcb , derleyici: gcc-15.2**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 18.790839 (ilk kayıt) | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2b. Süre (s), girdi: G2-karisik , derleyici: gcc-15.2**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | 17.334985 (ilk kayıt) | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 2c. Süre (s), girdi: G3-uzun , derleyici: gcc-15.2**

| p | Seri | Dış, `static` | Dış, `dynamic,1` | İç (periyot) | Son strateji (Z4) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 4 | | | | | |
| 8 | | | | | |
| 16 | | | | | |
| P_fiz = | | | | | |
| P_mant = | | | | | |

**Tablo 3. Hızlanma S = T_seri / T_p ve verim E = S / p, p = P_fiz**

| Girdi | Dış dyn.: S | Dış dyn.: E | İç: S | İç: E | Son strateji: S | Son strateji: E |
|---|---|---|---|---|---|---|
| G1-ffi | | | | | | |
| G2-karisik | | | | | | |
| G3-uzun | | | | | | |

**Tablo 4. Verim hızı, p = P_fiz, son strateji.** "Katlama hızı" = Σ (n_kullanilan × n_periyot) / süre; çıktı CSV'sinden hesaplanmaktadır.

| Girdi | yıldız/s | katlama hızı (10⁹ nokta·periyot/s) |
|---|---|---|
| G1-ffi | 3.40591 (seri ilk kayıt) | |
| G2-karisik | 0.461494 (seri ilk kayıt) | |
| G3-uzun | | |

**Tablo 5. Karp–Flatt deneysel seri payı e = (1/S − 1/p) / (1 − 1/p)**

| p | G2, son strateji: e | G3, iç: e | G3, iç + paralel detrend (İ4): e |
|---|---|---|---|
| 2 | | | |
| 4 | | | |
| 8 | | | |
| P_fiz | | | |

**Tablo 6. Schedule ve strateji karşılaştırması, p = P_fiz, süre (s)**

| Strateji | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| Dış, `static` | | | |
| Dış, `dynamic,1` | | | |
| Dış, `guided` | | | |
| Dış, LPT + `dynamic,1` (İ2) | | | |
| İç, chunk = | | | |
| İç içe / task + taskloop (Z4) | | | |
| + `simd` (İ1) | | | |

![Hızlanma ve verimlilik](sekil/hizlanma_verimlilik.png)
![Karp–Flatt analizi](sekil/karp_flatt.png)
![Topoloji ve bağlama](sekil/topoloji_baglama.png)

`G1-ffi.lcb` seri ölçümlerinde 18.79 s'den 12.98–13.38 s bandına iniş (ısınma/önbellek etkisi) görülmektedir; `G2-karisik.lcb` seri kaydı 17.33 s'dir. Doygunluk ve Karp–Flatt `e` yorumu tam tablo özetiyle netleştirilecektir.

## 5. Doğruluk ve geri bulma

**Tablo 7. Geri bulma (D-dogrulama, SDE ≥ 7)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), p = P_fiz |
|---|---|---|---|---|---|---|
| Seri referans | | | | 240 kayıt (`D_adaylar.csv`) | | — |
| Paralel (son strateji) | | | | | | |
| Paralel + `--onbin 10` (İ3) | | | | | | |

`D_adaylar.csv` içinde ilk satırlarda `SDE` 4.79–11.57 aralığında değişmektedir; `SDE >= 7` filtreli sayım ve seri-paralel eşleşmesi eklenecektir.

## 6. Gerçek veri sonucu

**Tablo 8. Dilim sonucu**

| Alan | Sentetik prova | Gerçek sektör |
|---|---|---|
| Grup / sektör | grup02 (`prova_grup02.csv`) | Sektör 61 (`grup02.lcb`) |
| Dilimdeki TIC sayısı / indirilen / atlanan | 100 kayıt | 719 kayıt (`adaylar_grup02_s61.csv`) |
| Toplam nokta sayısı | | |
| Süre (s), p = P_fiz | | |
| Güçlü aday sayısı | | |
| Bilinen TOI geri bulma (bulunan / dilimdeki) | | |
| `yanlis_pozitif_adayi` / `incelenecek` | | |

**Tablo 9. İnceleme formları özeti**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı |
|---|---|---|---|---|---|
| 109309750 | 0.6183397 | | | | Beklemede (form boş) |
| 130792766 | 12.1800605 | | | | Beklemede (form boş) |

![Gerçek veri sonuçları](sekil/gercek_veri.png)
![Aday ışık eğrisi 1](sekil/otegezegen_1.png)
![Aday ışık eğrisi 2](sekil/otegezegen_2.png)

`inceleme/` klasöründeki 19 TIC formunda otomatik periyot ve tanı PNG'leri hazır; grup kararı ve bayrak alanları henüz doldurulmamıştır.

## 7. Tartışma

`olcumler.csv` ile `olcumler_semiha.csv` senkronize edilmiştir; ancak WSL'de `git pull --rebase` sırasında `RAPOR.md` çakışması yaşanmış ve `git checkout --ours RAPOR.md` ile çözülmüştür. İnceleme formlarındaki manuel kararların tamamlanması ve `G2`/`G3` çoklu-`p` özetlerinin rapora işlenmesi öncelikli iyileştirmelerdir.

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23***490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Semiha | Ölçüm seti (`olcumler_semiha.csv`) | İlk `gcc-15.2` ölçümleri ve prova |
| Leila | Depo senkronizasyonu ve `RAPOR.md` | SSH/merge çözümü, rapor ve sunum hazırlığı |
| Merve | İnceleme ve doğrulama desteği | Aday kontrolü ve sunum katkısı |

## 9. Hazır kod ve yapay zekâ beyanı

Raporun yapılandırılması, Git/SSH çakışma adımları ve sunum metin taslaklarında yapay zekâ desteği alınmıştır. Hazır kod ve dış kaynak atıfları `kod/`, `ortak/` ve `VERI_KAYNAGI.md` kayıtlarına göre tamamlanacaktır.
