import os
import csv
import pickle
import mimetypes
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from googleapiclient.discovery import build
import base64

FILES_FOLDER = "files"
POSTER_FILE = "files/poster.jpeg"  # ✏️ Ganti dengan nama file postermu


# ✏️ Edit template email di sini
def buat_isi_email(nama_sekolah):
    return f"""Selamat siang, Bapak/Ibu Guru {nama_sekolah}.

Perkenalkan, saya Alexius Artha selaku Humas Matemacinta Universitas Sanata Dharma.

Matemacinta merupakan rangkaian kegiatan lomba Matematika tahunan kami. Pada tahun ini, kami menghadirkan Kompetisi Analitik (Ajang Ngulik Angka, Logika, dan Trik Hitung) 2026. Kompetisi ini bertujuan untuk menjadi wadah bagi siswa-siswi dalam mengembangkan potensi intelektual, kreativitas dalam pemecahan masalah, serta kemampuan di bidang Matematika. Selain kompetisi, rangkaian kegiatan ini juga dilengkapi dengan sesi seminar yang inspiratif.

Sehubungan dengan hal tersebut, kami mengundang siswa-siswi {nama_sekolah} untuk turut berpartisipasi dalam kompetisi Analitik 2026 dan mengirimkan delegasi terbaiknya.

Sebagai informasi lebih lanjut, berikut kami lampirkan poster perlombaan yang dapat dibagikan kepada siswa-siswi {nama_sekolah}.

Demikian undangan ini kami sampaikan. Besar harapan kami atas partisipasi siswa-siswi {nama_sekolah}. Atas perhatian dan kerja samanya, kami ucapkan terima kasih.

Hormat kami,
Alexius Artha
Humas Matemacinta 2026
"""


def buat_email(pengirim, penerima, subjek, isi, lampiran_paths):
    msg = MIMEMultipart()
    msg["From"] = pengirim
    msg["To"] = penerima
    msg["Subject"] = subjek
    msg.attach(MIMEText(isi, "plain"))

    for path in lampiran_paths:
        if not os.path.exists(path):
            print(f"  ⚠️  File tidak ditemukan: {path}, dilewati.")
            continue

        mime_type, _ = mimetypes.guess_type(path)
        mime_type = mime_type or "application/octet-stream"
        main_type, sub_type = mime_type.split("/", 1)

        with open(path, "rb") as f:
            part = MIMEBase(main_type, sub_type)
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f'attachment; filename="{os.path.basename(path)}"',
            )
            msg.attach(part)

    return msg


def kirim_email(service, pengirim, msg):
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    service.users().messages().send(userId="me", body={"raw": raw}).execute()


def cari_lampiran(nama_sekolah):
    lampiran = []

    # File undangan khusus per sekolah
    ekstensi = [".pdf", ".jpg", ".jpeg", ".png", ".docx"]
    for ext in ekstensi:
        path = os.path.join(FILES_FOLDER, f"{nama_sekolah}{ext}")
        if os.path.exists(path):
            lampiran.append(path)

    # Poster sama untuk semua sekolah
    if os.path.exists(POSTER_FILE):
        lampiran.append(POSTER_FILE)

    return lampiran


def verifikasi_semua_file(daftar):
    """Cek semua file sebelum mulai kirim. Return False kalau ada yang kurang."""
    print("🔍 Verifikasi file sebelum pengiriman...\n")
    ada_masalah = False

    # Cek poster dulu
    if not os.path.exists(POSTER_FILE):
        print(f"  ❌ Poster tidak ditemukan: {POSTER_FILE}")
        ada_masalah = True
    else:
        print(f"  ✅ Poster ditemukan: {POSTER_FILE}")

    # Cek undangan per sekolah
    for row in daftar:
        nama_sekolah = row["nama_sekolah"].strip()
        ekstensi = [".pdf", ".jpg", ".jpeg", ".png", ".docx"]
        ditemukan = False
        for ext in ekstensi:
            path = os.path.join(FILES_FOLDER, f"{nama_sekolah}{ext}")
            if os.path.exists(path):
                print(f"  ✅ Undangan ditemukan: {path}")
                ditemukan = True
                break
        if not ditemukan:
            print(f"  ❌ Undangan tidak ditemukan untuk: {nama_sekolah}")
            ada_masalah = True

    print()
    return not ada_masalah


def main():
    # Load credentials
    if not os.path.exists("token.pickle"):
        print("❌ Belum autentikasi! Jalankan dulu: python authenticate.py")
        return

    with open("token.pickle", "rb") as token:
        creds = pickle.load(token)

    service = build("gmail", "v1", credentials=creds)

    # Ambil info pengirim
    profile = service.users().getProfile(userId="me").execute()
    pengirim = profile["emailAddress"]
    print(f"📧 Mengirim dari: {pengirim}\n")

    # ✏️ Ganti subjek email di sini
    SUBJEK = "Undangan Lomba dan Webinar Matemacinta 2026"

    # Baca CSV
    if not os.path.exists("daftar.csv"):
        print("❌ File daftar.csv tidak ditemukan!")
        return

    with open("daftar.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter=";")
        daftar = list(reader)

    print(f"📋 Total sekolah: {len(daftar)}\n")

    # ⚡ VERIFIKASI SEMUA FILE DULU SEBELUM KIRIM
    if not verifikasi_semua_file(daftar):
        print("🚫 Pengiriman dibatalkan! Lengkapi file yang kurang dulu.\n")
        return

    print("✅ Semua file lengkap! Mulai pengiriman...\n")

    berhasil = 0
    gagal = 0

    for i, row in enumerate(daftar, 1):
        nama_sekolah = row["nama_sekolah"].strip()
        email_penerima = row["email"].strip()

        print(f"[{i}/{len(daftar)}] Mengirim ke {nama_sekolah} ({email_penerima})...")

        lampiran = cari_lampiran(nama_sekolah)
        isi = buat_isi_email(nama_sekolah)
        msg = buat_email(pengirim, email_penerima, SUBJEK, isi, lampiran)

        try:
            kirim_email(service, pengirim, msg)
            print(f"  ✅ Berhasil! Lampiran: {[os.path.basename(l) for l in lampiran]}")
            berhasil += 1
        except Exception as e:
            print(f"  ❌ Gagal: {e}")
            gagal += 1

    print(f"\n🎉 Selesai! Berhasil: {berhasil} | Gagal: {gagal}")


if __name__ == "__main__":
    main()
