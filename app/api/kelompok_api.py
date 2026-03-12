from fastapi import APIRouter
from app.services.kelompok_service import KelompokService

router = APIRouter()

@router.post("/generate-kelompok")
def generate_kelompok_api(data: dict):

    # ambil context dosen dari Laravel
    dosen_context = data["dosen_context"][0]

    angkatan = dosen_context["angkatan"]
    prodi_id = dosen_context["prodi_id"]
    kategori_pa = dosen_context["kategori_pa"]

    service = KelompokService()

    hasil = service.generate(
        angkatan=angkatan,
        prodi_id=prodi_id,
        kategori_pa=kategori_pa
    )

    return {
        "kelompok": hasil
    }