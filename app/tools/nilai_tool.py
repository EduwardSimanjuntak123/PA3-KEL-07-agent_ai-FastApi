from app.services.kelompok_service import (
    hitung_rata_nilai,
    get_nilai_per_semester,
    get_semester_by_pa
)
from app.db.session import SessionLocal

def hitung_data_nilai(mahasiswa, kategori_pa):

    db = SessionLocal()

    semester_list = get_semester_by_pa(kategori_pa)

    data = []

    for m in mahasiswa:

        rata = hitung_rata_nilai(
            db,
            m.user_id,
            semester_list
        )

        nilai_semester = get_nilai_per_semester(
            db,
            m.user_id,
            semester_list
        )

        data.append({
            "id": m.id,
            "user_id": m.user_id,
            "nim": m.nim,
            "nama": m.nama,
            "rata_nilai": rata,
            "nilai_per_semester": nilai_semester
        })

    db.close()

    return data