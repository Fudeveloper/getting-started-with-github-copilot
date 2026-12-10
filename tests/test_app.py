"""Tests for the Mergington High School activities API."""

from fastapi.testclient import TestClient

from src.app import app

client = TestClient(app)


def test_get_activities_returns_all_activities():
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "Programming Class" in data
    assert "Soccer Team" in data
    chess_club = data["Chess Club"]
    assert chess_club["description"]
    assert chess_club["schedule"]
    assert chess_club["max_participants"] == 12
    assert "michael@mergington.edu" in chess_club["participants"]


def test_signup_for_activity_adds_participant():
    response = client.post(
        "/activities/Soccer Team/signup",
        params={"email": "test-signup@mergington.edu"},
    )
    assert response.status_code == 200
    assert "test-signup@mergington.edu" in response.json()["message"]
    activities = client.get("/activities").json()
    assert "test-signup@mergington.edu" in activities["Soccer Team"]["participants"]


def test_signup_twice_for_same_activity_is_rejected():
    email = "test-duplicate@mergington.edu"
    first = client.post(
        "/activities/Basketball Team/signup", params={"email": email}
    )
    assert first.status_code == 200
    second = client.post(
        "/activities/Basketball Team/signup", params={"email": email}
    )
    assert second.status_code == 400
    assert second.json()["detail"] == "Student is already signed up"


def test_signup_for_unknown_activity_returns_404():
    response = client.post(
        "/activities/Unknown Club/signup",
        params={"email": "test-unknown@mergington.edu"},
    )
    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"


def test_root_redirects_to_static_index():
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"
