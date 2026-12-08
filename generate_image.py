#!/usr/bin/env python3
"""Genera UNA immagine con l'API OpenAI a partire da un brief testuale.

Uso (Windows):
    py generate_image.py --key-file "C:\\percorso\\chiave.txt" --prompt-file brief.txt
    py generate_image.py --prompt-file brief.txt --dry-run

Uso (sessione cloud di Claude, dove il proxy dell'ambiente aggiunge la chiave):
    python3 generate_image.py --prompt-file brief.txt

La chiave viene letta dal file solo al momento della chiamata: non viene mai
stampata, né copiata nel progetto, né messa in variabili d'ambiente.
Una sola richiesta, nessun tentativo automatico.
"""

import argparse
import base64
import re
import sys
from datetime import datetime
from pathlib import Path

MODEL = "gpt-image-2.6-flare"
SIZE = "1024x1280"  # 4:5
QUALITY = "medium"
OUTPUT_FORMAT = "png"
N = 1
TIMEOUT_S = 300
# Senza --key-file si manda questo segnaposto: negli ambienti cloud il proxy lo
# sostituisce con la chiave salvata per api.openai.com. Altrove dà errore 401.
PLACEHOLDER_KEY = "proxy-injected"

PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PROJECT_DIR / "output"


def fail(msg: str, code: int = 1) -> "None":
    print(f"ERRORE: {msg}", file=sys.stderr)
    sys.exit(code)


def read_prompt(path: Path) -> str:
    if not path.is_file():
        fail(f"file del brief non trovato: {path}")
    text = path.read_text(encoding="utf-8-sig").strip()
    if not text:
        fail(f"il brief è vuoto: {path}")
    return text


def read_key(path: Path) -> str:
    """Legge la chiave dal file locale. Non la stampa mai."""
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        fail("file della chiave non trovato (controlla il percorso passato a --key-file)")
    if resolved == PROJECT_DIR or PROJECT_DIR in resolved.parents:
        fail("il file della chiave è dentro la cartella del progetto: spostalo fuori e riprova")
    key = resolved.read_text(encoding="utf-8-sig").strip()
    if not key or any(c.isspace() for c in key):
        fail("il file della chiave deve contenere solo la chiave, su una riga")
    return key


def scrub(text: str, key: str = "") -> str:
    """Toglie da un messaggio la chiave e qualunque cosa le somigli."""
    if key:
        text = text.replace(key, "[chiave]")
    return re.sub(r"sk-[A-Za-z0-9_\-*\.]{4,}", "[chiave]", text)


def free_output_path() -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    candidate = OUTPUT_DIR / f"prova-{stamp}.{OUTPUT_FORMAT}"
    i = 2
    while candidate.exists():
        candidate = OUTPUT_DIR / f"prova-{stamp}-{i}.{OUTPUT_FORMAT}"
        i += 1
    return candidate


def main() -> None:
    ap = argparse.ArgumentParser(description="Genera una immagine PNG con l'API OpenAI.")
    ap.add_argument("--key-file", type=Path,
                    help="percorso del file .txt che contiene SOLO la chiave API (fuori dal progetto); "
                         "si omette dove la chiave la aggiunge il proxy dell'ambiente")
    ap.add_argument("--prompt-file", type=Path, required=True,
                    help="file di testo con il brief dell'immagine")
    ap.add_argument("--dry-run", action="store_true",
                    help="controlla tutto senza aprire il file della chiave e senza chiamare OpenAI")
    args = ap.parse_args()

    prompt = read_prompt(args.prompt_file)
    out_path = free_output_path()

    print(f"modello:   {MODEL}")
    print(f"formato:   {OUTPUT_FORMAT.upper()} {SIZE} (4:5), qualità {QUALITY}, n={N}")
    print(f"brief:     {args.prompt_file} ({len(prompt)} caratteri)")
    print(f"tentativi: nessuno automatico (max_retries=0)")

    if args.dry_run:
        print(f"uscita:    {out_path} (non creata)")
        print("DRY-RUN: file della chiave non aperto, nessuna richiesta a OpenAI.")
        return

    try:
        from openai import APIConnectionError, APIStatusError, OpenAI
    except ImportError:
        fail("SDK OpenAI non installato. Esegui:  py -m pip install --upgrade openai")

    if args.key_file is None:
        key = PLACEHOLDER_KEY
        print("chiave:    nessun file, la aggiunge il proxy dell'ambiente")
    else:
        key = read_key(args.key_file)
        print("chiave:    letta dal file locale")
    client = OpenAI(api_key=key, max_retries=0, timeout=TIMEOUT_S)

    print("richiesta: una sola chiamata a client.images.generate ...")
    try:
        result = client.images.generate(
            model=MODEL,
            prompt=prompt,
            size=SIZE,
            quality=QUALITY,
            output_format=OUTPUT_FORMAT,
            n=N,
        )
    except APIStatusError as e:
        body = e.body if isinstance(e.body, dict) else {}
        err = body.get("error", body) if isinstance(body, dict) else {}
        print(f"ERRORE: OpenAI ha risposto HTTP {e.status_code}", file=sys.stderr)
        for field in ("type", "code", "param"):
            if isinstance(err, dict) and err.get(field):
                print(f"  {field}: {scrub(str(err[field]), key)}", file=sys.stderr)
        print(f"  messaggio: {scrub(str(getattr(e, 'message', e)), key)}", file=sys.stderr)
        if e.status_code == 401 and args.key_file is None:
            print("  Senza --key-file la chiave deve aggiungerla il proxy dell'ambiente: "
                  "qui non c'è, passa --key-file.", file=sys.stderr)
        print("Nessun nuovo tentativo è stato fatto.", file=sys.stderr)
        sys.exit(1)
    except APIConnectionError as e:
        print(f"ERRORE: connessione a OpenAI non riuscita ({type(e).__name__}): "
              f"{scrub(str(e), key)}", file=sys.stderr)
        print("Nessun nuovo tentativo è stato fatto.", file=sys.stderr)
        sys.exit(1)
    finally:
        del key

    b64 = result.data[0].b64_json if result.data else None
    if not b64:
        fail("la risposta non contiene dati immagine (b64_json assente)")

    OUTPUT_DIR.mkdir(exist_ok=True)
    # "xb": fallisce se il file esiste già, quindi non sovrascrive mai.
    while True:
        try:
            with open(out_path, "xb") as f:
                f.write(base64.b64decode(b64))
            break
        except FileExistsError:
            out_path = free_output_path()

    print(f"PNG salvato: {out_path}")


if __name__ == "__main__":
    main()
