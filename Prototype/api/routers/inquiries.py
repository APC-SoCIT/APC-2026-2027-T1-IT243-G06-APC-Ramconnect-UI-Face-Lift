import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Header
from typing import Optional
from ..schemas import InquiryCreate, InquiryNoteCreate, InquiryUpdateStatus
from ..database import DB, get_supabase_db
from .auth import get_current_user, _lookup_public_user

router = APIRouter(prefix="/inquiries", tags=["Inquiries CRM"])


def _is_valid_uuid(val: Optional[str]) -> bool:
    if not val:
        return False
    try:
        uuid.UUID(str(val))
        return True
    except (ValueError, TypeError):
        return False


def _attach_notes(inquiry_rows: list, note_rows: list) -> list:
    notes_by_inq = {}
    for n in note_rows:
        notes_by_inq.setdefault(str(n.get("inquiry_id")), []).append(n)
    for inq in inquiry_rows:
        inq_id = str(inq.get("inquiry_id"))
        inq_notes = notes_by_inq.get(inq_id, [])
        inq_notes.sort(key=lambda x: x.get("created_at") or "")
        inq["notes"] = inq_notes
    return inquiry_rows


@router.post("")
def create_inquiry(req: InquiryCreate):
    new_id = str(uuid.uuid4())
    preferred_date = req.preferred_date.strip() if req.preferred_date and req.preferred_date.strip() else None
    payload = {
        "inquiry_id": new_id,
        "first_name": req.first_name.strip(),
        "last_name": req.last_name.strip(),
        "email": req.email.strip(),
        "mobile": req.mobile.strip(),
        "guardian_name": (req.guardian_name or "").strip(),
        "guardian_contact": (req.guardian_contact or "").strip(),
        "program_interest": (req.program_interest or "").strip(),
        "visit_mode": (req.visit_mode or "onsite").strip(),
        "preferred_date": preferred_date,
        "question": req.question.strip(),
        "status": "New",
    }

    client = get_supabase_db()
    if client:
        try:
            # returning="minimal" avoids SELECT RLS failure when running with anon key
            client.table("inquiries").insert(payload, returning="minimal").execute()
            saved = {**payload, "created_at": datetime.now().isoformat()}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save inquiry in Supabase: {e}")
    else:
        saved = {**payload, "created_at": datetime.now().isoformat()}

    saved["notes"] = []
    DB["inquiries"].insert(0, saved)
    ref_code = f"INQ-{new_id[:8].upper()}"
    return {
        "message": "Inquiry submitted successfully.",
        "reference_id": ref_code,
        "inquiry_id": saved.get("inquiry_id", new_id),
        "inquiry": saved
    }


@router.get("")
def list_inquiries(status: Optional[str] = None, authorization: Optional[str] = Header(None)):
    client = get_supabase_db(authorization)
    if client:
        try:
            query = client.table("inquiries").select("*").order("created_at", desc=True)
            if status and status != "All":
                query = query.eq("status", status)
            inq_res = query.execute()
            rows = inq_res.data or []
            if rows:
                inq_ids = [r["inquiry_id"] for r in rows]
                notes_res = client.table("inquiry_notes").select("*").in_("inquiry_id", inq_ids).order("created_at").execute()
                return _attach_notes(rows, notes_res.data or [])
            return []
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load inquiries from Supabase: {e}")

    results = DB["inquiries"]
    if status and status != "All":
        results = [i for i in results if i.get("status") == status]
    return results


@router.patch("/{inquiry_id}/status")
def update_inquiry_status(inquiry_id: str, req: InquiryUpdateStatus, authorization: Optional[str] = Header(None)):
    update_fields = {"status": req.status, "updated_at": datetime.now().isoformat()}
    if req.preferred_date is not None:
        update_fields["preferred_date"] = req.preferred_date.strip() or None

    client = get_supabase_db(authorization)
    if client:
        try:
            res = (
                client.table("inquiries")
                .update(update_fields)
                .eq("inquiry_id", inquiry_id)
                .execute()
            )
            if not res.data:
                raise HTTPException(status_code=404, detail="Inquiry not found")
            updated = res.data[0]
            notes_res = client.table("inquiry_notes").select("*").eq("inquiry_id", inquiry_id).order("created_at").execute()
            updated["notes"] = notes_res.data or []
            for idx, item in enumerate(DB["inquiries"]):
                if item.get("inquiry_id") == inquiry_id:
                    DB["inquiries"][idx] = updated
                    break
            return {"message": "Status updated", "inquiry": updated}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update inquiry status in Supabase: {e}")

    for i in DB["inquiries"]:
        if i["inquiry_id"] == inquiry_id:
            i["status"] = req.status
            if req.preferred_date is not None:
                i["preferred_date"] = update_fields["preferred_date"]
            return {"message": "Status updated", "inquiry": i}
    raise HTTPException(status_code=404, detail="Inquiry not found")


@router.post("/{inquiry_id}/notes")
def add_inquiry_note(inquiry_id: str, req: InquiryNoteCreate, authorization: Optional[str] = Header(None)):
    comment_clean = req.comment.strip()
    if not comment_clean:
        raise HTTPException(status_code=400, detail="Note comment cannot be empty.")

    author_name = "Admissions Officer"
    author_id = None
    if authorization:
        try:
            u = get_current_user(authorization)
            author_name = u.get("full_name") or author_name
            profile = _lookup_public_user(u.get("email", ""))
            if profile and _is_valid_uuid(profile.get("id")):
                author_id = profile["id"]
        except HTTPException:
            pass

    note_id = str(uuid.uuid4())
    client = get_supabase_db(authorization)
    if client:
        try:
            check = client.table("inquiries").select("inquiry_id").eq("inquiry_id", inquiry_id).limit(1).execute()
            if not check.data:
                raise HTTPException(status_code=404, detail="Inquiry not found")

            note_payload = {
                "note_id": note_id,
                "inquiry_id": inquiry_id,
                "author_name": author_name,
                "comment": comment_clean,
            }
            if author_id:
                note_payload["author_id"] = author_id

            res = client.table("inquiry_notes").insert(note_payload).execute()
            saved_note = res.data[0] if res.data else {**note_payload, "created_at": datetime.now().isoformat()}

            for i in DB["inquiries"]:
                if i.get("inquiry_id") == inquiry_id:
                    i.setdefault("notes", []).append(saved_note)
                    break

            return {"message": "Note added", "note": saved_note}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save inquiry note in Supabase: {e}")

    for i in DB["inquiries"]:
        if i["inquiry_id"] == inquiry_id:
            note = {
                "note_id": note_id,
                "author_name": author_name,
                "comment": comment_clean,
                "created_at": datetime.now().isoformat()
            }
            if "notes" not in i:
                i["notes"] = []
            i["notes"].append(note)
            return {"message": "Note added", "note": note}
    raise HTTPException(status_code=404, detail="Inquiry not found")
