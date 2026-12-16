from llm import call_with_retries

requests_history = []
wait_times = []

def fake_sender(request):
    requests_history.append(request)
    return [200, 'Hello']

def fake_waiter(num_seconds):
    wait_times.append(num_seconds)

def test_success_first_time():
    requests_history.clear()
    wait_times.clear()
    result = call_with_retries(
        'hi',
        fake_sender, 
        fake_waiter)
    assert result == 'Hello'
    assert requests_history == ['hi']
    assert wait_times == []
