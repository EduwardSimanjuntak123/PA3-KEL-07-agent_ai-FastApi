def is_ruangan_related(prompt: str) -> bool:
    """
    Cek apakah prompt berhubungan dengan ruangan.
    """

    keywords = [
        "ruangan",
        "ruang",
        "gd",
        "lab",
        "rapat",
        "meeting",
        "auditorium",
        "vokasi",
        "kantin",
        "theater"
    ]

    prompt_lower = prompt.lower()

    return any(word in prompt_lower for word in keywords)