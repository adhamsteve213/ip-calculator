import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
import django
django.setup()
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
User = get_user_model()
User.objects.filter(username="tmpdiag").delete()
User.objects.create_user(username="tmpdiag", password="strongpassword123")
client = APIClient()
login = client.post('/api/auth/login/', {'username':'tmpdiag','password':'strongpassword123'}, format='json')
print('LOGIN', login.status_code, getattr(login, 'data', None))
if login.status_code == 200:
    token = login.data['access']
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    for path, payload in [
        ('/api/ping', {'host':'google.com'}),
        ('/api/traceroute', {'host':'google.com'}),
        ('/api/dns-lookup', {'host':'google.com','record_type':'A'}),
        ('/api/port-scan', {'host':'google.com','start_port':80,'end_port':82}),
    ]:
        resp = client.post(path, payload, format='json')
        print(path, resp.status_code, getattr(resp, 'data', None))
