from app.services.penguji_service import PengujiService

class PengujiAgent:

    def __init__(self):
        self.service = PengujiService()

    def run(self, data):

        kelompok = data["kelompok"]
        pembimbing = data["pembimbing"]

        hasil = self.service.generate_penguji(
            kelompok,
            pembimbing
        )

        return hasil