import os
import requests
import logging

logger = logging.getLogger("KelompokAgent")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class KelompokAgent:

    def __init__(self):
        logger.info("KelompokAgent initialized")

    # =====================================
    # MEMBAGI MAHASISWA MENJADI KELOMPOK
    # =====================================
    def buat_kelompok(self, mahasiswa_list, ukuran_kelompok=5):

        logger.info("AGENT START - Membentuk kelompok")

        # urutkan berdasarkan nilai rata rata
        mahasiswa_sorted = sorted(
            mahasiswa_list,
            key=lambda x: x["rata_nilai_semester"],
            reverse=True
        )

        groups = []

        for i in range(0, len(mahasiswa_sorted), ukuran_kelompok):
            group = mahasiswa_sorted[i:i + ukuran_kelompok]
            groups.append(group)

        logger.info(f"Total kelompok terbentuk: {len(groups)}")

        return groups

    # =====================================
    # ANALISIS KELOMPOK MENGGUNAKAN LLM
    # =====================================
    def analisis_kelompok_llm(self, members):

        data_ringkas = []

        for m in members:

            data_ringkas.append({
                "nama": m["nama"],
                "gender": m["gender"],
                "rata_nilai": m["rata_nilai_semester"]
            })

        prompt = f"""
Anda adalah AI akademik yang membantu dosen membentuk kelompok mahasiswa.

Analisis kelompok berikut:

{data_ringkas}

Tujuan pembentukan kelompok adalah agar kemampuan akademik seimbang.

Jelaskan secara singkat alasan kenapa kelompok ini baik dan seimbang.
"""

        try:

            response = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {
                            "role": "system",
                            "content": "Anda adalah AI akademik yang menganalisis pembagian kelompok mahasiswa."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.5
                }
            )

            hasil = response.json()

            alasan = hasil["choices"][0]["message"]["content"]

            return alasan

        except Exception as e:

            logger.error(f"LLM ERROR: {e}")

            return "Kelompok ini memiliki kombinasi mahasiswa dengan kemampuan akademik yang beragam sehingga diharapkan dapat saling membantu dalam proses belajar."

    # =====================================
    # PROSES AGENT
    # =====================================
    def generate(self, mahasiswa_list):

        logger.info("AGENT START")

        groups = self.buat_kelompok(mahasiswa_list)

        hasil = []

        for i, group in enumerate(groups):

            logger.info(f"AGENT ANALYZE KELOMPOK {i+1}")

            alasan = self.analisis_kelompok_llm(group)

            hasil.append({
                "kelompok": i + 1,
                "alasan": alasan,
                "members": group
            })

        logger.info("AGENT COMPLETE")

        return hasil