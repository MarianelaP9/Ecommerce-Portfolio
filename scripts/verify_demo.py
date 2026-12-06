"""Exercise real local demo checkout. Creates one synthetic order; never calls payment providers."""
from pathlib import Path
from urllib.request import Request, build_opener, HTTPCookieProcessor
from urllib.error import HTTPError
from http.cookiejar import CookieJar
import json, uuid
root=Path(__file__).resolve().parents[1]
env=dict(line.split('=',1) for line in (root/'.env').read_text().splitlines() if '=' in line and not line.startswith('#'))
base='http://127.0.0.1:'+env['BACKEND_PORT']; cookies=CookieJar();owner=build_opener(HTTPCookieProcessor(cookies));guest=build_opener();results=[]
def call(client,method,path,data=None,headers=None):
    request=Request(base+path,data=json.dumps(data).encode() if data is not None else None,method=method,
        headers={'Content-Type':'application/json',**(headers or {})})
    try:
        with client.open(request,timeout=30) as response:return response.status,json.load(response)
    except HTTPError as response:return response.code,json.load(response)
def check(label,condition):
    if not condition: raise AssertionError(label)
    results.append(label)
status,body=call(owner,'POST','/api/auth/login/',{'username':'demo-owner','password':env['DEMO_ADMIN_PASSWORD']});check('Demo owner login',status==200)
status,body=call(owner,'GET','/api/auth/csrf/');check('Masked CSRF token',status==200)
csrf={'X-CSRFToken':body['data']['csrfToken']}
status,body=call(guest,'GET','/api/catalog/productos/');check('Real MongoDB catalog',status==200 and len(body['data'])>=6)
product=next(p for p in body['data'] if p.get('slug')=='demo-product-1')
status,body=call(guest,'GET','/api/catalog/productos/'+product['slug']+'/');check('Variant detail',status==200)
variant=body['data']['variantes'][0];stock=variant['stock']
payload={'clave_checkout':str(uuid.uuid4()),'items':[{'producto_id':str(product['id']),'sku':variant['sku'],'cantidad':1}],
 'contacto':{'nombre':'Compra QA ficticia','email':'checkout@example.test'},'medio_pago':'Transferencia','metodo_entrega':'Retiro','codigo_promocional':'DEMO10'}
status,body=call(guest,'POST','/api/checkout/pedidos/',payload);check('Guest checkout persists real SQL order',status in (200,201));order=body['data']
status,retry=call(guest,'POST','/api/checkout/pedidos/',payload);check('Idempotent checkout',status==200 and retry['data']['id_pedido']==order['id_pedido'])
endpoint='/api/pagos/transferencias/'+str(order['id_pedido'])+'/aprobar/'
status,_=call(guest,'POST',endpoint,{});check('Anonymous approval denied',status in (401,403))
status,_=call(owner,'POST',endpoint,{});check('Cookie-only approval without CSRF denied',status==403)
status,body=call(owner,'POST',endpoint,{},csrf);check('Owner approves synthetic transfer',status==200 and body['data']['estado']=='pagado')
status,_=call(owner,'POST',endpoint,{},csrf);check('Repeated approval is idempotent',status==200)
status,body=call(guest,'GET','/api/catalog/productos/'+product['slug']+'/');current=next(v for v in body['data']['variantes'] if v['sku']==variant['sku'])
check('MongoDB stock decreases exactly once and stays nonnegative',current['stock']==stock-1 and current['stock']>=0)
status,_=call(owner,'GET','/api/tienda/pedidos/'+str(order['id_pedido'])+'/detalle/');check('Owner reads persisted order detail',status==200)
print(json.dumps({'passed':len(results),'checks':results,'providers':'none; manual synthetic transfer only'},indent=2))
