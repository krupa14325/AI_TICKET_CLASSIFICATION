def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["service"]


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    body = response.json()
    assert body["database"] is True
    assert body["tickets"] >= 10
    assert body["faiss_ready"] is True


def test_login_success(client):
    response = client.post(
        "/api/auth/login",
        json={"username": "analyst", "password": "analyst123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["user"]["username"] == "analyst"


def test_login_failure(client):
    response = client.post(
        "/api/auth/login",
        json={"username": "analyst", "password": "wrong"},
    )
    assert response.status_code == 401


def test_me(client, auth_headers):
    response = client.get("/api/auth/me", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["role"] == "analyst"


def test_analyze_requires_auth(client, analyze_payload):
    response = client.post("/api/tickets/analyze", json=analyze_payload)
    assert response.status_code == 401


def test_analyze_end_to_end(analyzed_ticket):
    analysis = analyzed_ticket["analysis"]
    ticket = analyzed_ticket["ticket"]

    assert analysis["classification"]["category"] in {
        "Network",
        "Application",
        "Hardware",
        "Access Management",
    }
    assert 0 <= analysis["classification"]["confidence"] <= 100
    assert len(analysis["similar_tickets"]) >= 1
    assert analysis["answer_source"] in {"fallback", "llm"}
    assert analysis["recommendation"]
    assert ticket["status"] == "new"
    assert ticket["recommendation_at"] is not None


def test_similar_tickets_ranked(analyzed_ticket):
    similar = analyzed_ticket["analysis"]["similar_tickets"]
    scores = [item["similarity"] for item in similar]
    assert scores == sorted(scores, reverse=True)
    external_ids = {item["external_id"] for item in similar}
    assert external_ids & {"T007", "T010"}


def test_feedback_flow(client, auth_headers, analyzed_ticket):
    analysis_id = analyzed_ticket["analysis"]["id"]
    response = client.post(
        f"/api/analyses/{analysis_id}/feedback",
        json={"decision": "useful", "comment": "Grounded in T007"},
        headers=auth_headers,
    )
    assert response.status_code == 201
    assert response.json()["decision"] == "useful"
    assert response.json()["reviewer"] == "analyst"

    detail = client.get(f"/api/analyses/{analysis_id}")
    assert detail.json()["reviewer_decision"] == "useful"


def test_ticket_filters(client):
    response = client.get("/api/tickets", params={"category": "Network"})
    assert response.status_code == 200
    body = response.json()
    assert body["meta"]["total"] >= 1
    assert all(item["category"] == "Network" for item in body["items"])


def test_ticket_search(client):
    response = client.get("/api/tickets", params={"q": "VPN"})
    assert response.status_code == 200
    titles = " ".join(
        item["title"] for item in response.json()["items"]
    ).lower()
    assert "vpn" in titles


def test_filter_options(client):
    response = client.get("/api/tickets/filters")
    assert response.status_code == 200
    body = response.json()
    assert "Network" in body["category"]
    assert "High" in body["priority"]


def test_ticket_detail(client, analyzed_ticket):
    ticket_id = analyzed_ticket["ticket"]["id"]
    response = client.get(f"/api/tickets/{ticket_id}")
    assert response.status_code == 200
    body = response.json()
    assert body["ticket"]["id"] == ticket_id
    assert len(body["analyses"]) >= 1


def test_status_update_sets_resolved_at(client, auth_headers, analyzed_ticket):
    ticket_id = analyzed_ticket["ticket"]["id"]
    response = client.patch(
        f"/api/tickets/{ticket_id}/status",
        json={"status": "resolved"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    assert response.json()["status"] == "resolved"
    assert response.json()["resolved_at"] is not None


def test_export_json(client, analyzed_ticket):
    analysis_id = analyzed_ticket["analysis"]["id"]
    response = client.get(f"/api/analyses/{analysis_id}/export")
    assert response.status_code == 200
    body = response.json()
    assert body["analysis"]["id"] == analysis_id
    assert body["ticket"]["id"] == analyzed_ticket["ticket"]["id"]


def test_export_csv(client, analyzed_ticket):
    analysis_id = analyzed_ticket["analysis"]["id"]
    response = client.get(
        f"/api/analyses/{analysis_id}/export", params={"format": "csv"}
    )
    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "analysis_id" in response.text


def test_metrics_mttr(client):
    response = client.get("/api/metrics/mttr")
    assert response.status_code == 200
    body = response.json()
    assert body["resolved_tickets"] >= 1
    assert body["avg_mttr_minutes"] is not None
    assert body["improvement_percent"] is not None


def test_metrics_summary(client):
    response = client.get("/api/metrics/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["total_tickets"] >= 10
    assert body["total_analyses"] >= 1


def test_rebuild_index(client, auth_headers):
    response = client.post("/api/index/rebuild", headers=auth_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["rebuilt"] is True
    assert body["vectors"] >= 10


def test_audit_log(client, analyzed_ticket):
    ticket_id = analyzed_ticket["ticket"]["id"]
    response = client.get(f"/api/audit/{ticket_id}")
    assert response.status_code == 200
    events = [log["event_type"] for log in response.json()]
    assert "analysis_created" in events
