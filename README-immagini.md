# generate_image.py — immagini con l'API OpenAI

Genera **una** immagine PNG 1024x1280 (4:5) da un brief di testo, con
`client.images.generate` e il modello `gpt-image-2.6-flare`, qualità `medium`.

## Una volta sola

```powershell
py -m pip install --upgrade openai
```

## Verifica senza spendere

```powershell
py generate_image.py --prompt-file brief.txt --dry-run
```

Non apre il file della chiave e non chiama OpenAI.

## Generazione

```powershell
py generate_image.py --key-file "C:\percorso\fuori\dal\progetto\chiave.txt" --prompt-file brief.txt
```

Il PNG finisce in `output\prova-AAAAMMGG-HHMMSS.png`; un file esistente non
viene mai sovrascritto.

## Nelle sessioni cloud di Claude

```bash
python3 generate_image.py --prompt-file brief.txt
```

Senza `--key-file`: la chiave è salvata nell'ambiente come segreto di rete per
`api.openai.com` e la aggiunge il proxy. Su Windows questa forma dà errore 401.

## La chiave (su Windows)

- Sta in un file `.txt` **fuori** da questa cartella, con la sola chiave su una riga.
- Lo script la legge al momento della chiamata e non la stampa mai; se il file
  è dentro il progetto, si rifiuta di partire.
- Al comando si passa il percorso del file, mai la chiave: così non resta
  nella cronologia di PowerShell.

## Se fallisce

Una sola richiesta, nessun tentativo automatico (`max_retries=0`). In caso di
errore lo script stampa il codice HTTP e il messaggio di OpenAI e si ferma.
