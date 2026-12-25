# Utiliser le projet sur Mac

Conseillé pour les vidéos de match, trop lourdes pour une session cloud, et nécessaire pour calibrer pitch-replay.

1. Installe Claude Code : <https://code.claude.com/docs/en/setup>. Installe aussi [Homebrew](https://brew.sh/), puis :

```bash
brew install python@3.12 git uv ffmpeg
```

2. Récupère le projet :

```bash
git clone https://github.com/mattdbs10-a11y/maillot.git
```

3. Dans le dossier `maillot`, lance le diagnostic :

```bash
python3 outils/pep.py diagnostic
```

4. Lance `claude` dans ce dossier, puis `/referentiel`.

Si le diagnostic signale que `drawtext` manque, ta version de ffmpeg ne sait pas incruster le temps : installe une version complète (`brew install ffmpeg-full`, puis suis les indications affichées pour l'ajouter au PATH).

Place les vidéos dans `prive/`. Les fichiers restent sur le Mac, mais **les images et textes lus par Claude sont envoyés à Anthropic** : ce n'est pas une analyse hors ligne. Vérifie avec le club l'autorisation de filmer et d'exploiter les images de mineurs.
