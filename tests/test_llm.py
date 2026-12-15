from llm import call_with_retries

count = 0
wait_times = []

def fake_sender(request):
    global count
    count += 1
    return [200, 'Hello']

def fake_waiter(num_seconds):
    wait_times.append(num_seconds)

def test_success_first_time():
    result = call_with_retries(
        'hi',
        fake_sender, 
        fake_waiter)
    assert result == 'Hello'
    assert count == 1
    assert wait_times == []
