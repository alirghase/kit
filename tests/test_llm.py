import pytest

from llm import PermanentError, RetryLimitError, call_with_retries

requests_history = []
wait_times = []
scripted_responses = [
    [529, 'Overloaded'],
    [200, 'Hello']
]

def fake_sender(request):
    requests_history.append(request)
    idx = len(requests_history) - 1
    return scripted_responses[idx]

def fake_waiter(num_seconds):
    wait_times.append(num_seconds)

def test_success_first_time():
    scripted_responses.clear()
    scripted_responses.append([200, 'Hello'])
    requests_history.clear()
    wait_times.clear()
   
    result = call_with_retries(
        'hi',
        fake_sender, 
        fake_waiter)
    
    assert result == 'Hello'
    assert requests_history == ['hi']
    assert wait_times == []

def test_overloaded_then_success():
    scripted_responses.clear()
    scripted_responses.append([529, 'Overloaded'])
    scripted_responses.append([200, 'Hello'])
    requests_history.clear()
    wait_times.clear()

    result = call_with_retries(
        'hi',
        fake_sender, 
        fake_waiter
    )
    
    assert result == 'Hello'
    assert requests_history == ['hi', 'hi']
    assert wait_times == [0.5]

def test_overloaded_every_time():
    scripted_responses.clear()
    scripted_responses.append([529, 'Overloaded'])
    scripted_responses.append([529, 'Overloaded'])
    scripted_responses.append([529, 'Overloaded'])

    requests_history.clear()
    wait_times.clear()

    with pytest.raises(RetryLimitError):
        call_with_retries(
            'hi', 
            fake_sender, 
            fake_waiter
        )
    assert requests_history == ['hi', 'hi', 'hi']
    assert wait_times == [0.5, 0.5]

def test_bad_request():
    scripted_responses.clear()
    scripted_responses.append([400, 'Bad Request'])

    requests_history.clear()
    wait_times.clear()

    with pytest.raises(PermanentError):
        call_with_retries(
            'hi', 
            fake_sender, 
            fake_waiter
        )
    
    assert requests_history == ['hi']
    assert wait_times == []

def test_auth_error():
    scripted_responses.clear()
    scripted_responses.append([401, 'No auth'])

    requests_history.clear()
    wait_times.clear()

    with pytest.raises(PermanentError):
        call_with_retries(
            'hi', 
            fake_sender, 
            fake_waiter
        )
    
    assert requests_history == ['hi']
    assert wait_times == []