# tests/e2e/test_auth_e2e.py
import pytest
import uuid


def register_user_via_ui(page, base_url, username, email, password):
    """Helper: fills and submits the registration form via the actual UI."""
    page.goto(f'{base_url}register')
    page.fill('#username', username)
    page.fill('#email', email)
    page.fill('#first_name', 'Test')
    page.fill('#last_name', 'User')
    page.fill('#password', password)
    page.fill('#confirm_password', password)
    page.click('button:text("Register")')


def wait_for_alert_or_fail_with_reason(page, expected_locator_id, timeout=15000):
    """
    Waits for the expected alert (success or error) to become visible.
    If it never appears, or the OTHER alert appears instead, fails with
    the actual error text embedded in the assertion message.
    """
    expected = page.locator(f'#{expected_locator_id}')
    other_id = 'errorAlert' if expected_locator_id == 'successAlert' else 'successAlert'
    other = page.locator(f'#{other_id}')

    try:
        expected.wait_for(state='visible', timeout=timeout)
        page.wait_for_timeout(500)
        return expected
    except Exception:
        if other.is_visible():
            other_text_id = 'errorMessage' if other_id == 'errorAlert' else 'successMessage'
            other_text = page.inner_text(f'#{other_text_id}')
            pytest.fail(
                f"Expected #{expected_locator_id} to appear, but #{other_id} "
                f"appeared instead with message: {other_text!r}"
            )
        pytest.fail(
            f"Neither #{expected_locator_id} nor #{other_id} became visible. "
            f"Current URL: {page.url}. "
            f"Page content snippet: {page.content()[:500]!r}"
        )


# ---------------------------------------------------------------------------
# Positive scenarios
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_valid_data_shows_success(page, fastapi_server):
    """
    Register with valid data. Registration redirects to /login on success
    rather than showing an in-page alert.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2euser_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, fastapi_server, username, email, "SecurePass123!")

    page.wait_for_url(f"{fastapi_server}login", timeout=15000)
    assert "/login" in page.url


@pytest.mark.e2e
def test_login_valid_credentials_shows_success(page, fastapi_server):
    """
    Register (redirects to /login), then log in with correct credentials
    and confirm the success message appears and the token is stored.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2elogin_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123!"

    register_user_via_ui(page, fastapi_server, username, email, password)
    page.wait_for_url(f"{fastapi_server}login", timeout=15000)

    page.fill('#username', username)
    page.fill('#password', password)
    page.click('button:text("Sign in")')

    wait_for_alert_or_fail_with_reason(page, 'successAlert')
    assert "successful" in page.inner_text('#successMessage').lower()

    token = page.evaluate("() => localStorage.getItem('access_token')")
    assert token is not None and len(token) > 0


# ---------------------------------------------------------------------------
# Negative scenarios
# ---------------------------------------------------------------------------
@pytest.mark.e2e
def test_register_short_password_shows_error(page, fastapi_server):
    """
    Register with a password that's too short. Front-end validation should
    catch this and display an error without reaching the server.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2eshort_{unique}"
    email = f"{username}@example.com"

    register_user_via_ui(page, fastapi_server, username, email, "short")

    wait_for_alert_or_fail_with_reason(page, 'errorAlert')
    assert "8 characters" in page.inner_text('#errorMessage')


@pytest.mark.e2e
def test_login_wrong_password_shows_error(page, fastapi_server):
    """
    Register (redirects to /login), then attempt login with the wrong
    password and confirm the server returns 401 and the UI shows an error.
    """
    unique = uuid.uuid4().hex[:8]
    username = f"e2ewrong_{unique}"
    email = f"{username}@example.com"
    password = "SecurePass123!"

    register_user_via_ui(page, fastapi_server, username, email, password)
    page.wait_for_url(f"{fastapi_server}login", timeout=15000)

    page.fill('#username', username)
    page.fill('#password', 'WrongPassword999!')
    page.click('button:text("Sign in")')

    wait_for_alert_or_fail_with_reason(page, 'errorAlert')
    assert "invalid" in page.inner_text('#errorMessage').lower()