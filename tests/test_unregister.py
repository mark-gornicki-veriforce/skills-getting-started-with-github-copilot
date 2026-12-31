def test_unregister_removes_only_the_requested_participant_and_activity(client, activities):
    email = "alice+chess@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})
    activities_response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {"message": f"Unregistered {email} from Chess Club"}
    assert activities["Chess Club"]["participants"] == ["bob@example.com"]
    assert activities["Other Club"]["participants"] == [email]
    assert activities_response.json()["Chess Club"]["participants"] == ["bob@example.com"]


def test_unregister_removes_legacy_duplicate_signups(client, activities):
    email = "alice+chess@example.com"
    activities["Chess Club"]["participants"].append(email)

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 200
    assert activities["Chess Club"]["participants"] == ["bob@example.com"]


def test_unregister_rejects_missing_activity(client, activities):
    email = "alice+chess@example.com"

    response = client.delete("/activities/Unknown/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
    assert activities["Chess Club"]["participants"] == [email, "bob@example.com"]


def test_unregister_rejects_missing_participant(client, activities):
    email = "nobody@example.com"

    response = client.delete("/activities/Chess%20Club/signup", params={"email": email})

    assert response.status_code == 404
    assert response.json()["detail"] == "Student not signed up for this activity"
    assert activities["Chess Club"]["participants"] == ["alice+chess@example.com", "bob@example.com"]


def test_unregister_requires_email(client, activities):
    original_participants = list(activities["Chess Club"]["participants"])

    response = client.delete("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "email"]
    assert activities["Chess Club"]["participants"] == original_participants
