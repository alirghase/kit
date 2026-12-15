def call_with_retries(request, sender, waiter):
    response = sender(request)
    reply = response[1]
    return reply
