import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

CSV_YOLU = "sonuc/olcumler.csv"
CIKTI_KLASOR = "sekil"
os.makedirs(CIKTI_KLASOR, exist_ok=True)

df = pd.read_csv(CSV_YOLU)
df = df[df["dogru"] == 1].copy()

# Seri referans sürelerini al
seri_df = df[df["yontem"] == "seri"].set_index("girdi")["sure_s"].to_dict()

girdiler = ["G1-ffi.lcb", "G2-karisik.lcb", "G3-uzun.lcb"]
basliklar = ["G1-ffi (64 Kısa Yıldız)", "G2-karisik (8 Karışık Yıldız)", "G3-uzun (1 Uzun Yıldız)"]

# 1. Hızlanma (Speedup) ve Verimlilik (Efficiency) Grafikleri
fig, axes = plt.subplots(2, 3, figsize=(16, 9))

for idx, (girdi, baslik) in enumerate(zip(girdiler, basliklar)):
    alt = df[(df["girdi"] == girdi) & (df["yontem"] != "seri") & (df["places"] == "cores") & (df["bind"] == "close")]
    t_seri = seri_df.get(girdi, None)
    if t_seri is None or alt.empty:
        continue

    ax_s = axes[0, idx]
    ax_e = axes[1, idx]

    for yontem, grup in alt.groupby("yontem"):
        grup = grup.sort_values("p")
        p = grup["p"].values
        s = t_seri / grup["sure_s"].values
        e = s / p

        ax_s.plot(p, s, marker="o", linewidth=2, label=yontem)
        ax_e.plot(p, e, marker="s", linewidth=2, label=yontem)

    p_maks = alt["p"].max()
    p_ideal = np.arange(1, p_maks + 1)
    ax_s.plot(p_ideal, p_ideal, "k--", alpha=0.5, label="İdeal (S = p)")
    ax_e.axhline(1.0, color="k", linestyle="--", alpha=0.5, label="İdeal (E = 1.0)")

    ax_s.set_title(f"{baslik}\nHızlanma (Speedup)")
    ax_s.set_xlabel("Thread Sayısı (p)")
    ax_s.set_ylabel("Hızlanma S = T_seri / T_p")
    ax_s.grid(True, alpha=0.3)
    ax_s.legend(fontsize=8)

    ax_e.set_title("Paralel Verimlilik (E = S / p)")
    ax_e.set_xlabel("Thread Sayısı (p)")
    ax_e.set_ylabel("Verimlilik (E)")
    ax_e.set_ylim(0, 1.15)
    ax_e.grid(True, alpha=0.3)
    ax_e.legend(fontsize=8)

plt.tight_layout()
plt.savefig(f"{CIKTI_KLASOR}/hizlanma_verimlilik.png", dpi=200)
plt.close()

# 2. Karp-Flatt Seri Kesir (e) Analizi Grafiği
plt.figure(figsize=(9, 5))
for girdi, baslik in zip(girdiler, basliklar):
    alt = df[(df["girdi"] == girdi) & (df["yontem"] == "z4_hibrit") & (df["places"] == "cores") & (df["bind"] == "close")].sort_values("p")
    t_seri = seri_df.get(girdi, None)
    if t_seri is None or alt.empty:
        continue
    alt = alt[alt["p"] > 1]
    p = alt["p"].values
    s = t_seri / alt["sure_s"].values
    e_kf = ((1.0 / s) - (1.0 / p)) / (1.0 - (1.0 / p))
    plt.plot(p, e_kf, marker="^", linewidth=2, label=baslik)

plt.title("Karp–Flatt Deneysel Seri Kesir Analizi (z4_hibrit)")
plt.xlabel("Thread Sayısı (p)")
plt.ylabel("Seri Kesir (e)")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig(f"{CIKTI_KLASOR}/karp_flatt.png", dpi=200)
plt.close()

# 3. İ5 Donanım Topolojisi ve Thread Bağlama (cores vs threads / close vs spread)
topo_df = df[(df["yontem"] == "z4_hibrit") & (df["girdi"] == "G2-karisik.lcb")]
if not topo_df.empty:
    plt.figure(figsize=(9, 5))
    for (pl, bd), grup in topo_df.groupby(["places", "bind"]):
        grup = grup.sort_values("p")
        plt.plot(grup["p"], grup["sure_s"], marker="o", linewidth=2, label=f"places={pl}, bind={bd}")
    plt.title("Donanım Topolojisi Etkisi (G2-karisik.lcb)")
    plt.xlabel("Thread Sayısı (p)")
    plt.ylabel("Çalışma Süresi (s)")
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(f"{CIKTI_KLASOR}/topoloji_baglama.png", dpi=200)
    plt.close()

print("Grafikler başarıyla sekil/ klasörüne kaydedildi!")