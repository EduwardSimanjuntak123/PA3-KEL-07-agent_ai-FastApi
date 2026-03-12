from app.db.session import SessionLocal
from app.models.mahasiswa import Mahasiswa
from app.models.tahun_masuk import TahunMasuk

def get_mahasiswa(tm_id, prodi_id):

    db = SessionLocal()

    tahun = db.query(TahunMasuk).filter(
        TahunMasuk.id == tm_id
    ).first()

    if not tahun:
        return []

    mahasiswa = db.query(Mahasiswa).filter(
        Mahasiswa.angkatan == tahun.Tahun_Masuk,
        Mahasiswa.prodi_id == prodi_id
    ).all()

    db.close()

    return mahasiswa