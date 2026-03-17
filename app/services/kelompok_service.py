import logging
import math

from app.models.tahun_masuk import TahunMasuk
from app.models.mahasiswa import Mahasiswa
from app.models.nilai_matkul_mahasiswa import NilaiMatkulMahasiswa
from app.models.kelompok import Kelompok
from app.models.kelompokMahasiswa import KelompokMahasiswa

logger = logging.getLogger("KelompokService")


class KelompokTools:

    def __init__(self, db):
        self.db = db

    # ===============================
    # Ambil mahasiswa
    # ===============================

    def get_mahasiswa(self, angkatan, prodi_id):

        tahun_masuk = self.db.query(TahunMasuk).filter(
            TahunMasuk.id == angkatan
        ).first()

        if not tahun_masuk:
            return []

        tahun = tahun_masuk.Tahun_Masuk

        mahasiswa = self.db.query(Mahasiswa).filter(
            Mahasiswa.angkatan == tahun,
            Mahasiswa.prodi_id == prodi_id
        ).all()

        data = []

        for m in mahasiswa:

            data.append({
                "id": m.id,
                "user_id": m.user_id,
                "nim": m.nim,
                "nama": m.nama
            })

        return data

    # ===============================
    # Hitung rata nilai
    # ===============================

    def hitung_rata_nilai(self, mahasiswa_id, semester_list):

        nilai = self.db.query(NilaiMatkulMahasiswa).filter(
            NilaiMatkulMahasiswa.mahasiswa_id == mahasiswa_id,
            NilaiMatkulMahasiswa.semester.in_(semester_list)
        ).all()

        if not nilai:
            return 0

        nums = [float(n.nilai_angka) for n in nilai if n.nilai_angka]

        return round(sum(nums) / len(nums), 2)

    # ===============================
    # Buat kelompok
    # ===============================

    def buat_kelompok_seimbang(self, data, size=5):

        data.sort(key=lambda x: x["rata_nilai"], reverse=True)

        jumlah_kelompok = math.ceil(len(data) / size)

        kelompok = [[] for _ in range(jumlah_kelompok)]

        idx = 0
        step = 1

        for m in data:

            kelompok[idx].append(m)

            idx += step

            if idx == jumlah_kelompok:

                idx = jumlah_kelompok - 1
                step = -1

            elif idx == -1:

                idx = 0
                step = 1

        return kelompok

    # ===============================
    # Simpan ke database
    # ===============================

    def simpan_kelompok(self, hasil_kelompok, kpa_id, prodi_id, tm_id, tahun_ajaran_id):

        for k in hasil_kelompok:

            kelompok = Kelompok(
                nomor_kelompok=f"Kelompok {k['kelompok']}",
                KPA_id=kpa_id,
                prodi_id=prodi_id,
                TM_id=tm_id,
                tahun_ajaran_id=tahun_ajaran_id,
                status="Aktif"
            )

            self.db.add(kelompok)
            self.db.commit()
            self.db.refresh(kelompok)

            for member in k["members"]:

                mahasiswa = self.db.query(Mahasiswa).filter(
                    Mahasiswa.nim == member["nim"]
                ).first()

                if not mahasiswa:
                    continue

                anggota = KelompokMahasiswa(
                    kelompok_id=kelompok.id,
                    user_id=mahasiswa.user_id
                )

                self.db.add(anggota)

            self.db.commit()