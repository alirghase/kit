MAX_TRIES = 3
RATE_LIMITED = 429

class LLMError(Exception):
    pass

class PermanentError(LLMError):
    pass

class RetryLimitError(LLMError):
    pass

def is_permanent(status):
    return 400 <= status <= 499 and status != RATE_LIMITED

def call_with_retries(request, sender, waiter):
    tries = 0
    response = sender(request)
    tries += 1

    if is_permanent(response[0]):
        raise PermanentError('Permanent Error, give up retrying') 

    while response[0] != 200 and tries < MAX_TRIES:

        waiter(0.5)
        response = sender(request)
        tries += 1

        if is_permanent(response[0]):
            raise PermanentError('Permanent Error, give up retrying') 

    if response[0] != 200:
        raise RetryLimitError(f'gave up after {tries} tries, last status {response[0]}')
    reply = response[1]
    return reply
    
