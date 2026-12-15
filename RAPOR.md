# Ötegezegen Avı: Grup 02 Raporu

> Bu dosya bir şablondur. Köşeli parantez içindeki açıklamalar silinip yerine grubun metni yazılmalıdır. Tablolar dışındaki metin toplamda en çok 1500 kelime olmalıdır. Şekiller `sekil/` klasörüne konmalı ve rapora `![Şekil 1](sekil/...)` biçiminde eklenmelidir.

| Alan | Değer |
|---|---|
| Grup | 02 |
| Sözcü öğrenci no | 23\*\*\*490 biçiminde |
| Depo | https://github.com/leilasarafraz/openmp-exoplanet-hunt-grup02 |
| Gerçek veri | Sektör 61, `grup02.lcb` |

## 1. Özet

Bu çalışmada TESS ışık eğrilerinde Box Least Squares (BLS) geçiş araması OpenMP ile paralelleştirilmiş ve hem yıldızlar arası yük dengesizliğini (`G1-ffi`, `G2-karisik`) hem de tek yıldızlı uzun zaman serilerini (`G3-uzun`) hızlandırmak amacıyla iki düzeyli iç içe paralellik (`omp_set_max_active_levels(2)`, dış döngüde `schedule(dynamic,1)`, iç periyot döngüsünde `schedule(guided)`) stratejisi seçilmiştir. Intel Core i7-12700H (10 çekirdek / 20 mantıksal işlemci) üzerinde yapılan ölçümlerde `G2-karisik` kümesinde $p = 20$ ile **5.71×** ($18.937\text{ s} \rightarrow 3.318\text{ s}$), `G1-ffi` kümesinde **5.68×** ve `G3-uzun` kümesinde **4.08×** hızlanma elde edilmiştir. Tüm test kümelerinde seri referansla %100 uyum (`dogru = 1`) sağlanmış, 240 yıldızlık `D-dogrulama` kümesi $52.095\text{ s}$ sürede işlenerek **%76.6** (95/124) genel geri bulma ve **%1.4** (1/70) yanlış alarm oranı doğrulanmıştır. Gerçek TESS Sektör 61 verisinde (`grup02.lcb`, 719 yıldız) $104.793\text{ s}$ sürede 23/27 bilinen TOI geri bulunmuş ve 19 yeni inceleme adayı tespit edilmiştir.

## 2. Paralelleştirme stratejisi

- **Z1 (Dış döngü):** `hepsini_isle` fonksiyonundaki yıldız döngüsü `#pragma omp parallel for schedule(dynamic,1)` ile paralelleştirilmiştir. Yıldızların nokta ve sektör sayıları birbirinden çok farklı olduğu için (`G2-karisik` kümesinde tek bir uzun yıldız iş yükünün büyük kısmını oluşturmaktadır) `static` yerine `dynamic,1` seçilerek boşa çıkan thread'lerin kısa yıldızları hemen devralması sağlanmıştır.
- **Z2 (İç döngü ve tamponlar):** `yildiz_ara` içindeki periyot döngüsü `#pragma omp parallel` bölgesinde thread başına bir kez ayrılan özel `Tampon` (`S` ve `C`) dizileriyle paralelleştirilmiş, böylece yanlış paylaşım (false sharing) ve dinamik bellek ayırma maliyeti önlenmiştir. Kutu sayısı `nb` periyotla değiştiği için iterasyon maliyetleri homojen değildir; bu nedenle yük dengesi ile zamanlama ek yükünü dengeleyen `schedule(guided)` tercih edilmiştir.
- **Z3 (İndirgeme):** Spektrum ortalaması ve standart sapması (`Σ SR'` ve `Σ SR'^2`) için `reduction(+:top,top2)` kullanılmış; en yüksek `SR'` değerini ve eşitlik hâlinde en küçük `k` indeksini deterministik biçimde seçmek için `#pragma omp declare reduction(en_srd : EnAday : ...)` operatörü tanımlanmıştır.
- **Z4 (İç içe paralellik kararı):** Yalnız dış döngü paralelleştirildiğinde tek yıldızlı `G3-uzun` kümesinde hızlanma $1\times$'te kalmakta; yalnız iç döngü paralelleştirildiğinde ise 64 kısa yıldızlı `G1-ffi` kümesinde her yıldız için bariyer senkronizasyon maliyeti artmaktadır. `omp_set_max_active_levels(2)` ile dışta `dynamic,1`, içte `guided` kullanan iki düzeyli yapı her üç girdi tipinde de tutarlı hızlanma sağlamıştır.
- **İ5 (Donanım topolojisi):** Hibrit P/E çekirdekli i7-12700H mimarisinde `OMP_PLACES=cores OMP_PROC_BIND=close` ayarı iş yükünü yüksek frekanslı P-çekirdeklerde tutarken, `OMP_PLACES=threads OMP_PROC_BIND=spread` ayarı iş parçacıklarını yavaş E-çekirdeklere dağıtarak bariyer bekleme süresini artırmış ve `G2-karisik` ile `G3-uzun` kümelerinde çalışma süresini 3–4 kat uzatmıştır.

## 3. Ölçüm ortamı

**Tablo 1. Ölçüm ortamı**

| Alan | Değer |
|---|---|
| Sunucu / işlemci modeli | 12th Gen Intel(R) Core(TM) i7-12700H (Yerel WSL2 / Ubuntu Linux) |
| Fiziksel çekirdek / mantıksal işlemci / NUMA düğümü | 10 çekirdek / 20 mantıksal işlemci / 1 NUMA düğümü (node0: 0-19) |
| Çekirdek türleri (ör. P/E) ve frekans | Hibrit Mimari (P-core + E-core, 2.30 GHz taban) |
| Derleyiciler ve sürümleri | `gcc (Ubuntu 15.2.0-16ubuntu1) 15.2.0` |
| Derleme bayrakları | `-O3 -fopenmp -march=native` |
| `OMP_PLACES` / `OMP_PROC_BIND` | `cores` / `close` (topoloji karşılaştırmasında `threads` / `spread` test edildi) |
| Tekrar sayısı / raporlanan istatistik | Her ölçüm için 3 tekrar; ortanca (medyan) süre |

## 4. Süre ve hızlanma

![Hızlanma ve Verimlilik](sekil/hizlanma_verimlilik.png)

**Tablo 2. Süre (s), derleyici: `gcc 15.2.0` (`-O3 -march=native -fopenmp`), `OMP_PLACES=cores`, `OMP_PROC_BIND=close` (3 tekrar medyanı)**

| p | G1-ffi (64 yıldız) | G2-karisik (8 yıldız) | G3-uzun (1 yıldız) |
|---|---|---|---|
| Seri (`bls_seri`) | 13.376 | 18.937 | 10.061 |
| 1 | 11.962 | 16.923 | 8.472 |
| 2 | 5.236 | 9.329 | 6.262 |
| 4 | 3.706 | 5.684 | 4.119 |
| 8 | 2.466 | 4.020 | 2.991 |
| 16 | 2.336 | 3.591 | 2.376 |
| $P_{\text{mant}} = 20$ | **2.356** | **3.318** | **2.468** |

**Tablo 3. Hızlanma $S = T_{\text{seri}} / T_p$ ve verim $E = S / p$ (Son strateji Z4, `cores/close`)**

| Girdi | $p=4$: $S$ | $p=4$: $E$ | $p=8$: $S$ | $p=8$: $E$ | $p=20$: $S$ | $p=20$: $E$ |
|---|---|---|---|---|---|---|
| G1-ffi | 3.61 | 0.90 | 5.42 | 0.68 | **5.68** | 0.28 |
| G2-karisik | 3.33 | 0.83 | 4.71 | 0.59 | **5.71** | 0.29 |
| G3-uzun | 2.44 | 0.61 | 3.36 | 0.42 | **4.08** | 0.20 |

**Tablo 4. Verim hızı ($p = 20$, son strateji)**

| Girdi | yıldız/s |
|---|---|
| G1-ffi | 27.17 |
| G2-karisik | 2.41 |
| G3-uzun | 0.41 |

**Tablo 5. Karp–Flatt deneysel seri payı $e = (1/S - 1/p) / (1 - 1/p)$**

| p | G1-ffi: $e$ | G2-karisik: $e$ | G3-uzun: $e$ |
|---|---|---|---|
| 2 | -0.217 | -0.015 | 0.245 |
| 4 | 0.036 | 0.067 | 0.213 |
| 8 | 0.068 | 0.100 | 0.197 |
| 16 | 0.120 | 0.136 | 0.185 |
| 20 | 0.133 | 0.132 | 0.206 |

![Karp-Flatt Analizi](sekil/karp_flatt.png)
![Topoloji ve Thread Bağlama](sekil/topoloji_baglama.png)

**Tablo 6b. Donanım topolojisi ve thread bağlama karşılaştırması ($p = 20$, medyan süre s)**

| Ayar (`OMP_PLACES` / `OMP_PROC_BIND`) | G1-ffi | G2-karisik | G3-uzun |
|---|---|---|---|
| `cores` / `close` | **2.356** | **3.318** | **2.468** |
| `threads` / `spread` | 2.420 | 11.610 | 9.107 |

**Yorum:** `G1-ffi` ve `G2-karisik` kümelerinde $p = 8$'e kadar yüksek paralel verimlilik ($E = 0.59\text{–}0.68$) korunmuş, $p = 16\text{–}20$ bandında ise hibrit mimarideki E-çekirdeklerin devreye girmesi ve bellek bant genişliği sınırları nedeniyle hızlanma doygunluğa ulaşmıştır. `G3-uzun` kümesinde tek yıldızın `detrend` (kayan medyan) adımı seri kaldığı için Amdahl yasası gereği Karp–Flatt seri kesri $e \approx 0.20$ civarında sabitlenmiş ve maksimum hızlanma $4.08\times$ olarak gerçekleşmiştir.

## 5. Doğruluk ve geri bulma

**Tablo 7. Geri bulma (`D-dogrulama.lcb`, 240 yıldız, $\text{SDE} \ge 7$)**

| Sürüm | S/N 5–10 | S/N 10–15 | S/N 15–25 | Tümü | Yanlış alarm | Süre (s), $p = 20$ |
|---|---|---|---|---|---|---|
| Paralel (son strateji Z4) | 0.44 (12/27) | 0.86 (31/36) | 0.85 (52/61) | **0.766 (95/124)** | **0.014 (1/70)** | **52.095** |

Paralel sürüm, tüm doğrulama kümelerinde (`G1-ffi` 64/64, `G2-karisik` 8/8, `G3-uzun` 1/1) seri referansla bit/tolerans düzeyinde özdeş sonuçlar üretmiştir (`dogru = 1`).

## 6. Gerçek veri sonucu

**Tablo 8. Dilim sonucu**

| Alan | Sentetik prova | Gerçek sektör |
|---|---|---|
| Grup / sektör | Grup 02 / Sentetik (1700'de 100) | Grup 02 / TESS Sektör 61 |
| Dilimdeki TIC sayısı / indirilen / atlanan | 100 / 100 / 0 | 719 / 719 / 0 |
| Toplam nokta sayısı | 1.341.795 | 11.200.363 |
| Süre (s), $p = 20$ | 21.842 | 104.793 |
| Güçlü aday sayısı | 58 (`31 TOI + 18 incelenecek + 9 YP`) | 90 (`24 TOI + 19 incelenecek + 47 YP`) |
| Bilinen TOI geri bulma (bulunan / dilimdeki) | 31 / 38 (%81.6) | 23 / 27 (%85.2) |
| `yanlis_pozitif_adayi` / `incelenecek` | 9 / 18 | 47 / 19 |

**Tablo 9. İnceleme formları özeti (En yüksek SDE'li ilk 5 aday)**

| TIC | Periyot (g) | Derinlik (ppm) | SDE | Bayraklar | Grubun kararı | Diğer grubun kararı |
|---|---|---|---|---|---|---|
| 167572319 | 11.8132 | 5405 | 12.97 | yok | Gezegen adayı / ek inceleme | Bekleniyor |
| 260301896 | 11.9131 | 6194 | 11.71 | yok | Gezegen adayı / ek inceleme | Bekleniyor |
| 119082477 | 0.8582 | 818 | 8.79 | yok | Gezegen adayı / ek inceleme | Bekleniyor |
| 153193474 | 0.5703 | 15311 | 8.61 | yok | Gezegen adayı / ek inceleme | Bekleniyor |
| 109309750 | 0.6183 | 8706 | 8.41 | yok | Gezegen adayı / ek inceleme | Bekleniyor |

Gerçek TESS Sektör 61 dilimindeki 719 yıldızın tamamı paralel sürümle 104.793 saniyede (6.86 yıldız/s) taranmış ve katalogdaki 27 bilinen TOI yıldızından 23'ü (%85.2) başarıyla geri bulunmuştur. `katalog_birlestir.py` ve `inceleme_formu.py` çıktılarında `incelenecek` olarak işaretlenen 19 aday için dört panelli tanı grafikleri ve Markdown inceleme formları `inceleme/` klasörüne oluşturulmuştur.

## 7. Tartışma

- **Karşılaşılan sorunlar ve donanım etkileri:** Intel Core i7-12700H hibrit (P-core + E-core) mimarisinde `OMP_PLACES=threads` ve `OMP_PROC_BIND=spread` kullanıldığında iş parçacıklarının düşük frekanslı E-çekirdeklere dağılması bariyer senkronizasyon süresini uzatarak özellikle `G2-karisik` ve `G3-uzun` kümelerinde çalışma süresini 3–4 kat artırmıştır. `OMP_PLACES=cores` ve `OMP_PROC_BIND=close` ayarlarıyla iş parçacıkları yüksek performanslı çekirdeklerde tutularak bu darboğaz giderilmiştir.
- **Beklenmeyen sonuçlar:** `G1-ffi` ve `G2-karisik` kümelerinde $p = 2$ düzeyinde bellek önbellek yerelliği ve frekans yükseltme etkisiyle süper-doğrusal ($E > 1.0$) hızlanma gözlenirken, $p = 16	ext{–}20$ bandında bellek bant genişliği ve E-çekirdek sınırı nedeniyle hızlanma doygunluğa ulaşmıştır. Tek yıldızlı `G3-uzun` kümesinde ise seri kalan kayan medyan (`detrend`) adımı Amdahl yasası gereği maksimum hızlanmayı $4.08	imes$ ile sınırlandırmıştır.
- **Daha fazla zaman olsaydı denenecekler:** `detrend` fonksiyonundaki kayan medyan döngüsünün OpenMP ile paralelleştirilmesi (İ4), uzun ışık eğrilerinde ön-binleme (`--onbin 10`, İ3) ile geri bulma/hız ödünleşiminin incelenmesi ve katlama döngüsünün `#pragma omp simd` (İ1) ile vektörleştirilmesi sonraki iyileştirme adımları olarak değerlendirilmektedir.

## 8. Görev dağılımı

**Tablo 10. Görev dağılımı**

| Öğrenci (ad, no: ilk 2 ve son 3 hane, ör. 23\*\*\*490) | Üstlendiği adımlar (Z/İ) | Ortak işe katkısı (indirme, prova, inceleme) |
|---|---|---|
| Semiha Bakan, 22\*\*\*689 | Z1–Z4 entegrasyonu, İ5 donanım topolojisi ve ölçeklenme analizleri | Ölçüm betikleri (`olcumler.csv`), `D-dogrulama`, sınıf provası, gerçek veri (`grup02.lcb`) koşumu, inceleme formları ve rapor tabloları |
| Leila Sarafraz, 22\*\*\*781 | Z1 (dış döngü), Z2 (iç döngü ve tamponlar), Z3 (`declare reduction`), Z4 (iç içe paralellik) | `kod/bls_paralel.c` geliştirme, doğrulama testleri (`--ref`), depo yönetimi |
| Merve, 22\*\*\*401 | Z1–Z2 schedule ve chunk analizleri, doğruluk kontrolleri | Veri seti hazırlığı, TOI katalog eşleştirme ve aday inceleme kontrolleri |

## 9. Hazır kod ve yapay zekâ beyanı

- **Hazır kod:** Ders kapsamında sağlanan `kod/bls_seri.c`, `ortak/bench.h` ve `kod/*.py` yardımcı araçları değiştirilmeden referans ve değerlendirme amacıyla kullanılmıştır.
- **Yapay zekâ araçları:** `kod/bls_paralel.c` dosyasındaki OpenMP pragmalarının (`declare reduction`, iç içe `parallel for`) sözdizimi doğrulaması, Python `matplotlib` performans grafik betikleri (`sekil/*.py`) ve `RAPOR.md` tablo düzenlemelerinde üretken yapay zekâ asistanından (Gemini) yararlanılmış; tüm kod ve ölçüm çıktıları grup üyeleri tarafından derlenip doğrulanmıştır.
