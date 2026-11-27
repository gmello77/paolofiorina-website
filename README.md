# paolofiorina.com

Sito statico di Paolo Fiorina (Jekyll). Sostituisce il vecchio WordPress, ora archiviato in `legacy/` (ignorato da git).

## Sviluppo locale

```sh
bundle install
bundle exec jekyll serve --livereload   # http://localhost:4000
python3 _tools/controlla.py             # controlli prima di pubblicare
```

## Contenuti

| Cosa | Dove |
|---|---|
| Nome, ruolo, struttura, email, ORCID | `_data/profile.yml` (i campi vuoti non vengono mostrati) |
| Pubblicazioni | `_data/publications.yml` (aggiungere `doi` e `pmid` per i link) |
| Pagine | `about.md`, `research.md`, `media.md`, `contact.html`, `index.html` |
| Foto | `assets/images/paolo-fiorina.jpg` (la home la mostra solo se il file esiste) |

Per aggiungere una pubblicazione, copiare una voce di `_data/publications.yml` con `section`, `authors`, `title`, `journal`, `year`, `citation`.
`_tools/importa_bibliografia.py` e' lo script usato una volta per convertire la bibliografia WordPress.

## Deploy

Push su `production` (o *Run workflow* da GitHub Actions): build, `_tools/controlla.py`, upload FTP.

```sh
git checkout production && git merge main && git push origin production
```

Secret da configurare nel repo GitHub: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`.
Variabile opzionale `FTP_SERVER_DIR` (default `www.paolofiorina.com/`).
Se dopo un deploy il server risponde 500, eliminare `.htaccess` via FTP.

## Da completare

- Foto del professore (quella del 2008 e' sul server di produzione: `wp-content/uploads/2008/02/paolo_fiorina.jpg`).
- `_data/profile.yml`: struttura attuale, email, ORCID.
- CV e bibliografia sono fermi al 2007: aggiornare `about.md` e `_data/publications.yml`.
- Verificare che i tre video in `media.md` siano ancora online.
