"""Generate local configuration; never reuse another installation's secrets."""
from pathlib import Path
import argparse, secrets, base64, re, os
root=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('--production',action='store_true')
p.add_argument('--name',help='Unique installation ID, lowercase letters, digits and underscores')
a=p.parse_args()
target=root/'deploy/.env' if a.production else root/'.env'
if target.exists(): raise SystemExit('Configuration exists; refusing to overwrite it.')
s=(root/('.env.example' if not a.production else 'deploy/produccion.env.example')).read_text(encoding='utf8')
name=a.name or ('store_'+secrets.token_hex(6) if a.production else None)
if name and not re.fullmatch(r'[a-z][a-z0-9_]{2,40}',name): raise SystemExit('Invalid installation ID')
values={'DJANGO_SECRET_KEY':secrets.token_urlsafe(64),'POSTGRES_PASSWORD':secrets.token_urlsafe(32),'MONGO_PASSWORD':secrets.token_urlsafe(32)}
for key in ('PAYMENT_CREDENTIALS_KEY','GOOGLE_OAUTH_TOKEN_ENCRYPTION_KEY','INSTAGRAM_TOKEN_ENCRYPTION_KEY'):
    values[key]=base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
if name:
    values.update(INSTALLATION_ID=name,COMPOSE_PROJECT_NAME=name.replace('_','-'),POSTGRES_DB=name,POSTGRES_USER=name,MONGO_DB_NAME=name,MONGO_USER=name)
if not a.production: values['DEMO_ADMIN_PASSWORD']=secrets.token_urlsafe(24)
for key,value in values.items(): s=re.sub(r'^'+key+r'=.*$',key+'='+value,s,flags=re.M)
if not a.production: s += '\nDEMO_ADMIN_PASSWORD='+values['DEMO_ADMIN_PASSWORD']+'\n'
target.write_text(s,encoding='utf8',newline='\n')
if os.name!='nt': target.chmod(0o600)
print('Created ignored local configuration. Secret values are never printed.')
if a.production: print('Complete DOMAIN and customer settings before starting production.')
