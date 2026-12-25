"""Pengecekan kecil untuk harga.py. Jalankan: python test_harga.py"""
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import harga as H

acak = np.random.default_rng(1)
BULAN = pd.period_range("2022-01", "2026-11", freq="M")
KOTA = [f"Kota {i:02d}, Provinsi" for i in range(70)]


def harga_buatan():
    """Harga acak 70 kota untuk semua bahan, bentuknya sama dengan keluaran baca()."""
    isi = []
    for bahan in H.BAHAN.values():
        t = pd.DataFrame(30000 * np.exp(acak.normal(0, 0.12, (len(BULAN), len(KOTA)))), index=BULAN, columns=KOTA).round()
        isi.append(t.rename_axis("bulan").reset_index().melt("bulan", var_name="kota", value_name="harga").assign(bahan=bahan))
    return pd.concat(isi, ignore_index=True)


# 1. Posisi dihitung terhadap 12 bulan sebelumnya, bulan ini tidak ikut.
t = pd.DataFrame({"A": [100.0] * 12 + [130.0], "B": [100.0] * 12 + [80.0]}, index=BULAN[:13])
assert np.allclose(H.posisi(t).iloc[-1], [0.30, -0.20])
assert H.posisi(t).iloc[:8].isna().all().all()  # belum ada 8 bulan sebelumnya

# 2. Selisih di bawah 5% selalu "wajar", walaupun bahannya sangat stabil.
assert H.batas(pd.Series(np.linspace(-0.01, 0.01, 50))) == (-0.05, 0.05)
assert list(H.beri_label(pd.Series([-0.2, -0.05, 0.0, 0.05, 0.2]), (-0.05, 0.05))) == ["murah", "murah", "wajar", "wajar", "mahal"]

# 3. Peluang dihitung per label.
q = pd.DataFrame({"kota": "A", "bulan": BULAN[:4], "posisi": [-0.2, -0.2, 0.0, 0.2], "ubah": [0.2, 0.0, 0.05, -0.3]})
p = H.peluang(q, (-0.05, 0.05))
assert p.naik.tolist() == [0.5, 0.0, 0.0] and p.turun.tolist() == [0.0, 0.0, 1.0] and p.kejadian.tolist() == [2, 1, 1]

# 4. Uji mundur tidak mengintip masa depan: mengacak harga setelah Des 2025 tidak mengubah ramalan sampai bulan itu.
harga = harga_buatan()
t = H.tabel(harga, "telur ayam")
rusak = t.copy()
rusak.loc["2026-01":] *= acak.uniform(0.5, 2, rusak.loc["2026-01":].shape)
a, b = (r[r.bulan <= "2025-12"].drop(columns=["ubah", "naik", "turun"]) for r in (H.uji_mundur(t), H.uji_mundur(rusak)))
pd.testing.assert_frame_equal(a, b)

with tempfile.TemporaryDirectory() as folder:
    folder = Path(folder)
    # 5. Catatan menargetkan bulan yang belum dimulai, menandai JUMLAH_DITANDAI kota per bahan, dan tidak pernah ditulis ulang.
    berkas = H.buat_catatan(harga, pd.Timestamp("2026-12-25"), folder)
    c = pd.read_csv(berkas)
    assert berkas.name == "2027-01.csv" and (c.groupby("bahan").ditandai.sum() == H.JUMLAH_DITANDAI).all()
    isi = berkas.read_text()
    H.buat_catatan(harga.assign(harga=1.0), pd.Timestamp("2026-12-31"), folder)
    assert berkas.read_text() == isi

    # 6. Sebelum data bulan targetnya terbit hasilnya kosong. Sesudahnya dihitung dari kenyataan.
    assert H.nilai_catatan(harga, folder)[0]["bahan"]["telur ayam"]["hasil"] is None
    naik_semua = c.ditandai | c.kota.eq(KOTA[0]) & ~c.ditandai
    baru = pd.DataFrame({"bulan": pd.Period("2027-01", "M"), "bahan": c.bahan, "kota": c.kota, "harga": c.harga_dasar * np.where(naik_semua, 1.2, 1.05)})
    for bahan, b in H.nilai_catatan(pd.concat([harga, baru]), folder)[0]["bahan"].items():
        assert b["hasil"] == [H.JUMLAH_DITANDAI, H.JUMLAH_DITANDAI, int(naik_semua[c.bahan == bahan].sum()), 70]

print("Semua pengecekan lolos.")
