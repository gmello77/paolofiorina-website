# paolofiorina.com

Sito Jekyll di Paolo Fiorina (medico ricercatore, primario di medicina). Tono accademico, sobrio.

## Comandi
- `bundle exec jekyll serve --livereload` sviluppo locale.
- `python3 _tools/controlla.py` build di produzione + controlli (link, JSON-LD, file riservati). Da eseguire prima di ogni push su `production`.

## Convenzioni
- Lingua principale inglese; `media.md` e' in italiano (`lang: it`). Il menu resta sempre in inglese. Testi UI in `_data/i18n.yml`.
- Ogni pagina ha `title` e `description` (usati da jekyll-seo-tag). Descrizioni con i due punti vanno tra virgolette.
- Ogni `permalink` finisce con `/` (l'Apache condiviso non serve URL senza estensione).
- Nessun font o script esterno e nessun analytics (privacy): font di sistema, YouTube solo via `youtube-nocookie.com`.
- Dati personali (indirizzo, telefono, email) solo in `_data/profile.yml`, mai nei testi. Il CV del 2008 conteneva dati di contatto vecchi: non reintrodurli.
- `Gemfile.lock` e' committato. In locale i gem nativi non si compilano in `vendor/`: usare i gem globali (`bundle install --local`).

## Deploy
Branch `production` -> GitHub Actions (`.github/workflows/deploy.yml`) -> FTP. Secret: `FTP_SERVER`, `FTP_USERNAME`, `FTP_PASSWORD`.

## Non committare
`legacy/` (vecchio WordPress con `wp-config.php`) e `*.sql` (dump con dati personali).
