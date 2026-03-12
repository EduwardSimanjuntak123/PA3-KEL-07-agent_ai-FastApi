from app.db.session import SessionLocal
from app.services.kelompok_service import simpan_kelompok_db

def simpan_kelompok(kelompok, tm_id, prodi_id, kpa_id):

    db = SessionLocal()

    simpan_kelompok_db(
        db=db,
        hasil_kelompok=kelompok,
        kpa_id=kpa_id,
        prodi_id=prodi_id,
        tm_id=tm_id,
        tahun_ajaran_id=1
    )

    db.close()