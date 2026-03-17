from collections import defaultdict

class PengujiService:

    def generate_penguji(self, kelompok, pembimbing):

        hasil = []

        # pembimbing per kelompok
        pembimbing_map = defaultdict(list)

        for p in pembimbing:
            pembimbing_map[p["kelompok_id"]].append(p["user_id"])

        # pool dosen penguji = semua pembimbing
        semua_pembimbing = list(set([p["user_id"] for p in pembimbing]))

        # hitung beban dosen
        beban = defaultdict(int)

        for k in kelompok:

            kelompok_id = k["id"]

            pembimbing_kelompok = pembimbing_map.get(kelompok_id, [])

            # kandidat penguji = pembimbing lain
            kandidat = [
                d for d in semua_pembimbing
                if d not in pembimbing_kelompok
            ]

            if len(kandidat) < 2:
                raise Exception(
                    f"Kelompok {kelompok_id} tidak memiliki cukup penguji"
                )

            # urutkan berdasarkan beban terkecil
            kandidat.sort(key=lambda x: beban[x])

            penguji = kandidat[:2]

            for p in penguji:
                beban[p] += 1

            hasil.append({
                "kelompok_id": kelompok_id,
                "penguji": penguji
            })

        return hasil