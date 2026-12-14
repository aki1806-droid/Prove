"""Controllo dell'API Higgsfield (Seedance 2.5, chiave HF_KEY in progetti/higgsfield-seedance/.env.local).
L'API non ha un endpoint per il saldo (verificato il 14/12/2026: /balance, /credits, /me, /account e simili
rispondono 405; la documentazione non ne cita): il saldo in dollari si legge solo in console.higgsfield.ai.
Questo script verifica che la chiave funzioni con la stima gratuita (POST /estimate) e stampa il listino Seedance.
Non stampa mai la chiave.   python3 hf_api_saldo.py"""
import json, os, sys, urllib.request
from dotenv import dotenv_values

ENV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'higgsfield-seedance', '.env.local')
k = os.getenv('HF_KEY') or dotenv_values(ENV).get('HF_KEY')
if not k:
    sys.exit('HF_KEY mancante')
b = json.dumps({'prompt': 'test', 'duration': 5, 'resolution': '720p', 'aspect_ratio': '9:16'}).encode()
r = urllib.request.Request('https://api.higgsfield.ai/estimate/bytedance/seedance-2.5/text-to-video', data=b,
                           method='POST', headers={'Authorization': 'Key ' + k, 'Content-Type': 'application/json'})
try:
    with urllib.request.urlopen(r, timeout=20) as x:
        print('chiave API Higgsfield: valida')
        print(json.loads(x.read()).get('pricing_description', ''))
except urllib.error.HTTPError as e:
    print('chiave API Higgsfield: errore', e.code, e.read(200).decode('utf8', 'replace'))
print('saldo in dollari: non leggibile via API, solo su console.higgsfield.ai')
