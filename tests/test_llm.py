import pytest

from llm import PermanentError, RateLimitError, RetryLimitError, call_with_retries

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

# Test 1: 200 --> returns 'Hello', 1 send, no waits
def test_success_first_time():
    scripted_responses.clear()
    scripted_responses.append([200, 'Hello'])
    requests_history.clear()
    wait_times.clear()
   
    result = call_with_retries(
        'hi',
        fake_sender, 
        fake_waiter
    )
    
    assert result == 'Hello'
    assert requests_history == ['hi']
    assert wait_times == []

# Test 2: 529, 200 -> returns 'Hello', 2 sends, 1 wait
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

# Test 3: 529, 529, 529 -> RetryLimitError, 3 sends, 2 waits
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
    assert wait_times == [0.5, 1.0]

# Test 4: 400 -> PermanentError, 1 send, no waits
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

# Test 5: 401 -> PermanentError, 1 send, no waits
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

# Test 6: 529, 529, 400 -> PermanentError, 3 sends, 2 waits
def test_overloaded_then_bad_request():
    scripted_responses.clear()
    scripted_responses.append([529, 'Overloaded'])
    scripted_responses.append([529, 'Overloaded'])
    scripted_responses.append([400, 'Bad Request'])

    requests_history.clear()
    wait_times.clear()

    with pytest.raises(PermanentError):
        call_with_retries(
            'hi', 
            fake_sender, 
            fake_waiter
        )
    
    assert requests_history == ['hi', 'hi', 'hi']
    assert wait_times == [0.5, 1.0] 

# Test 7: 429, 200 -> returns 'Hello', 2 send, 1 wait
def test_rate_limited_then_success():
    scripted_responses.clear()
    scripted_responses.append([429, 'Rate Limit reached, Retry Later', {'retry-after': 5}])
    scripted_responses.append([200, 'Hello', {}])

    requests_history.clear()
    wait_times.clear()

    result = call_with_retries(
        'hi', 
        fake_sender, 
        fake_waiter
    )
    
    assert result == 'Hello'
    assert requests_history == ['hi', 'hi']
    assert wait_times == [5]

# Test 8: 429, 529, 200 -> returns 'Hello', with 3 sends, 2 waits
def test_rate_limited_overloaded_then_success():
    scripted_responses.clear()
    scripted_responses.append([429, 'Rate Limit reached, Retry Later', {'retry-after': 5}])
    scripted_responses.append([529, 'Overloaded', {}])
    scripted_responses.append([200, 'Hello', {}])
    
    requests_history.clear()
    wait_times.clear()

    result = call_with_retries(
        'hi', 
        fake_sender, 
        fake_waiter
    )

    assert result == 'Hello'
    assert requests_history == ['hi', 'hi', 'hi']
    assert wait_times == [5, 1.0]

# Test 9: 429 -> Permanent Error, 1 send, 0 waits
def test_rate_limited_wait_too_long():
    scripted_responses.clear()
    scripted_responses.append([429, 'Rate Limit reached, Retry Later', {'retry-after': 35}])
    
    requests_history.clear()
    wait_times.clear()

    with pytest.raises(RateLimitError):
        call_with_retries(
            'hi', 
            fake_sender, 
            fake_waiter
        )

    assert requests_history == ['hi']
    assert wait_times == []

# Test 10: 429, 200 -> Returns 'Hello', 2 sends, 1 wait
def test_rate_limited_no_retry_after_then_success():
    scripted_responses.clear()
    scripted_responses.append([429, 'Rate Limit reached, Retry Later', {}])
    scripted_responses.append([200, 'Hello', {}])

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
