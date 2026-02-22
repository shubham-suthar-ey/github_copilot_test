import pytest
from src.app import activities

def test_get_activities_success(client):
    # Arrange: Ensure activities are in initial state

    # Act: Make GET request to /activities
    response = client.get("/activities")

    # Assert: Response is successful and contains expected data
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "participants" in data["Chess Club"]
    assert data["Chess Club"]["max_participants"] == 12

def test_get_activities_no_modification(client):
    # Arrange: Get initial participants count
    initial_response = client.get("/activities")
    initial_data = initial_response.json()
    initial_count = len(initial_data["Chess Club"]["participants"])

    # Act: Make another GET request
    response = client.get("/activities")

    # Assert: Data is unchanged
    assert response.status_code == 200
    data = response.json()
    assert len(data["Chess Club"]["participants"]) == initial_count

@pytest.mark.parametrize("activity_name,email", [
    ("Chess Club", "newstudent@mergington.edu"),
    ("Programming Class", "another@mergington.edu"),
])
def test_signup_success(client, activity_name, email):
    # Arrange: Ensure student is not already signed up
    initial_response = client.get("/activities")
    initial_data = initial_response.json()
    assert email not in initial_data[activity_name]["participants"]

    # Act: Sign up the student
    response = client.post(f"/activities/{activity_name}/signup?email={email}")

    # Assert: Response is successful and student is added
    assert response.status_code == 200
    result = response.json()
    assert "Signed up" in result["message"]

    # Verify state change
    updated_response = client.get("/activities")
    updated_data = updated_response.json()
    assert email in updated_data[activity_name]["participants"]

def test_signup_already_signed_up(client):
    # Arrange: Sign up a student first
    email = "duplicate@mergington.edu"
    activity = "Gym Class"
    client.post(f"/activities/{activity}/signup?email={email}")

    # Act: Try to sign up again
    response = client.post(f"/activities/{activity}/signup?email={email}")

    # Assert: Returns 400 error
    assert response.status_code == 400
    result = response.json()
    assert "already signed up" in result["detail"]

def test_signup_activity_not_found(client):
    # Arrange: Use a non-existent activity
    email = "test@mergington.edu"

    # Act: Attempt signup
    response = client.post(f"/activities/NonExistent/signup?email={email}")

    # Assert: Returns 404 error
    assert response.status_code == 404
    result = response.json()
    assert "Activity not found" in result["detail"]

def test_signup_exceeds_max_participants(client):
    # Arrange: Sign up students until exceeding max for Chess Club (max 12)
    activity = "Chess Club"
    for i in range(15):  # Exceed max
        email = f"extra{i}@mergington.edu"
        client.post(f"/activities/{activity}/signup?email={email}")

    # Act: Check final count
    response = client.get("/activities")
    data = response.json()

    # Assert: Allows exceeding max (current behavior)
    assert len(data[activity]["participants"]) > data[activity]["max_participants"]

def test_unregister_success(client):
    # Arrange: Sign up a student first
    email = "unregister@mergington.edu"
    activity = "Tennis Club"
    client.post(f"/activities/{activity}/signup?email={email}")

    # Act: Unregister the student
    response = client.delete(f"/activities/{activity}/signup?email={email}")

    # Assert: Response is successful and student is removed
    assert response.status_code == 200
    result = response.json()
    assert "Unregistered" in result["message"]

    # Verify state change
    updated_response = client.get("/activities")
    updated_data = updated_response.json()
    assert email not in updated_data[activity]["participants"]

def test_unregister_not_signed_up(client):
    # Arrange: Use an email not signed up
    email = "notsigned@mergington.edu"
    activity = "Art Studio"

    # Act: Attempt unregister
    response = client.delete(f"/activities/{activity}/signup?email={email}")

    # Assert: Returns 400 error
    assert response.status_code == 400
    result = response.json()
    assert "not signed up" in result["detail"]

def test_unregister_activity_not_found(client):
    # Arrange: Use a non-existent activity
    email = "test@mergington.edu"

    # Act: Attempt unregister
    response = client.delete(f"/activities/NonExistent/signup?email={email}")

    # Assert: Returns 404 error
    assert response.status_code == 404
    result = response.json()
    assert "Activity not found" in result["detail"]