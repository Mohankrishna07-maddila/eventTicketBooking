from fastapi import status

def test_signup(client):
    response = client.post(
        "/auth/signup",
        json={
            "username": "shiva_user",
            "email": "shiva@example.com",
            "password": "securepassword123"
        }
    )
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert "user_id" in data
    assert data["email"] == "shiva@example.com"
    assert "signed up successfully" in data["message"]

def test_login(client):
    # Perform login
    response = client.post(
        "/auth/login",
        json={
            "email": "shiva@example.com",
            "password": "securepassword123"
        }
    )
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "shiva@example.com"
    assert "message" in data
    assert data["message"] == "Login successful"

def test_reset_password(client):
    response = client.post(
        "/auth/reset-password",
        json={"email": "shiva@example.com"}
    )
    assert response.status_code == status.HTTP_200_OK
    assert "Password reset email sent" in response.json()["message"]
