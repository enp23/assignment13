# tests/e2e/test_auth_e2e.py
import pytest
import uuid


def register_user_via_ui(page, base_url, username, email, password):
    """Helper: fills and submits the registration form via the actual UI."""
    page.goto(f'{base_url}register')
    page.screenshot(path="/tmp/register_page_debug.png")  # DIAGNOSTIC
    print(f"DEBUG - page title: {page.title()}")
    print(f"DEBUG - page URL after goto: {page.url}")
    print(f"DEBUG - page content snippet: {page.content()[:500]}")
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
    unique = uuid.uuid4().hex[:8]
    username = f"e2euser_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, fastapi_server, username, email, "SecurePass123")

    success_alert = page.locator('#successAlert')
    success_alert.wait_for(state='visible', timeout=15000)
    assert success_alert.is_visible()
    assert "Registration successful" in page.inner_text('#successMessage')


@pytest.mark.e2e
def test_login_valid_credentials_shows_success(page, fastapi_server):
    unique = uuid.uuid4().hex[:8]
    username = f"e2elogin_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123"

    register_user_via_ui(page, fastapi_server, username, email, password)
    page.locator('#successAlert').wait_for(state='visible', timeout=15000)

    page.goto(f'{fastapi_server}login')
    page.fill('#username', username)
    page.fill('#password', password)
    page.click('button:text("Sign in")')

    success_alert = page.locator('#successAlert')
    success_alert.wait_for(state='visible', timeout=15000)
    assert success_alert.is_visible()
    assert "Login successful" in page.inner_text('#successMessage')

    token = page.evaluate("() => localStorage.getItem('access_token')")
    assert token is not None and len(token) > 0


# ---------------------------------------------------------------------------
# Negative scenarios
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_short_password_shows_error(page, fastapi_server):
    unique = uuid.uuid4().hex[:8]
    username = f"e2eshort_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, fastapi_server, username, email, "short")

    error_alert = page.locator('#errorAlert')
    error_alert.wait_for(state='visible', timeout=15000)
    assert error_alert.is_visible()
    assert "at least 8 characters" in page.inner_text('#errorMessage')


@pytest.mark.e2e
def test_login_wrong_password_shows_error(page, fastapi_server):
    unique = uuid.uuid4().hex[:8]
    username = f"e2ewrong_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123"

    register_user_via_ui(page, fastapi_server, username, email, password)
    page.locator('#successAlert').wait_for(state='visible', timeout=15000)

    page.goto(f'{fastapi_server}login')
    page.fill('#username', username)
    page.fill('#password', 'WrongPassword999')
    page.click('button:text("Sign in")')

    error_alert = page.locator('#errorAlert')
    error_alert.wait_for(state='visible', timeout=15000)
    assert error_alert.is_visible()
    assert "Invalid username or password" in page.inner_text('#errorMessage')