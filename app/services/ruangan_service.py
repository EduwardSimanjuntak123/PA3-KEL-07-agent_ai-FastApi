from app.models.ruangan import Ruangan
from sqlalchemy import func

def get_ruangan(db, keyword: str = None):
    query = db.query(Ruangan)

    if keyword:
        query = query.filter(
            func.lower(Ruangan.ruangan).like(f"%{keyword.lower()}%")
        )

    rows = query.all()

    return [
        {
            "id": r.id,
            "ruangan": r.ruangan,
            "created_at": r.created_at.isoformat(),
            "updated_at": r.updated_at.isoformat()
        }
        for r in rows
    ]