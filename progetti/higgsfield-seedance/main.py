"""Esempio: un video Seedance 2.5 (text-to-video) con l'SDK ufficiale Higgsfield (higgsfield-client).

La chiave sta in .env.local (HF_KEY=key-id:key-secret), mai nel repository: il file è escluso da Git.
Uso:  python3 main.py
"""
import os
import sys

import higgsfield_client
from dotenv import load_dotenv
from higgsfield_client import HiggsfieldClientError

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env.local'))

MODELLO = 'bytedance/seedance-2.5/text-to-video'
ARGOMENTI = {
    'prompt': 'A cinematic scene at sunset',
    'duration': 5,
    'resolution': '720p',
    'aspect_ratio': '16:9',
}


def main() -> int:
    if not os.getenv('HF_KEY'):
        print('HF_KEY mancante: aggiungila in .env.local nel formato key-id:key-secret.', file=sys.stderr)
        return 2
    try:
        risultato = higgsfield_client.subscribe(
            MODELLO,
            arguments=ARGOMENTI,
            on_enqueue=lambda rid: print(f'In coda: request_id {rid}', flush=True),
            on_queue_update=lambda s: print(f'Stato: {type(s).__name__}', flush=True),
        )
    except HiggsfieldClientError as e:
        print(f'Errore dell\'API Higgsfield: {e}', file=sys.stderr)
        return 1

    # subscribe restituisce la risposta finale anche quando la richiesta non va a buon fine:
    # lo stato va controllato prima di dichiarare il successo.
    stato = risultato.get('status')
    if stato == 'nsfw':
        print('Richiesta bloccata dalla moderazione (nsfw): nessun video.', file=sys.stderr)
        return 1
    if stato in ('failed', 'canceled'):
        print(f'Richiesta terminata con stato «{stato}»: nessun video.', file=sys.stderr)
        return 1
    url = (risultato.get('video') or {}).get('url')
    if stato != 'completed' or not url:
        print(f'Risposta inattesa (stato {stato!r}, nessun URL del video).', file=sys.stderr)
        return 1
    print(url)
    return 0


if __name__ == '__main__':
    sys.exit(main())
