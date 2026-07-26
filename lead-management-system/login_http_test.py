import urllib.request
import urllib.parse

url = 'http://127.0.0.1:5000/login'
data = urllib.parse.urlencode({'username': 'member', 'password': 'member'}).encode()
req = urllib.request.Request(url, data=data)
with urllib.request.urlopen(req) as resp:
    print('HTTP status:', resp.status)
    print('Final URL:', resp.geturl())
    body = resp.read().decode('utf-8', errors='ignore')
    print('Body length:', len(body))
    print('Body snippet:')
    print(body[:1200])
