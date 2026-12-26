"""Safety check: the test browser can't reach VEX's feedback server."""
import pytest

pytestmark = [pytest.mark.blocks, pytest.mark.feedback]


def test_tb47_feedback_server_is_blocked(app, feedback_lock):
    """TB-47: no test can reach the feedback server."""
    answer = app.page.evaluate("""() => fetch('https://prodfeedback.vexcode.cloud/', {mode: 'no-cors'})
        .then(() => 'reachable', () => 'blocked')""")
    feedback_lock.clear()      # this check itself asks for the address
    assert answer == "blocked", "The feedback server can be reached: a mistake in a test could message VEX"
