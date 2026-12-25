# Transcrire un dessin terrain — protocole d'acceptation
## 1. Lire avant de dessiner
Déterminer les limites de l'espace représenté (rectangle abstrait, pas nécessairement terrain réel). Compter tous les joueurs par couleur et rôle, les buts, coupelles, ballons, zones et flèches. Identifier le sens de jeu si explicite. Pour un support oblique, convertir mentalement les coins du quadrilatère vers un rectangle normalisé (x gauche→droite, y haut→bas, 0 à 100). Si un point est hors des limites, ne pas le placer arbitrairement : étendre le cadre logique puis marquer la zone, ou demander une clarification. Distinguer une trajectoire en pointillé d'une passe, une flèche courbe d'une course/d'un dribble uniquement si la légende de Pep le confirme.
## 2. Contrat JSON v1
- title : texte de titre, view = perspective ou top.
- objects : chaque élément a id unique, kind = player/joker/cone/ball/goal, at = [x,y], color pour player/joker, label facultatif, faces pour goal (up/down/left/right), width normalisée du mini-but.
- arrows : kind=pass/run/dribble, points=[[x,y],...], color et label facultatifs. Pas de numérotation ajoutée si non présente dans le dessin. Les points orientent les flèches.
- zones : points polygonaux, color facultatif. 
- Les 5 couleurs disponibles sont white/black/yellow/red/blue. Une légende ou couleur différente doit être signalée et adaptée avant rendu.
- Les symboles sont éditables individuellement dans SVG; le JSON constitue l'original à modifier pour régénération reproductible.
## 3. Rendu et vérification
    python3 outils/schema.py validate prive/seances/ID/croquis.json
    python3 outils/schema.py render prive/seances/ID/croquis.json prive/seances/ID/croquis-v1.svg
Ouvrir SVG dans Safari ou un logiciel vectoriel; comparer au papier côte à côte. Le style graphique s'inspire de l'exemple fourni : gazon rayé, perspective, marquage blanc, noir/blanc, jaune, flèches pleines/pointillées. Les choix graphiques sont originaux; pas de logos/habillage du site.
| Contrôle | Critère |
|---|---|
| Quantité | Même nombre d'objets par type et couleur |
| Position | Écart visuel minime et relations conservées (proposition de tolérance 3% de dimension, à valider) |
| Direction | Chaque trajet possède même origine, destination et orientation |
| Séquence | Numéros uniquement lorsqu'ils sont indiqués |
| Fidélité | Aucun élément illisible interprété comme certain |
| Usage | Lisible, sans chevauchement empêchant compréhension |
Si croquis incomplet : produire un relevé des questions et attendre réponse avant validation. Exemple livré fictif, non copie du screenshot. Limites actuelles : aucun OCR spécialisé, pas de détection automatique ni éditeur graphique intégré, géométrie et symboles de base; les dessins plus complexes nécessitent extension du moteur.
