import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Literal, Optional


APPLICATIONS_FILE = os.path.join(os.path.dirname(__file__), "applications.json")


ApplicationType = Literal["professor", "internship"]
ApplicationStatus = Literal["draft", "ready_to_send", "sent", "follow_up_due", "completed"]


@dataclass
class Application:
    id: str
    type: ApplicationType
    name: str
    organization: str
    url: str
    status: ApplicationStatus = "draft"
    last_email_subject: str = ""
    last_email_body: str = ""
    email_language: str = "Chinese"
    email_type: str = "First Email"
    last_updated: str = ""
    notes: str = ""


def _now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def load_applications() -> List[Application]:
    """
    从 applications.json 加载所有目标，如果文件不存在则返回空列表。
    """
    if not os.path.exists(APPLICATIONS_FILE):
        return []

    try:
        with open(APPLICATIONS_FILE, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception:
        return []

    apps: List[Application] = []
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            try:
                apps.append(
                    Application(
                        id=item.get("id", ""),
                        type=item.get("type", "professor"),
                        name=item.get("name", ""),
                        organization=item.get("organization", ""),
                        url=item.get("url", ""),
                        status=item.get("status", "draft"),
                        last_email_subject=item.get("last_email_subject", ""),
                        last_email_body=item.get("last_email_body", ""),
                        email_language=item.get("email_language", "Chinese"),
                        email_type=item.get("email_type", "First Email"),
                        last_updated=item.get("last_updated", ""),
                        notes=item.get("notes", ""),
                    )
                )
            except Exception:
                continue
    return apps


def save_applications(applications: List[Application]) -> None:
    """
    将当前所有目标写回 applications.json。
    """
    data = [asdict(app) for app in applications]
    with open(APPLICATIONS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def upsert_application(
    applications: List[Application],
    *,
    id: Optional[str],
    type: ApplicationType,
    name: str,
    organization: str,
    url: str,
    status: ApplicationStatus,
    last_email_subject: str = "",
    last_email_body: str = "",
    email_language: str = "Chinese",
    email_type: str = "First Email",
    notes: str = "",
) -> List[Application]:
    """
    新增或更新一个申请目标。若提供的 id 存在则更新，否则创建新 id。
    返回更新后的 applications 列表，调用方再负责 save。
    """
    apps_by_id = {app.id: app for app in applications if app.id}

    if id and id in apps_by_id:
        app = apps_by_id[id]
        app.type = type
        app.name = name
        app.organization = organization
        app.url = url
        app.status = status
        app.last_email_subject = last_email_subject
        app.last_email_body = last_email_body
        app.email_language = email_language
        app.email_type = email_type
        app.notes = notes
        app.last_updated = _now_iso()
    else:
        new_id = f"{type}_{len(applications) + 1}"
        app = Application(
            id=new_id,
            type=type,
            name=name,
            organization=organization,
            url=url,
            status=status,
            last_email_subject=last_email_subject,
            last_email_body=last_email_body,
            email_language=email_language,
            email_type=email_type,
            last_updated=_now_iso(),
            notes=notes,
        )
        applications.append(app)

    return applications

