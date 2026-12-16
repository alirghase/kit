def call_with_retries(request, sender, waiter):
    response = sender(request)
    while response[0] != 200:
        waiter(0.5)
        response = sender(request)
    reply = response[1]
    return reply
