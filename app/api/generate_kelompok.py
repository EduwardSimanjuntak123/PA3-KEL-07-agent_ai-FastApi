from fastapi import APIRouter
from app.agent.kelompok_agent import KelompokAgent

router = APIRouter()

@router.post("/generate-kelompok")
def generate(data: dict):

    dosen_context = data["dosen_context"][0]

    angkatan = dosen_context["angkatan"]
    prodi_id = dosen_context["prodi_id"]
    kategori_pa = dosen_context["kategori_pa"]

    agent = KelompokAgent()

    hasil = agent.run(
        angkatan=angkatan,
        prodi_id=prodi_id,
        kategori_pa=kategori_pa
    )

    return {
        "kelompok": hasil
    }