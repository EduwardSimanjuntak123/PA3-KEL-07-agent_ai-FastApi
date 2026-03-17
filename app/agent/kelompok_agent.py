import json
import logging
import math  # <--- Tambahkan import ini

from openai import OpenAI
from sqlalchemy import func

from app.db.session import SessionLocal
from app.services.kelompok_service import KelompokTools
from app.models.kelompok import Kelompok
from app.models.nilai_matkul_mahasiswa import NilaiMatkulMahasiswa

logger = logging.getLogger("KelompokAgent")
client = OpenAI()

class KelompokAgent:

    def ambil_nilai_per_semester(self, db, mahasiswa_id):
        # ... (kode tidak berubah) ...
        hasil = {}
        for s in range(1, 6):
            nilai_list = db.query(NilaiMatkulMahasiswa).filter(
                NilaiMatkulMahasiswa.mahasiswa_id == mahasiswa_id,
                NilaiMatkulMahasiswa.semester == s
            ).all()
            if nilai_list:
                rata = sum([float(n.nilai_angka) for n in nilai_list]) / len(nilai_list)
                hasil[s] = rata
            else:
                hasil[s] = None
        return hasil

    def run(self, angkatan, prodi_id, kategori_pa):
        db = SessionLocal()
        tools = KelompokTools(db)

        try:
            logger.info("======================================")
            logger.info("AGENT START")
            logger.info("======================================")

            # ===== LOG PARAMETER MASUK =====
            logger.info("===== PARAMETER MASUK =====")
            logger.info(f"angkatan     : {angkatan}")
            logger.info(f"prodi_id     : {prodi_id}")
            logger.info(f"kategori_pa  : {kategori_pa}")

            # ===== HAPUS KELOMPOK LAMA =====
            logger.info("Menghapus kelompok lama...")
            db.query(Kelompok).filter(
                Kelompok.prodi_id == prodi_id,
                Kelompok.KPA_id == kategori_pa,
                Kelompok.TM_id == angkatan,
                Kelompok.tahun_ajaran_id == 1
            ).delete(synchronize_session=False)
            db.commit()
            logger.info("Kelompok lama berhasil dihapus")

            # ===== AMBIL DATA MAHASISWA =====
            mahasiswa = tools.get_mahasiswa(angkatan, prodi_id)
            logger.info("===== RAW DATA MAHASISWA =====")
            for m in mahasiswa:
                logger.info(json.dumps(m, indent=2, default=str))

            if not mahasiswa:
                logger.info("Tidak ada mahasiswa ditemukan")
                return []

            # ===== MAP SEMESTER BERDASARKAN KPA =====
            semester_map = {1: [1], 2: [1,2,3], 3: [1,2,3,4,5]}
            semester_list = semester_map.get(kategori_pa, [])
            logger.info(f"Semester yang dihitung: {semester_list}")

            # ===== HITUNG NILAI MAHASISWA =====
            data_mahasiswa = []
            logger.info("===== DATA NILAI MAHASISWA =====")

            for m in mahasiswa:
                # ambil nilai dari database
                nilai = self.ambil_nilai_per_semester(db, m["user_id"])
                m["nilai_per_semester"] = nilai

                logger.info(
                    f"{m.get('nim')} | {m.get('nama')} | "
                    f"S1:{nilai.get(1,'-')} "
                    f"S2:{nilai.get(2,'-')} "
                    f"S3:{nilai.get(3,'-')} "
                    f"S4:{nilai.get(4,'-')} "
                    f"S5:{nilai.get(5,'-')}"
                )

                # hitung rata-rata sesuai semester yang dihitung
                rata = tools.hitung_rata_nilai(m["user_id"], semester_list)
                logger.info(f"Rata nilai {m.get('nama')} = {rata}")

                data_mahasiswa.append({
                    "nim": m["nim"],
                    "nama": m["nama"],
                    "rata_nilai": rata
                })

            # ===== HITUNG UKURAN KELOMPOK (5-6 ORANG) =====
            # HAPUS LOGIKA AI UNTUK SIZE, GUNAKAN MATEMATIKA
            total_mahasiswa = len(data_mahasiswa)
            
            # Validasi minimal mahasiswa
            if total_mahasiswa < 5:
                logger.error(f"Jumlah mahasiswa ({total_mahasiswa}) kurang dari 5. Tidak dapat membentuk kelompok.")
                return []

            # Logika: Cari jumlah kelompok ideal agar rata-rata anggota 5-6
            # Target rata-rata = 5.5
            target_avg = 5.5
            num_groups = math.ceil(total_mahasiswa / target_avg)
            
            # Hitung ukuran kelompok berdasarkan jumlah kelompok yang dihitung
            size = math.ceil(total_mahasiswa / num_groups)

            # Clamp (batasi) ukuran agar tetap di range 5-6
            # Jika hasil hitungan < 5, paksa 5 (tapi akan ada sisa mahasiswa)
            # Jika hasil hitungan > 6, paksa 6 (tambah jumlah kelompok)
            if size < 5:
                size = 5
                # Jika dipaksa 5 tapi total mahasiswa sedikit, mungkin jumlah kelompok harus dikurangi
                # Tapi untuk kasus umum, kita biarkan tools handle distribusinya
            elif size > 6:
                size = 6
                # Jika terlalu besar, berarti jumlah kelompok harus ditambah
                num_groups = math.ceil(total_mahasiswa / 6)
                size = math.ceil(total_mahasiswa / num_groups)

            logger.info(f"Total Mahasiswa: {total_mahasiswa}")
            logger.info(f"Target Ukuran Kelompok: {size} (Range 5-6)")

            # ===== PEMBENTUKAN KELOMPOK =====
            # Pastikan data sudah valid (tidak ada rata_nilai None)
            for m in data_mahasiswa:
                if m["rata_nilai"] is None:
                    m["rata_nilai"] = 0  # atau bisa di-handle sesuai kebijakan

            # Panggil tools dengan size yang sudah dihitung
            kelompok = tools.buat_kelompok_seimbang(data_mahasiswa, size)

            logger.info("===== HASIL PEMBENTUKAN KELOMPOK =====")
            hasil = []
            nomor = 1
            for k in kelompok:
                logger.info(f"Kelompok {nomor}")
                for m in k:
                    logger.info(f"{m['nim']} | {m.get('nama')} | rata:{m['rata_nilai']}")
                hasil.append({"kelompok": nomor, "members": k})
                nomor += 1

            # ===== SIMPAN DATABASE =====
            logger.info("===== MENYIMPAN KE DATABASE =====")
            for k in hasil:
                logger.info(f"Kelompok {k['kelompok']} dengan {len(k['members'])} anggota")
            tools.simpan_kelompok(hasil, kategori_pa, prodi_id, angkatan, 1)
            logger.info("Database berhasil disimpan")

            # ===== HASIL FINAL =====
            logger.info("===== HASIL FINAL AGENT =====")
            logger.info(json.dumps(hasil, indent=2, default=str))

            logger.info("======================================")
            logger.info("AGENT FINISH")
            logger.info("======================================")

            return hasil

        except Exception as e:
            logger.error("ERROR DI AGENT")
            logger.error(str(e), exc_info=True)
            return []

        finally:
            db.close()