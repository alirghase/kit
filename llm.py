MAX_TRIES = 3

class LLMError(Exception):
    pass

class BadRequestError(LLMError):
    pass


def call_with_retries(request, sender, waiter):
    tries = 0
    response = sender(request)
    tries += 1
    while response[0] != 200 and tries < MAX_TRIES:

        if response[0] == 400:
            raise BadRequestError('Bad request, give up retrying')

        waiter(0.5)
        response = sender(request)
        tries += 1

    if response[0] != 200:
        raise RuntimeError(f'gave up after {tries} tries, last status {response[0]}')
    reply = response[1]
    return reply
    
