def test_root_redirects_to_the_web_app(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client, activities):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_the_participant(client, activities):
    email = "new+student@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})
    activities_response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Chess Club"}
    assert activities["Chess Club"]["participants"] == [
        "alice+chess@example.com",
        "bob@example.com",
        email,
    ]
    assert activities["Other Club"]["participants"] == ["alice+chess@example.com"]
    assert activities_response.json()["Chess Club"]["participants"][-1] == email


def test_signup_rejects_duplicate_participant(client, activities):
    email = "alice+chess@example.com"

    response = client.post("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up for this activity"
    assert activities["Chess Club"]["participants"] == [email, "bob@example.com"]


def test_signup_rejects_unknown_activity(client, activities):
    email = "new@example.com"
    original_participants = list(activities["Chess Club"]["participants"])

    response = client.post("/activities/Unknown/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities["Chess Club"]["participants"] == original_participants


def test_signup_requires_email(client, activities):
    original_participants = list(activities["Chess Club"]["participants"])

    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activities["Chess Club"]["participants"] == original_participants
