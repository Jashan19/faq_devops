import sqlite3
import os
from fastapi import APIRouter, Depends, HTTPException, Header
from typing import List, Optional

from ..database import get_db
from ..schemas import FAQCreate, FAQUpdate, FAQOut

router = APIRouter()

ADMIN_KEY = os.getenv("ADMIN_API_KEY", "admin123")


def require_admin(x_api_key: str = Header(..., description="Admin API key")):
    if x_api_key != ADMIN_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")


def row_to_dict(row) -> dict:
    return dict(row)


# ── Public endpoints ──────────────────────────────────────────────────────────

@router.get("", response_model=List[FAQOut], summary="List all FAQs")
def list_faqs(
    category: Optional[str] = None,
    db: sqlite3.Connection = Depends(get_db),
):
    """Return all published FAQs. Optionally filter by category."""
    if category:
        rows = db.execute(
            "SELECT * FROM faqs WHERE category = ? ORDER BY id", (category,)
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM faqs ORDER BY id").fetchall()
    return [row_to_dict(r) for r in rows]


@router.get("/categories", summary="List all categories")
def list_categories(db: sqlite3.Connection = Depends(get_db)):
    """Return a unique list of categories."""
    rows = db.execute(
        "SELECT DISTINCT category FROM faqs ORDER BY category"
    ).fetchall()
    return [r["category"] for r in rows]


@router.get("/{faq_id}", response_model=FAQOut, summary="Get a single FAQ")
def get_faq(faq_id: int, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM faqs WHERE id = ?", (faq_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="FAQ not found")
    return row_to_dict(row)


# ── Admin endpoints ───────────────────────────────────────────────────────────

@router.post("", response_model=FAQOut, status_code=201,
             summary="Create a FAQ (admin only)")
def create_faq(
    faq: FAQCreate,
    db: sqlite3.Connection = Depends(get_db),
    _: str = Depends(require_admin),
):
    cursor = db.execute(
        "INSERT INTO faqs (question, answer, category) VALUES (?, ?, ?)",
        (faq.question, faq.answer, faq.category),
    )
    db.commit()
    row = db.execute("SELECT * FROM faqs WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return row_to_dict(row)


@router.put("/{faq_id}", response_model=FAQOut, summary="Update a FAQ (admin only)")
def update_faq(
    faq_id: int,
    faq: FAQUpdate,
    db: sqlite3.Connection = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = db.execute("SELECT * FROM faqs WHERE id = ?", (faq_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="FAQ not found")

    fields, params = [], []
    if faq.question is not None:
        fields.append("question = ?"); params.append(faq.question)
    if faq.answer is not None:
        fields.append("answer = ?"); params.append(faq.answer)
    if faq.category is not None:
        fields.append("category = ?"); params.append(faq.category)

    if not fields:
        raise HTTPException(status_code=400, detail="No fields provided")

    fields.append("updated_at = datetime('now')")
    params.append(faq_id)
    db.execute(f"UPDATE faqs SET {', '.join(fields)} WHERE id = ?", params)
    db.commit()

    updated = db.execute("SELECT * FROM faqs WHERE id = ?", (faq_id,)).fetchone()
    return row_to_dict(updated)


@router.delete("/{faq_id}", status_code=204, summary="Delete a FAQ (admin only)")
def delete_faq(
    faq_id: int,
    db: sqlite3.Connection = Depends(get_db),
    _: str = Depends(require_admin),
):
    row = db.execute("SELECT id FROM faqs WHERE id = ?", (faq_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="FAQ not found")
    db.execute("DELETE FROM faqs WHERE id = ?", (faq_id,))
    db.commit()
