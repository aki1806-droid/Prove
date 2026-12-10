"""Un'immagine con l'API Higgsfield (SDK higgsfield-client).
Uso: python3 immagine.py <modello> "<prompt>" [aspect_ratio] [uscita.png]
La chiave HF_KEY si legge da .env.local (escluso da Git) e non si stampa mai."""
import os
import sys
import urllib.request

import higgsfield_client
from dotenv import load_dotenv
from higgsfield_client import HiggsfieldClientError

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '.env.local'))


def main() -> int:
    modello, prompt = sys.argv[1], sys.argv[2]
    formato = sys.argv[3] if len(sys.argv) > 3 else '16:9'
    uscita = sys.argv[4] if len(sys.argv) > 4 else None
    try:
        r = higgsfield_client.subscribe(modello, arguments={'prompt': prompt, 'aspect_ratio': formato},
                                        on_enqueue=lambda rid: print(f'In coda: {rid}', flush=True))
    except HiggsfieldClientError as e:
        print(f'Errore dell\'API Higgsfield: {e}', file=sys.stderr)
        return 1
    stato = r.get('status')
    if stato != 'completed':
        motivo = 'bloccata dalla moderazione' if stato == 'nsfw' else f'stato «{stato}»'
        print(f'Nessuna immagine: richiesta {motivo}.', file=sys.stderr)
        return 1
    immagini = r.get('images') or []
    url = immagini[0].get('url') if immagini else None
    if not url:
        print('Risposta completata ma senza URL dell\'immagine.', file=sys.stderr)
        return 1
    print(url)
    if uscita:
        urllib.request.urlretrieve(url, uscita)
        print(f'Salvata in {uscita}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
