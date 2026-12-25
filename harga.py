"""Cek harga pangan: dari harga bulanan WFP menjadi tabel peluang, rapor uji mundur, dan catatan peringatan.

    python harga.py                          unduh data terbaru, lalu perbarui docs/data.js dan catatan/
    python harga.py harga.csv pasar.csv      sama, tetapi memakai berkas yang sudah diunduh
"""
import json
import sys
from pathlib import Path

import pandas as pd

SINI = Path(__file__).resolve().parent
WFP = "https://data.humdata.org/dataset/72cc0659-142b-41af-821a-cb981a852617/resource/"
URL_HARGA = WFP + "2c0e732c-1d93-4366-8f19-0397064ac5d7/download/wfp_food_prices_idn.csv"
URL_PASAR = WFP + "9d52640e-1fa7-4546-912b-819cb3ace91b/download/wfp_markets_idn.csv"

BAHAN = {  # nama di data WFP: nama di proyek ini
    "Onions (shallot, medium)": "bawang merah",
    "Garlic (medium)": "bawang putih",
    "Eggs": "telur ayam",
    "Meat (chicken)": "daging ayam",
    "Rice (medium quality)": "beras medium",
    "Sugar (local)": "gula pasir",
    "Meat (beef, first quality)": "daging sapi",
}
BERGEJOLAK = ["bawang merah", "bawang putih", "telur ayam", "daging ayam"]  # yang lain jarang bergerak 10% sebulan
LABEL = ["murah", "wajar", "mahal"]
LONJAKAN = 0.10            # naik (atau turun) lebih dari ini disebut melonjak (atau anjlok)
JUMLAH_DITANDAI = 20       # kota yang diberi peringatan per bahan per bulan
MIN_KOTA = 60              # bulan dengan data lebih sedikit dari ini dilewati
UJI = pd.period_range("2024-12", "2026-11", freq="M")  # dibekukan; bulan sesudahnya dinilai lewat catatan/


# ---------- data ----------
def nama_kota(admin2, admin1):
    a, p = admin2.title(), admin1.title().replace("Dki", "DKI").replace("Daerah Istimewa", "DI")
    a = "Kab. Kotabaru" if a == "Kota Baru" else a if a.startswith("Kota ") else f"Kab. {a}"
    return f"{a}, {p}"


def baca(sumber_harga=URL_HARGA, sumber_pasar=URL_PASAR):
    """Harga bulanan per kota dan bahan (Rp/kg): rata-rata pasar yang didata di kota itu."""
    pasar = pd.read_csv(sumber_pasar)
    pasar = pasar[pasar.market != "National Average"]
    kota = {m: nama_kota(a2, a1) for m, a2, a1 in zip(pasar.market_id, pasar.admin2, pasar.admin1)}
    h = pd.read_csv(sumber_harga, usecols=["date", "market_id", "commodity", "price"])
    h = h[h.commodity.isin(BAHAN) & h.market_id.isin(kota) & (h.date >= "2020")]
    h = h.assign(bulan=pd.PeriodIndex(h.date.str[:7], freq="M"), bahan=h.commodity.map(BAHAN), kota=h.market_id.map(kota))
    return h.groupby(["bulan", "bahan", "kota"]).price.mean().round().rename("harga").reset_index()


def tabel(harga, bahan):
    """Baris = bulan, kolom = kota. Bulan tanpa data tetap diberi baris, supaya 'bulan depan' tidak melompat."""
    t = harga[harga.bahan == bahan].pivot(index="bulan", columns="kota", values="harga")
    return t.reindex(pd.period_range(t.index.min(), harga.bulan.max(), freq="M"))


# ---------- aturan satu angka ----------
def harga_biasa(t):
    """Nilai tengah 12 bulan terakhir di kota yang sama (minimal 8 bulan ada datanya)."""
    return t.rolling(12, min_periods=8).median()


def posisi(t):
    """Satu angka yang dipakai semua bagian: seberapa jauh harga dari harga biasa pada bulan sebelumnya."""
    return t / harga_biasa(t).shift(1) - 1


def kejadian(t, jarak=1):
    """Semua kejadian yang kelanjutannya sudah diketahui: posisi harga, lalu perubahannya `jarak` bulan kemudian."""
    q = pd.DataFrame({"posisi": posisi(t).unstack(), "ubah": (t.shift(-jarak) / t - 1).unstack()})
    return q.dropna().reset_index(names=["kota", "bulan"])


def batas(p):
    """Murah = seperlima kejadian terendah, mahal = seperlima tertinggi, dan selisihnya paling sedikit 5%."""
    return min(p.quantile(0.2), -0.05), max(p.quantile(0.8), 0.05)


def beri_label(p, garis):
    return pd.cut(p, [-float("inf"), *garis, float("inf")], labels=LABEL)


def peluang(q, garis):
    """Dari kejadian dengan label yang sama, berapa bagian yang kemudian naik atau turun lebih dari 10%."""
    g = q.assign(naik=q.ubah > LONJAKAN, turun=q.ubah < -LONJAKAN).groupby(beri_label(q.posisi, garis), observed=False)
    return g[["naik", "turun"]].mean().assign(kejadian=g.size(), bulan=g.bulan.nunique())


# ---------- uji mundur ----------
def uji_mundur(t, jarak=1):
    """Ulangi keadaan tiap bulan: hitung batas dan peluang dari masa lalunya saja, lalu cocokkan dengan kenyataan."""
    q, hasil = kejadian(t, jarak), []
    for bulan in UJI[:-jarak]:
        dulu, kini = q[q.bulan + jarak <= bulan], q[q.bulan == bulan]
        if len(kini) < MIN_KOTA:
            continue
        garis = batas(dulu.posisi)
        label = beri_label(kini.posisi, garis)
        ramal = peluang(dulu, garis).loc[label]
        hasil.append(kini.assign(
            label=label, ramal_naik=ramal.naik.values, ramal_turun=ramal.turun.values,
            naik=kini.ubah > LONJAKAN, turun=kini.ubah < -LONJAKAN,
            tanda_naik=kini.posisi.rank(method="first") <= JUMLAH_DITANDAI,
            tanda_turun=kini.posisi.rank(method="first", ascending=False) <= JUMLAH_DITANDAI))
    return pd.concat(hasil, ignore_index=True)


# ---------- catatan langsung ----------
def bulan_dasar(t):
    return t.index[t.notna().sum(axis=1) >= MIN_KOTA][-1]


def buat_catatan(harga, hari_ini, folder):
    """Simpan peringatan untuk bulan yang belum dimulai. Catatan yang sudah ada tidak pernah ditulis ulang."""
    target = hari_ini.to_period("M") + 1
    berkas = folder / f"{target}.csv"
    if berkas.exists():
        return berkas
    isi = []
    for bahan in BERGEJOLAK:
        t = tabel(harga, bahan)
        dasar = bulan_dasar(t)
        p = posisi(t).loc[dasar].dropna()
        q = kejadian(t, (target - dasar).n)
        garis = batas(q.posisi)
        label = beri_label(p, garis)
        isi.append(pd.DataFrame({
            "dicatat": hari_ini.date(), "bulan_dasar": dasar, "bahan": bahan, "kota": p.index,
            "harga_dasar": t.loc[dasar, p.index].values, "posisi": p.round(4).values, "label": label.values,
            "peluang_naik": peluang(q, garis).naik.loc[label].round(3).values,
            "ditandai": (p.rank(method="first") <= JUMLAH_DITANDAI).values}))
    pd.concat(isi).to_csv(berkas, index=False)
    return berkas


def nilai_catatan(harga, folder):
    """Cocokkan tiap catatan dengan harga bulan targetnya. Yang datanya belum terbit diberi hasil None."""
    semua = []
    for berkas in sorted(folder.glob("????-??.csv")):
        c = pd.read_csv(berkas)
        nyata = harga[harga.bulan == pd.Period(berkas.stem, "M")].set_index(["bahan", "kota"]).harga
        c["naik"] = pd.MultiIndex.from_frame(c[["bahan", "kota"]]).map(nyata.get) / c.harga_dasar - 1
        rinci = {}
        for bahan, b in c.groupby("bahan", sort=False):
            ada = b.dropna(subset=["naik"])
            kena, tanda = ada.naik > LONJAKAN, ada.ditandai
            hasil = None if len(ada) < MIN_KOTA else [int(kena[tanda].sum()), int(tanda.sum()), int(kena.sum()), len(ada)]
            rinci[bahan] = {"dasar": b.bulan_dasar.iloc[0], "kota": sorted(b.kota[b.ditandai]), "hasil": hasil}
        semua.append({"target": berkas.stem, "dicatat": c.dicatat.iloc[0], "bahan": rinci})
    return semua


# ---------- aplikasi ----------
def data_aplikasi(harga, catatan):
    bulat = lambda s: [None if pd.isna(x) else int(x) for x in s]
    kota = sorted(harga.kota.unique(), key=lambda k: k.split(", ")[::-1])
    isi = {"sampai": str(bulan_dasar(tabel(harga, BERGEJOLAK[0]))), "kota": kota, "tanda": JUMLAH_DITANDAI, "bahan": {}, "uji": {}, "catatan": catatan}
    for bahan in BAHAN.values():
        t = tabel(harga, bahan).reindex(columns=kota)
        q = kejadian(t)
        garis = batas(q.posisi)
        p = peluang(q, garis)
        akhir = t.loc[:isi["sampai"]].iloc[-24:]
        isi["bulan"] = [str(b) for b in akhir.index]
        isi["bahan"][bahan] = {
            "batas": [round(g, 3) for g in garis],
            "peluang": {l: [int(r.kejadian), int(r.bulan), round(r.naik, 4), round(r.turun, 4)] for l, r in p.iterrows()},
            "biasa": bulat(harga_biasa(t).loc[isi["sampai"]].round()),
            "harga": [bulat(akhir[k]) for k in kota]}
        r = uji_mundur(tabel(harga, bahan))
        isi["uji"][bahan] = {  # "semua kota" dirata-ratakan per bulan, karena yang ditandai juga sama banyak tiap bulan
            "bulan": r.bulan.nunique(),
            **{arah: [round(r[arah][r["tanda_" + arah]].mean(), 4), round(r.groupby("bulan")[arah].mean().mean(), 4)] for arah in ("naik", "turun")},
            "label": {l: [len(g), *(round(g[k].mean(), 4) for k in ("ramal_naik", "naik", "ramal_turun", "turun"))]
                      for l, g in r.groupby("label", observed=True)}}
    return isi


def main(*sumber):
    harga = baca(*sumber)
    if set(harga.bahan) != set(BAHAN.values()) or harga.kota.nunique() < MIN_KOTA:
        sys.exit("Data WFP tidak lengkap. Tidak ada berkas yang diubah.")
    (SINI / "catatan").mkdir(exist_ok=True)
    buat_catatan(harga, pd.Timestamp.now(tz="Asia/Jakarta").tz_localize(None), SINI / "catatan")
    isi = data_aplikasi(harga, nilai_catatan(harga, SINI / "catatan"))
    (SINI / "docs" / "data.js").write_text("const DATA = " + json.dumps(isi, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
    print(f"Data sampai {isi['sampai']}, {len(isi['kota'])} kota, {len(isi['catatan'])} catatan.")


if __name__ == "__main__":
    main(*sys.argv[1:])
