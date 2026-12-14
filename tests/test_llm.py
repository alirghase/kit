count = 0

def fake_sender(request):
    global count
    count += 1
    return [200, 'Hello']
