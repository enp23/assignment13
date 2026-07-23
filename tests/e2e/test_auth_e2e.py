# tests/e2e/test_auth_e2e.py
import pytest
import uuid


def register_user_via_ui(page, username, email, password):
    """Helper: fills and submits the registration form via the actual UI."""
    page.goto('http://localhost:8000/register')
    page.fill('#username', username)
    page.fill('#email', email)
    page.fill('#first_name', 'Test')
    page.fill('#last_name', 'User')
    page.fill('#password', password)
    page.fill('#confirm_password', password)
    page.click('button:text("Register")')


# ---------------------------------------------------------------------------
# Positive scenarios
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_valid_data_shows_success(page, fastapi_server):
    """
    Register with valid data (proper email format, password meeting
    length/complexity requirements) and confirm the success message appears.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2euser_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, username, email, "SecurePass123")

    success_alert = page.locator('#successAlert')
    success_alert.wait_for(state='visible', timeout=5000)
    assert success_alert.is_visible()
    assert "Registration successful" in page.inner_text('#successMessage')


@pytest.mark.e2e
def test_login_valid_credentials_shows_success(page, fastapi_server):
    """
    Log in with correct credentials and confirm the success message appears
    and the access token is actually stored.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2elogin_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123"

    # Register first via the UI, so this test is self-contained
    register_user_via_ui(page, username, email, password)
    page.locator('#successAlert').wait_for(state='visible', timeout=5000)

    page.goto('http://localhost:8000/login')
    page.fill('#username', username)
    page.fill('#password', password)
    page.click('button:text("Sign in")')

    success_alert = page.locator('#successAlert')
    success_alert.wait_for(state='visible', timeout=5000)
    assert success_alert.is_visible()
    assert "Login successful" in page.inner_text('#successMessage')

    # Confirm the access token was actually stored
    token = page.evaluate("() => localStorage.getItem('access_token')")
    assert token is not None and len(token) > 0


# ---------------------------------------------------------------------------
# Negative scenarios
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_short_password_shows_error(page, fastapi_server):
    """
    Register with a password that's too short. This should be caught by
    the front-end validation, displaying an error without reaching the server.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2eshort_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, username, email, "short")

    error_alert = page.locator('#errorAlert')
    error_alert.wait_for(state='visible', timeout=5000)
    assert error_alert.is_visible()
    assert "at least 8 characters" in page.inner_text('#errorMessage')


@pytest.mark.e2e
def test_login_wrong_password_shows_error(page, fastapi_server):
    """
    Log in with an incorrect password. The server should return 401,
    and the UI should display an invalid credentials error message.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2ewrong_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123"

    register_user_via_ui(page, username, email, password)
    page.locator('#successAlert').wait_for(state='visible', timeout=5000)

    page.goto('http://localhost:8000/login')
    page.fill('#username', username)
    page.fill('#password', 'WrongPassword999')
    page.click('button:text("Sign in")')

    error_alert = page.locator('#errorAlert')
    error_alert.wait_for(state='visible', timeout=5000)
    assert error_alert.is_visible()
    assert "Invalid username or password" in page.inner_text('#errorMessage')