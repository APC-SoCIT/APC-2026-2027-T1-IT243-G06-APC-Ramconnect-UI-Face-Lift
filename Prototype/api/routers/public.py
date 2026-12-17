from fastapi import APIRouter
from ..database import DB, get_supabase_db

router = APIRouter(prefix="/public", tags=["Public CMS Data"])


@router.get("/settings")
def get_site_settings():
    client = get_supabase_db()
    if client:
        try:
            res = client.table("site_settings").select("*").eq("id", 1).limit(1).execute()
            if res.data:
                return res.data[0]
        except Exception:
            pass
    return DB["settings"]


@router.get("/courses")
def get_courses():
    client = get_supabase_db()
    courses = None
    counts = {}
    if client:
        try:
            res = client.table("courses").select("*").eq("active", True).order("sort_order").execute()
            if res.data is not None:
                courses = [dict(c) for c in res.data]
            apps_res = client.table("applications").select("course_id").execute()
            for app in (apps_res.data or []):
                cid = app.get("course_id")
                if cid:
                    counts[cid] = counts.get(cid, 0) + 1
        except Exception:
            courses = None

    if courses is None:
        courses = [dict(c) for c in DB["courses"] if c.get("active", True)]
        counts = {}
        for app in DB.get("applications", []):
            cid = app.get("course_id")
            if cid:
                counts[cid] = counts.get(cid, 0) + 1

    for c in courses:
        quota = int(c.get("quota") or 100)
        taken = counts.get(c.get("id"), 0)
        c["slots_taken"] = taken
        c["slots_left"] = max(0, quota - taken)

    return courses


@router.get("/milestones")
def get_milestones():
    client = get_supabase_db()
    if client:
        try:
            res = client.table("milestones").select("*").order("sort_order").execute()
            if res.data is not None:
                return res.data
        except Exception:
            pass
    return sorted(DB["milestones"], key=lambda x: x.get("sort_order", 0))


@router.get("/promos")
def get_promos():
    client = get_supabase_db()
    if client:
        try:
            res = client.table("promos").select("*").eq("promo_active_status", True).order("promo_sort_order").execute()
            if res.data is not None:
                return res.data
        except Exception:
            pass
    return sorted([p for p in DB["promos"] if p.get("promo_active_status", True)], key=lambda x: x.get("promo_sort_order", 0))


@router.get("/form-schema")
def get_form_schema():
    client = get_supabase_db()
    if client:
        try:
            sec_res = client.table("form_sections").select("*").order("sort_order").execute()
            fld_res = client.table("form_fields").select("*").order("field_sort_order").execute()
            sections = sec_res.data or []
            fields = fld_res.data or []
            if sections:
                fields_by_sec = {}
                for f in fields:
                    fields_by_sec.setdefault(str(f.get("section_id")), []).append(f)
                for s in sections:
                    s["fields"] = fields_by_sec.get(str(s.get("section_id")), [])
                return sections
        except Exception:
            pass
    return sorted(DB["sections"], key=lambda x: x.get("sort_order", 0))
