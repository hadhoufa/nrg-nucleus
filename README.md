# nrg-nucleus
Cloud Diagnostic Kernel

L'analyse de logs vit maintenant dans **Storm** (`hadhoufa/storm`, privé) :
`python storm.py logs CHEMIN... --fail-under N`. Ce dépôt ne fait qu'appeler
Storm depuis GitHub Actions.

## Prérequis (une fois)

1. PAT **fine-grained** sur `hadhoufa/storm` : accès `Contents: Read`.
2. Ici : *Settings → Secrets and variables → Actions → New repository secret*,
   nom exact `STORM_TOKEN`.
3. Lancer *Actions → NRG Analyze Logs → Run workflow* (ou pousser un commit).

Sans le secret, le job échoue avec un message explicite (fail-closed).

## Comportement

- Scan récursif des `.log` / `.txt` du dépôt.
- Score /100 : crash, ANR, crash natif (SIGSEGV…), watchdog, mémoire, graphismes, permissions.
- `--fail-under` (défaut 50) : code retour 1 + annotation si un score passe sous le seuil.
- Lecture seule : aucun fichier modifié.