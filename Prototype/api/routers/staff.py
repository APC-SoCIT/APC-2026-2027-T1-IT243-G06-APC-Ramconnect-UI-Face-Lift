import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, Header
from typing import List, Dict, Any, Optional
from ..schemas import ApplicationUpdateStatus, ApplicationOfficerUpdate, SiteSettingsSchema
from ..database import DB, get_supabase_db

router = APIRouter(prefix="/staff", tags=["Staff Management"])


def _ensure_uuid(val: Optional[str]) -> str:
    if val:
        try:
            return str(uuid.UUID(str(val)))
        except (ValueError, TypeError):
            pass
    return str(uuid.uuid4())


def _fetch_all_applications(authorization: Optional[str] = None) -> List[Dict[str, Any]]:
    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("applications").select("*").order("created_at", desc=True).execute()
            return res.data or []
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load applications from Supabase: {e}")
    return DB["applications"]


def _fetch_all_inquiries(authorization: Optional[str] = None) -> List[Dict[str, Any]]:
    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("inquiries").select("inquiry_id, status").execute()
            return res.data or []
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load inquiry stats from Supabase: {e}")
    return DB["inquiries"]


@router.get("/stats")
def get_dashboard_stats(authorization: Optional[str] = Header(None)):
    inqs = _fetch_all_inquiries(authorization)
    total_inquiries = len(inqs)
    new_inquiries = len([i for i in inqs if i.get("status") == "New"])
    apps = _fetch_all_applications(authorization)
    total_apps = len(apps)
    qualified_apps = len([a for a in apps if a.get("status") == "Qualified"])
    enrolled_apps = len([a for a in apps if a.get("status") == "Enrolled"])
    return {
        "total_inquiries": total_inquiries,
        "new_inquiries": new_inquiries,
        "total_applications": total_apps,
        "qualified_applications": qualified_apps,
        "enrolled_applications": enrolled_apps
    }


@router.get("/applicants")
def list_applicants(query: Optional[str] = None, status: Optional[str] = None, authorization: Optional[str] = Header(None)):
    results = _fetch_all_applications(authorization)
    if status and status != "All":
        results = [a for a in results if a.get("status") == status]
    if query:
        q = query.lower()
        results = [
            a for a in results
            if q in (a.get("first_name") or "").lower()
            or q in (a.get("last_name") or "").lower()
            or q in (a.get("email") or "").lower()
            or q in (a.get("course_id") or "").lower()
            or q in (a.get("course_name") or "").lower()
        ]
    return results


@router.patch("/applicants/{app_id}/status")
def update_applicant_status(app_id: str, req: ApplicationUpdateStatus, authorization: Optional[str] = Header(None)):
    payload: Dict[str, Any] = {
        "status": req.status,
        "updated_at": datetime.now().isoformat(),
    }
    if req.officer_notes is not None:
        payload["officer_notes"] = req.officer_notes

    updated = None
    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("applications").update(payload).eq("appform_id", app_id).execute()
            if not res.data:
                raise HTTPException(status_code=404, detail="Application not found")
            updated = res.data[0]
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update applicant status in Supabase: {e}")

    for a in DB["applications"]:
        if a["appform_id"] == app_id:
            a["status"] = req.status
            if req.officer_notes is not None:
                a["officer_notes"] = req.officer_notes
            if not updated:
                updated = a
            break

    if updated:
        return {"message": "Status updated successfully", "application": updated}
    raise HTTPException(status_code=404, detail="Application not found")


@router.put("/applicants/{app_id}")
def update_applicant_dossier(app_id: str, req: ApplicationOfficerUpdate, authorization: Optional[str] = Header(None)):
    updates = {k: v for k, v in req.model_dump(exclude_unset=True).items() if v is not None}
    if "birth_date" in updates and not str(updates["birth_date"]).strip():
        updates["birth_date"] = None

    client = get_supabase_db(authorization)
    if "course_id" in updates:
        course_name = updates["course_id"]
        found = False
        if client:
            try:
                c_res = client.table("courses").select("name").eq("id", updates["course_id"]).limit(1).execute()
                if c_res.data:
                    course_name = c_res.data[0]["name"]
                    found = True
            except Exception:
                pass
        if not found:
            for c in DB["courses"]:
                if c["id"] == updates["course_id"]:
                    course_name = c["name"]
                    break
        updates["course_name"] = course_name

    updates["updated_at"] = datetime.now().isoformat()

    updated = None
    if client:
        try:
            res = client.table("applications").update(updates).eq("appform_id", app_id).execute()
            if not res.data:
                raise HTTPException(status_code=404, detail="Application not found")
            updated = res.data[0]
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update application in Supabase: {e}")

    for a in DB["applications"]:
        if a["appform_id"] == app_id:
            a.update(updates)
            if not updated:
                updated = a
            break

    if updated:
        return {"message": "Application updated successfully", "application": updated}
    raise HTTPException(status_code=404, detail="Application not found")


@router.put("/settings")
def update_site_settings(settings: SiteSettingsSchema, authorization: Optional[str] = Header(None)):
    payload = settings.model_dump()
    DB["settings"].update(payload)

    client = get_supabase_db(authorization)
    if client:
        try:
            db_payload = {
                "id": 1,
                **payload,
                "updated_at": datetime.now().isoformat()
            }
            res = client.table("site_settings").upsert(db_payload, on_conflict="id").execute()
            saved = res.data[0] if res.data else DB["settings"]
            DB["settings"].update(saved)
            return {"message": "Site settings updated", "settings": saved}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save site settings in Supabase: {e}")

    return {"message": "Site settings updated", "settings": DB["settings"]}


@router.put("/form-builder")
def update_form_builder(sections: List[Dict[str, Any]], authorization: Optional[str] = Header(None)):
    normalized_sections: List[Dict[str, Any]] = []
    section_rows: List[Dict[str, Any]] = []
    field_rows: List[Dict[str, Any]] = []

    for s_idx, sec in enumerate(sections, start=1):
        sec_id = _ensure_uuid(sec.get("section_id"))
        sort_order = sec.get("sort_order") or s_idx
        sec_record = {
            "section_id": sec_id,
            "title": (sec.get("title") or "Untitled Section").strip(),
            "description": sec.get("description") or "",
            "sort_order": int(sort_order),
        }
        section_rows.append(sec_record)

        sec_fields: List[Dict[str, Any]] = []
        for f_idx, fld in enumerate(sec.get("fields", []), start=1):
            fld_id = _ensure_uuid(fld.get("formfield_id"))
            fld_record = {
                "formfield_id": fld_id,
                "section_id": sec_id,
                "label": (fld.get("label") or "Untitled Field").strip(),
                "field_key": (fld.get("field_key") or f"custom_field_{f_idx}").strip(),
                "field_type": fld.get("field_type") or "text",
                "field_options": fld.get("field_options") or [],
                "field_required": bool(fld.get("field_required", False)),
                "field_help_text": fld.get("field_help_text") or "",
                "field_placeholder": fld.get("field_placeholder") or "",
                "field_width": fld.get("field_width") or "half",
                "field_sort_order": int(fld.get("field_sort_order") or f_idx),
                "field_locked": bool(fld.get("field_locked", False)),
            }
            field_rows.append(fld_record)
            sec_fields.append(fld_record)

        normalized_sections.append({**sec_record, "fields": sec_fields})

    client = get_supabase_db(authorization)
    if client:
        try:
            existing_secs = client.table("form_sections").select("section_id").execute().data or []
            keep_sec_ids = {s["section_id"] for s in section_rows}
            removed_sec_ids = [s["section_id"] for s in existing_secs if s["section_id"] not in keep_sec_ids]
            if removed_sec_ids:
                client.table("form_sections").delete().in_("section_id", removed_sec_ids).execute()

            if section_rows:
                client.table("form_sections").upsert(section_rows, on_conflict="section_id").execute()

            existing_flds = client.table("form_fields").select("formfield_id").execute().data or []
            keep_fld_ids = {f["formfield_id"] for f in field_rows}
            removed_fld_ids = [f["formfield_id"] for f in existing_flds if f["formfield_id"] not in keep_fld_ids]
            if removed_fld_ids:
                client.table("form_fields").delete().in_("formfield_id", removed_fld_ids).execute()

            if field_rows:
                client.table("form_fields").upsert(field_rows, on_conflict="formfield_id").execute()
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save form schema in Supabase: {e}")

    DB["sections"] = normalized_sections
    return {"message": "Form structure published successfully", "sections": normalized_sections}


@router.get("/courses")
def list_all_courses(authorization: Optional[str] = Header(None)):
    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("courses").select("*").order("sort_order").execute()
            return res.data or []
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to load courses from Supabase: {e}")
    return sorted(DB["courses"], key=lambda x: x.get("sort_order", 0))


@router.put("/courses/{course_id}")
def update_course(course_id: str, course_data: Dict[str, Any], authorization: Optional[str] = Header(None)):
    allowed = {"name", "level", "category", "description", "outcomes", "info_url", "quota", "sort_order", "active"}
    payload = {k: v for k, v in course_data.items() if k in allowed}

    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("courses").update(payload).eq("id", course_id).execute()
            if not res.data:
                raise HTTPException(status_code=404, detail="Course not found")
            updated = res.data[0]
            for c in DB["courses"]:
                if c["id"] == course_id:
                    c.update(updated)
                    break
            return {"message": "Course updated", "course": updated}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to update course in Supabase: {e}")

    for c in DB["courses"]:
        if c["id"] == course_id:
            c.update(payload)
            return {"message": "Course updated", "course": c}
    raise HTTPException(status_code=404, detail="Course not found")


@router.post("/courses")
def add_course(course_data: Dict[str, Any], authorization: Optional[str] = Header(None)):
    client = get_supabase_db(authorization)
    if client:
        try:
            res = client.table("courses").insert(course_data).execute()
            created = res.data[0] if res.data else course_data
            DB["courses"].append(created)
            return {"message": "Course added", "course": created}
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to add course in Supabase: {e}")

    DB["courses"].append(course_data)
    return {"message": "Course added", "course": course_data}
