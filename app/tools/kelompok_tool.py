from app.services.kelompok_service import buat_kelompok_seimbang

def generate_kelompok(data_mahasiswa):

    kelompok = buat_kelompok_seimbang(
        data_mahasiswa,
        size=5
    )

    return kelompok