import json
import os

# Path otomatis mengarah ke src/data.json
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data.json")

DEFAULT_DATA = {
    "info_homestay": {},
    "cek_ketersediaan": [],
    "pemesanan": [],
    "komplain": [],
    "rating": [],
}


def _baca_semua_data():
  """Membaca seluruh isi src/data.json."""
  if not os.path.exists(DATA_FILE):
    return DEFAULT_DATA.copy()
  with open(DATA_FILE, "r", encoding="utf-8") as f:
    return json.load(f)


def _simpan_semua_data(data):
  """Menyimpan seluruh data kembali ke src/data.json."""
  with open(DATA_FILE, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)


# --- MENU 1-6: Info Homestay ---
def ambil_info(kunci):
  """Mengambil teks info berdasarkan kunci: profil, fasilitas, harga, kamar, lokasi, kontak."""
  data = _baca_semua_data()
  return data.get("info_homestay", {}).get(kunci, "Data belum tersedia.")


# --- MENU 7: Cek Ketersediaan ---
def simpan_cek_ketersediaan(user_id, username, tgl_mulai, tgl_selesai):
  data = _baca_semua_data()
  data.setdefault("cek_ketersediaan", []).append({
      "user_id": user_id,
      "username": username,
      "tanggal_mulai": tgl_mulai,
      "tanggal_selesai": tgl_selesai,
      "status": "Menunggu Konfirmasi",
  })
  _simpan_semua_data(data)


# --- MENU 8: Pemesanan ---
def simpan_pemesanan(user_id, username, nama, wa, tanggal, jenis_sewa):
  data = _baca_semua_data()
  data.setdefault("pemesanan", []).append({
      "user_id": user_id,
      "username": username,
      "nama": nama,
      "no_wa": wa,
      "tanggal": tanggal,
      "jenis_sewa": jenis_sewa,
      "status": "Menunggu Konfirmasi",
  })
  _simpan_semua_data(data)


# --- MENU 9: Komplain ---
def simpan_komplain(user_id, username, pesan_komplain):
  data = _baca_semua_data()
  data.setdefault("komplain", []).append({
      "user_id": user_id,
      "username": username,
      "pesan": pesan_komplain,
      "status": "Belum Ditangani",
  })
  _simpan_semua_data(data)


# --- MENU 10: Rating Kepuasan ---
def simpan_rating(user_id, username, nilai_rating, ulasan):
  data = _baca_semua_data()
  data.setdefault("rating", []).append({
      "user_id": user_id,
      "username": username,
      "rating": nilai_rating,
      "ulasan": ulasan,
  })
  _simpan_semua_data(data)
