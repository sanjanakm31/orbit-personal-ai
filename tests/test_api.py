import json
import uuid
from fastapi.testclient import TestClient
from app.main import app, SessionLocal, User

client = TestClient(app)

def account():
    email = f"orbit-{uuid.uuid4().hex[:12]}@example.com"
    r = client.post("/api/auth/register", json={"name": "Test User", "email": email, "password": "Correct-Horse-42!"})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def promote_to_admin(token):
    identity = client.get("/api/me", headers={"Authorization": f"Bearer {token}"}).json()
    with SessionLocal() as db:
        user = db.get(User, identity["id"])
        user.is_admin = True
        db.commit()
    return identity


def test_health_and_frontend():
    assert client.get("/health").json()["status"] == "ok"
    assert "ORBIT" in client.get("/").text

def test_user_workflows_and_isolation():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    other = account()
    ho = {"Authorization": f"Bearer {other}"}

    assert client.get("/api/me", headers=h).status_code == 200
    mem = client.post("/api/memories", headers=h, json={"content": "Prefers morning focus time", "category": "preference", "importance": 5, "pinned": True})
    assert mem.status_code == 200
    task = client.post("/api/tasks", headers=h, json={"title": "Finish the project report", "priority": "high", "area": "work"})
    assert task.status_code == 200
    assert client.get("/api/tasks", headers=ho).json() == []
    goal = client.post("/api/goals", headers=h, json={"title": "Learn distributed systems", "area": "learning"})
    assert goal.status_code == 200
    person = client.post("/api/people", headers=h, json={"name": "A friend", "relationship": "Friend", "notes": "Met at university"})
    assert person.status_code == 200
    event = client.post("/api/events", headers=h, json={"title": "Study session", "starts_at": "2026-12-18T09:00:00", "kind": "learning"})
    assert event.status_code == 200

    proposal = client.post("/api/actions", headers=h, json={"title": "Add a follow-up task", "action_type": "create_task", "payload": {"title": "Send project update"}})
    assert proposal.status_code == 200
    approved = client.post(f"/api/actions/{proposal.json()['id']}/approve", headers=h)
    assert approved.status_code == 200
    assert "Created the task" in approved.json()["result"]
    assert any(t["title"] == "Send project update" for t in client.get("/api/tasks", headers=h).json())

    assert client.get("/api/briefing", headers=h).status_code == 200
    assert client.get("/api/life-graph", headers=h).status_code == 200
    assert client.get("/api/insights", headers=h).status_code == 200
    assert client.get("/api/export", headers=h).status_code == 200
    assert client.get("/api/memories", headers=ho).json() == []

def test_upload_text_document_and_search():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    r = client.post("/api/documents", headers=h, files={"file": ("notes.txt", b"ORBIT stores personal context and helps organise meaningful priorities.", "text/plain")})
    assert r.status_code == 200, r.text
    search = client.get("/api/knowledge/search?q=personal%20context", headers=h)
    assert search.status_code == 200
    assert search.json()

def test_chat_creates_approval_not_automatic_change():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    response = client.post("/api/chat", headers=h, json={"message": "Please add task: review my project architecture"})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["proposed_action_ids"]
    assert "approve" in data["reply"].lower()
    assert not any(t["title"] == "review my project architecture" for t in client.get("/api/tasks", headers=h).json())
    action = client.get("/api/actions", headers=h).json()[0]
    assert action["status"] == "pending"
    done = client.post(f"/api/actions/{action['id']}/approve", headers=h)
    assert done.status_code == 200
    assert any(t["title"] == "review my project architecture" for t in client.get("/api/tasks", headers=h).json())

def test_profile_timezone_validation_and_account_deletion():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    bad = client.patch("/api/profile", headers=h, json={"name": "Test User", "timezone": "not/a-real-zone"})
    assert bad.status_code == 422
    good = client.patch("/api/profile", headers=h, json={"name": "Test User", "timezone": "Asia/Kolkata"})
    assert good.status_code == 200
    deleted = client.delete("/api/account", headers=h)
    assert deleted.status_code == 200
    assert client.get("/api/me", headers=h).status_code == 401

def test_life_graph_links_are_owner_scoped():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    other = account()
    ho = {"Authorization": f"Bearer {other}"}
    memory = client.post("/api/memories", headers=h, json={"content": "I am preparing for a backend role"}).json()
    goal = client.post("/api/goals", headers=h, json={"title": "Become a backend engineer"}).json()
    link = client.post("/api/life-links", headers=h, json={"source_kind": "memory", "source_id": memory["id"], "target_kind": "goal", "target_id": goal["id"], "relation": "supports"})
    assert link.status_code == 200, link.text
    graph = client.get("/api/life-graph", headers=h).json()
    assert len(graph["edges"]) == 1
    foreign = client.post("/api/life-links", headers=ho, json={"source_kind": "memory", "source_id": memory["id"], "target_kind": "goal", "target_id": goal["id"], "relation": "supports"})
    assert foreign.status_code == 404


def test_password_change_and_cloud_ai_requires_provider(monkeypatch):
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    monkeypatch.setenv("LLM_API_KEY", "")
    disabled = client.put("/api/settings/cloud-ai", headers=h, json={"enabled": True})
    assert disabled.status_code == 400
    changed = client.post("/api/profile/password", headers=h, json={"current_password": "Correct-Horse-42!", "new_password": "Another-Strong-55!"})
    assert changed.status_code == 200
    assert client.get("/api/me", headers=h).status_code == 200


def test_actions_and_documents_are_private_to_their_owner():
    owner = account()
    other = account()
    owner_headers = {"Authorization": f"Bearer {owner}"}
    other_headers = {"Authorization": f"Bearer {other}"}
    action = client.post("/api/actions", headers=owner_headers, json={"title": "Private proposal", "action_type": "note"}).json()
    doc = client.post("/api/documents", headers=owner_headers, files={"file": ("private.txt", b"Confidential personal note", "text/plain")}).json()
    assert client.post(f"/api/actions/{action['id']}/approve", headers=other_headers).status_code == 404
    assert client.get(f"/api/documents/{doc['id']}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/documents/{doc['id']}", headers=other_headers).status_code == 404


def test_export_contains_action_and_conversation_history():
    token = account()
    h = {"Authorization": f"Bearer {token}"}
    chat = client.post("/api/chat", headers=h, json={"message": "Help me plan my day"}).json()
    client.post("/api/actions", headers=h, json={"title": "Export me", "action_type": "note"})
    exported = client.get("/api/export", headers=h).json()
    assert exported["conversations"]
    assert exported["conversations"][0]["messages"]
    assert any(action["title"] == "Export me" for action in exported["actions"])



def test_admin_console_role_gate_and_safe_account_management():
    admin_token = account()
    member_token = account()
    admin_identity = promote_to_admin(admin_token)
    member_headers = {"Authorization": f"Bearer {member_token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    member_identity = client.get("/api/me", headers=member_headers).json()

    private_marker = "PRIVATE-MEMBER-MEMORY-MUST-NOT-APPEAR-IN-ADMIN"
    saved = client.post(
        "/api/memories",
        headers=member_headers,
        json={"content": private_marker},
    )
    assert saved.status_code == 200

    assert client.get("/api/admin/overview").status_code == 401
    assert client.get("/api/admin/overview", headers=member_headers).status_code == 403
    assert client.get("/api/admin/users", headers=member_headers).status_code == 403
    assert client.get("/api/admin/audit", headers=member_headers).status_code == 403

    overview = client.get("/api/admin/overview", headers=admin_headers)
    assert overview.status_code == 200, overview.text
    assert overview.json()["counts"]["users"] >= 2
    assert overview.json()["system"]["database"] == "connected"

    users = client.get("/api/admin/users?q=orbit-", headers=admin_headers)
    assert users.status_code == 200, users.text
    user_list_text = json.dumps(users.json())
    assert member_identity["email"] in user_list_text
    assert private_marker not in user_list_text
    assert "memories" not in user_list_text.lower()

    self_suspend = client.patch(
        f"/api/admin/users/{admin_identity['id']}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert self_suspend.status_code == 400

    suspend = client.patch(
        f"/api/admin/users/{member_identity['id']}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert suspend.status_code == 200, suspend.text
    assert suspend.json()["is_active"] is False
    assert client.get("/api/me", headers=member_headers).status_code == 403
    assert client.post(
        "/api/auth/login",
        json={"email": member_identity["email"], "password": "Correct-Horse-42!"},
    ).status_code == 403

    reactivate = client.patch(
        f"/api/admin/users/{member_identity['id']}/status",
        headers=admin_headers,
        json={"is_active": True},
    )
    assert reactivate.status_code == 200, reactivate.text
    assert client.get("/api/me", headers=member_headers).status_code == 200

    audit = client.get("/api/admin/audit", headers=admin_headers)
    assert audit.status_code == 200, audit.text
    actions = [entry["action"] for entry in audit.json()]
    assert "user.suspended" in actions
    assert "user.reactivated" in actions
    assert private_marker not in json.dumps(audit.json())
