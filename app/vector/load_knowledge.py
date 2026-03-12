from vector_store import add_document

documents = [

"Proyek akhir vokasi adalah tugas akhir mahasiswa untuk menyelesaikan studi.",

"Mahasiswa dapat mengambil proyek akhir setelah lulus minimal 90 SKS.",

"Setiap mahasiswa memiliki dosen pembimbing proyek akhir.",

"Jadwal sidang proyek akhir ditentukan oleh program studi.",

]

for doc in documents:
    add_document(doc)

print("Knowledge berhasil dimasukkan")