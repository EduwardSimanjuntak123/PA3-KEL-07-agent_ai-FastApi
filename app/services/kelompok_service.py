import logging
import math
from openai import OpenAI

from app.db.session import SessionLocal
from app.models.tahun_masuk import TahunMasuk
from app.models.mahasiswa import Mahasiswa
from app.models.nilai_matkul_mahasiswa import NilaiMatkulMahasiswa
from app.models.kelompok import Kelompok
from app.models.kelompokMahasiswa import KelompokMahasiswa

# =====================================================
# LOGGING
# =====================================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("KelompokService")

client = OpenAI()

ai_cache = {}

# =====================================================
# SERVICE
# =====================================================

class KelompokService:

    def generate(self, angkatan, prodi_id, kategori_pa):

        logger.info(f"START GENERATE | Angkatan={angkatan}")

        db = SessionLocal()

        try:

            # =====================================================
            # 1. AMBIL TAHUN MASUK
            # =====================================================

            tahun_masuk = db.query(TahunMasuk).filter(
                TahunMasuk.id == angkatan
            ).first()

            if not tahun_masuk:
                logger.error("Tahun masuk tidak ditemukan")
                return []

            tahun = tahun_masuk.Tahun_Masuk

            # =====================================================
            # 2. AMBIL DATA MAHASISWA
            # =====================================================

            mahasiswa = db.query(Mahasiswa).filter(
                Mahasiswa.angkatan == tahun,
                Mahasiswa.prodi_id == prodi_id
            ).all()

            logger.info(f"Mahasiswa ditemukan: {len(mahasiswa)}")

            if not mahasiswa:
                return []

            semester_list = get_semester_by_pa(kategori_pa)

            # =====================================================
            # 3. HITUNG NILAI MAHASISWA
            # =====================================================

            data_mahasiswa = []

            for m in mahasiswa:

                rata = hitung_rata_nilai(db, m.user_id, semester_list)

                nilai_semester = get_nilai_per_semester(
                    db,
                    m.user_id,
                    semester_list
                )

                data_mahasiswa.append({
                    "id": m.id,
                    "user_id": m.user_id,
                    "nim": m.nim,
                    "nama": m.nama,
                    "rata_nilai": rata,
                    "nilai_per_semester": nilai_semester
                })

            # =====================================================
            # 4. HITUNG RATA KELAS
            # =====================================================

            rata_kelas = hitung_rata_kelas(data_mahasiswa)

            # =====================================================
            # 5. BUAT KELOMPOK SEIMBANG
            # =====================================================

            kelompok_python = buat_kelompok_seimbang(data_mahasiswa, 5)

            hasil_kelompok = []

            nomor = 1

            for k in kelompok_python:

                members = []

                for m in k:

                    members.append({
                        "nim": m["nim"],
                        "nama": m["nama"],
                        "gender": prediksi_gender(m["nama"]),
                        "rata_nilai_semester": m["rata_nilai"],
                        "nilai_per_semester": m["nilai_per_semester"]
                    })

                rata_kelompok = hitung_rata_kelompok(members)

                valid = validasi_kelompok(rata_kelompok, rata_kelas)

                # =====================================================
                # ANALISIS AI
                # =====================================================

                alasan = analisis_ai(
                    rata_kelas,
                    rata_kelompok,
                    members
                )

                hasil_kelompok.append({
                    "kelompok": nomor,
                    "rata_kelompok": rata_kelompok,
                    "rata_kelas": rata_kelas,
                    "valid_keseimbangan": valid,
                    "alasan": alasan,
                    "members": members
                })

                nomor += 1
                
            # =====================================================
            # Hapus DATABASE bair clear dulu
            # =====================================================
            db.query(Kelompok).filter(
            Kelompok.prodi_id == prodi_id,
            Kelompok.KPA_id == kategori_pa,
            Kelompok.TM_id == angkatan,
            Kelompok.tahun_ajaran_id == 1
            ).delete()

            db.commit()
            # =====================================================
            # SIMPAN DATABASE
            # =====================================================

            simpan_kelompok_db(
                db,
                hasil_kelompok,
                kategori_pa,
                prodi_id,
                angkatan,
                1
            )

            logger.info("GENERATE SELESAI")

            return hasil_kelompok

        except Exception as e:

            logger.error(str(e), exc_info=True)

            return []

        finally:

            db.close()


# =====================================================
# HELPER FUNCTION
# =====================================================

def get_semester_by_pa(kategori_pa):

    mapping = {
        1: [1],
        2: [1,2,3],
        3: [1,2,3,4,5]
    }

    return mapping.get(kategori_pa, [])


def hitung_rata_nilai(db, mahasiswa_id, semester_list):

    nilai = db.query(NilaiMatkulMahasiswa).filter(
        NilaiMatkulMahasiswa.mahasiswa_id == mahasiswa_id,
        NilaiMatkulMahasiswa.semester.in_(semester_list)
    ).all()

    if not nilai:
        return 0

    nums = [float(n.nilai_angka) for n in nilai if n.nilai_angka]

    return round(sum(nums) / len(nums), 2)


def get_nilai_per_semester(db, mahasiswa_id, semester_list):

    nilai = db.query(NilaiMatkulMahasiswa).filter(
        NilaiMatkulMahasiswa.mahasiswa_id == mahasiswa_id,
        NilaiMatkulMahasiswa.semester.in_(semester_list)
    ).all()

    hasil = {s: None for s in semester_list}

    for n in nilai:
        hasil[n.semester] = float(n.nilai_angka)

    return hasil


def hitung_rata_kelas(data):

    if not data:
        return 0

    total = sum(m["rata_nilai"] for m in data)

    return round(total / len(data), 2)


def hitung_rata_kelompok(members):

    total = sum(m["rata_nilai_semester"] for m in members)

    return round(total / len(members), 2)


def validasi_kelompok(rata_kelompok, rata_kelas, toleransi=5):

    return abs(rata_kelompok - rata_kelas) <= toleransi


def prediksi_gender(nama):

    wanita = ["sri","dewi","putri","wati","sari","melati"]

    nama = nama.lower()

    return "Wanita" if any(w in nama for w in wanita) else "Pria"


def buat_kelompok_seimbang(data, size=5):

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


def analisis_ai(rata_kelas, rata_kelompok, members):

    nilai_list = [m["rata_nilai_semester"] for m in members]

    cache_key = str(sorted(nilai_list))

    if cache_key in ai_cache:
        return ai_cache[cache_key]

    try:

        prompt = f"""
Rata-rata kelas: {rata_kelas}
Rata-rata kelompok: {rata_kelompok}
Nilai anggota: {nilai_list}

Jelaskan singkat (1 kalimat) mengapa kelompok ini seimbang secara akademik.
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role":"user","content":prompt}],
            temperature=0.2,
            max_tokens=60
        )

        alasan = response.choices[0].message.content

        ai_cache[cache_key] = alasan

        return alasan

    except Exception:

        return "Kelompok memiliki distribusi nilai yang cukup seimbang."


def simpan_kelompok_db(db, hasil_kelompok, kpa_id, prodi_id, tm_id, tahun_ajaran_id):

    for k in hasil_kelompok:

        kelompok = Kelompok(
            nomor_kelompok=f"Kelompok {k['kelompok']}",
            KPA_id=kpa_id,
            prodi_id=prodi_id,
            TM_id=tm_id,
            tahun_ajaran_id=tahun_ajaran_id,
            status="Aktif"
        )

        db.add(kelompok)
        db.commit()
        db.refresh(kelompok)

        for member in k["members"]:

            mahasiswa = db.query(Mahasiswa).filter(
                Mahasiswa.nim == member["nim"]
            ).first()

            if not mahasiswa:
                continue

            anggota = KelompokMahasiswa(
                kelompok_id=kelompok.id,
                user_id=mahasiswa.user_id
            )

            db.add(anggota)

        db.commit()