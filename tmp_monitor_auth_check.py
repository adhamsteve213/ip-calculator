import os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
import django
django.setup()
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
User = get_user_model()
User.objects.filter(username="monitor_tester").delete()
User.objects.create_user(username="monitor_tester", password="strongpassword123")
client = APIClient()
login = client.post('/api/auth/login/', {'username':'monitor_tester','password':'strongpassword123'}, format='json')
print('LOGIN', login.status_code)
print('LOGIN_BODY', getattr(login, 'data', None))
no_auth = client.post('/api/targets/', {'name':'Example','target':'https://example.com','target_type':'url','is_active':True}, format='json')
print('TARGET_NO_AUTH', no_auth.status_code, getattr(no_auth, 'data', None))
if login.status_code == 200:
    token = login.data['access']
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
    with_auth = client.post('/api/targets/', {'name':'Example','target':'https://example.com','target_type':'url','is_active':True}, format='json')
    print('TARGET_WITH_AUTH', with_auth.status_code, getattr(with_auth, 'data', None))
