MAX_TRIES = 3
MAX_RETRY_AFTER = 30
RATE_LIMITED = 429
WAIT_TIME = 0.5

class LLMError(Exception):
    pass

class PermanentError(LLMError):
    pass

class RetryLimitError(LLMError):
    pass
class RateLimitError(LLMError):
    pass

def is_permanent(status):
    return 400 <= status <= 499 and status != RATE_LIMITED

def call_with_retries(request, sender, waiter):
    tries = 0 
    current_wait_time = WAIT_TIME
    response = sender(request)
    tries += 1

    if is_permanent(response[0]):
        raise PermanentError('Permanent Error, give up retrying') 

    while response[0] != 200 and tries < MAX_TRIES:
        
        if response[0] == RATE_LIMITED and response[2].get('retry-after') is not None:
            retry_time = response[2]['retry-after']                 

            if retry_time > MAX_RETRY_AFTER:
                raise RateLimitError(f'Rate Limit Error, retry wait was {retry_time} more than our {MAX_RETRY_AFTER} max wait time')
            waiter(retry_time)

        else:
            waiter(current_wait_time)

        response = sender(request)
        tries += 1
        current_wait_time *= 2

        if is_permanent(response[0]):
            raise PermanentError('Permanent Error, give up retrying') 

    if response[0] != 200:
        raise RetryLimitError(f'gave up after {tries} tries, last status {response[0]}')
    reply = response[1]
    return reply
