count = 0
wait_times = []

def fake_sender(request):
    global count
    count += 1
    return [200, 'Hello']

def fake_waiter(num_seconds):
    wait_times.append(num_seconds)
