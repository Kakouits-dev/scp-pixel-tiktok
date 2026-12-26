# Guide des épisodes « Dr Pixel » — format v3 « horreur rétro » (validé par le propriétaire)

Chaque épisode est un fichier Python `drpixel/episodes/epNNN.py` (NNN = numéro d'épisode sur 3 chiffres,
le suivant dans la liste). Le pousser lance le workflow GitHub **« Rendu Dr Pixel »** (6 à 12 minutes) qui :
génère la voix Gemini **Charon** d'un seul bloc, la cale scène par scène, rend la vidéo 1080×1920 à 30 i/s
avec effets, transitions et bande-son, et la publie en release `dp-NNN` (ou `dp-NNN-rX` si `META["rev"] = X`)
avec 6 images `apercu_*.jpg` :
`https://github.com/alexandrebeaudin56530-ai/scp-pixel-tiktok/releases/download/<tag>/<META["file"]>`

**Deux modèles, à lire tous les deux :**
- `drpixel/episodes/ep020.py` (SCP-1048) : la **structure** (scènes, plans minutés, humour, bruitages).
- `drpixel/episodes/ep027.py` (SCP-166) : le **niveau visuel à atteindre** depuis le 24/12/2026 (décors en matières éclairées, gros plans
  joués en pixel art à plat, plans calés sur les mots). C'est lui qu'il faut égaler à chaque épisode, avec des décors et des idées nouvelles.

Outils communs : `fx.py` (scène, textes, effets, gros plans, sons), `decor.py` (matières, sols, lumière, brume), `face.py` + `mains.py`
(visages et gestes, dessinés à plat), `sculpt.py` (volumes en pixel art, pour un objet ou une statue), `chars.py` (le docteur en pied, les agents), `lib.py` (dessin de base),
`hd.py` (rendu final : ne pas y toucher). Les anciens épisodes (ep003 à ep019, sans `FORMAT`) ne sont plus des modèles.

## 1. Ce qu'un épisode doit définir

- `FORMAT = "v3"` (obligatoire, active le nouveau rendu).
- `SCENES` : 5 à 8 classes de scène. Chacune a `dur` (durée minimale) et `frame(self, t)` qui renvoie
  **`(image, caméra, calque_textes, effets)`** :
  - `image` : RGBA 180×320 (décor + personnages) ;
  - `caméra` : `None` ou `(zoom, cx, cy)` en pixels natifs, zoom appliqué en haute définition (push-in lents 1 → 1,3) ;
  - `calque_textes` : `new(W, H)` sur lequel on écrit les textes (jamais zoomés) ;
  - `effets` : `{'tension': 0..1, 'vignette': 0..1}` et, selon le plan : `'grade'` = étalonnage (`cinema` par défaut, `froid`, `chaud`,
    `horreur`, `alerte`, `reve`) ; `'choc'` 0..1 = flou de zoom sur un impact (`math.exp(-(t - t0) * 6)`) ; `'avant'` = calque RGBA d'un
    premier plan tout proche (feuilles, barreaux, pilier), rendu flou devant la scène.
  Les lumières vives font d'elles-mêmes un halo : dessine les lampes, yeux, écrans et étoiles en couleurs franches sur un fond sombre.
  La durée réelle d'une scène suit la voix (souvent 8 à 12 s) : découpe chaque scène en **plusieurs plans**
  minutés (`if t < 2.6: ... elif t < 4.0: ...`) et termine par un plan qui tient proprement jusqu'à la fin.
  `apres = 1.2` (à côté de `dur`) garde ce temps de silence après la voix : utile quand la scène finit sur une image forte.
- **Caler l'image sur la voix** (très important, c'est ce qui fait « pro ») : `fx.quand("mots lus", avance)` donne l'instant où la voix
  prononce ces mots, `fx.minutage(...)` donne le début de chaque plan. La lampe s'éteint sur « s'éteint », le tampon tombe sur « éliminer » :
  ```
  a, b, c = minutage(("la porte", -.1, 2.8), ("personne", -.1, 5.0), ("il revient", -.2, 7.9))   # (mots, avance, valeur par défaut)
  if t < a: ...
  elif t < b: tt = t - a; ...            # dans un plan, tout compter depuis son début, bruitages compris : once('x', 'hit', t=a + .5)
  ```
  Les mots sont cherchés dans le texte **lu** (`say` s'il existe). Même chose pour la musique : `(2, ("s'éteint", .1, 2.3), "silence")`.
- `TRANSITIONS` : une par fin de scène (`len(SCENES) - 1`) : `("cross", 0.6)`, `("wipe", 0.5)`, `("door", 0.8)`
  (fondu dans une lumière chaude), `("black", 0.8)`, `("flash", 0.3)`. Varie-les selon l'histoire.
- `SOUND` : `surface` (sol par scène pour les pas : `snow`, `tile`, `wood`, `stone`), `ambience` par scène
  (`wind`, `hum`, `muffled`, `rain`, `forest`, `none` ; `muffled` = tout étouffé sauf respiration et gouttes),
  `music` = liste `(scène, t, style)` avec les styles `curious` (début), `silence`, `box` (moment mignon),
  `dark` (mineur, basses lourdes), `cut` (coupure totale), et `root` (décalage de tonalité, change-le à chaque épisode).
- `NARRATION` : **une entrée par scène**, `{"text": ..., "say": ...}` (`say` = ce qui est lu, facultatif).
  Numéros SCP lus chiffre par chiffre : `"S.C.P. un zéro quatre huit"`. Pas de `…`, `—` ni `:` dans le texte lu.
  600 à 1 000 caractères au total, ton chaleureux avec une pointe d'humour et de mystère, tutoiement.
  La dernière phrase invite à s'abonner.
- `META` : `title`, `file` (`DrPixel-EPNNN-SCP-XXX.mp4`), `voice: "Charon"`, `tiktok_title` (court),
  `caption` (accroche + question + hashtags + crédit obligatoire `· SCP-XXX par <auteur>, scpwiki.com, CC BY-SA 3.0`).

## 2. Le docteur : toujours le même

Son apparence (refaite le 24/12/2026 à la demande du propriétaire) est définie dans `chars.py` et `face.py`.
Ne la modifie pas et ne le redessine jamais dans un épisode : utilise uniquement les fonctions ci-dessous (quand une consigne parle de
« portrait() » pour un plan rapproché, c'est `fx.closeup` ou `fx.reaction`).

**Aucun visage en 3D, jamais** (demande du propriétaire, 24/12/2026 : « garder l'univers pixel »). Tous les visages sont dessinés À PLAT, en
gros pixels, avec un contour foncé et 3 ou 4 tons francs par matière : pas de volume, pas de dégradé, pas de peau lissée ou tramée. Cela vaut pour
le docteur, pour les autres personnages et pour un SCP qui a un visage : utiliser les outils ci-dessous ou dessiner pixel par pixel dans le
même style, mais ne pas passer par `sculpt.py` pour une tête.

**En pied : `fx.doctor(...)`** (pas sonores et respiration automatiques). Poses : `front`/`back` = `down`,
`steth`, `point`, `clip`, `coffee`, `wave`, `thumb`, `stretch`, `cast` ; `phase` (marche : `phase = x / 26` pour
que les pieds ne glissent pas), `prop` = `bag`, `steth`, `pen`, `clip`, `coffee` ; `mouth` = `neutral`, `smile`,
`open`, `yawn` ; `blink` (`fx.auto_blink(t)`), `bob` (petit tassement d'1 px à l'arrêt et au départ).
`rim=((255, 80, 60), 'droite')` pose un liseré de lumière sur son bord (alarme, néon, lampe) pour l'accrocher au décor ;
`fx.rim_light(sprite, couleur, côté)` fait pareil pour les autres personnages.

**De près : `fx.closeup(image_de_la_scène, t_du_plan, mood, ...)`**, à utiliser pour TOUS les passages où on voit son
visage (c'est lui, le « portrait » en gros plan). Il rend un plan complet : décor de la scène flou derrière, lumière sur
son visage, respiration, clignements, regard, tremblements, sueur. Exemples dans `ep020.py` et `ep026.py`.

- `mood` : `calme`, `curieux`, `content`, `rire`, `pensif`, `inquiet`, `surpris`, `peur`, `terreur`, `effort`,
  `determine`, `soulage` ; `to=` et `k=` (0 à 1) font passer d'une humeur à l'autre, c'est là que le plan vit.
- `light` : `jour`, `neon`, `chaud`, `froid`, `rouge`, `ecran`, `dessous`, `nuit`, `contre` (accorde-la à la scène) ; `dim` = néon qui faiblit.
- `shot` : `poitrine`, `gros`, `tres_gros`, `yeux`. Varie-les, et varie l'angle : `yaw` (.62 trois quarts droite, 0 face à
  nous, -.62 gauche), `pitch`. Il peut tourner la tête en cours de plan : les yeux partent d'abord, la tête suit.
- `geste=` et `gk=` (0 à 1, à faire monter en 0,3 à 0,5 s) : `lunettes` (il les remonte), `bouche` (main devant la bouche), `menton`
  (il réfléchit), `doigt` (index levé), `torche` (lampe allumée), `fiche` (il lit), `front` (il s'essuie). Un ou deux gestes par épisode ;
  avec `doigt`, `torche` et `fiche`, prendre `shot='poitrine'`.
- `look=(x, y)` dirige son regard ; `reflect=image` fait apparaître le SCP **dans ses lunettes** (très fort, à garder pour
  un moment clé) ; `glint=0..1` fait passer un éclat sur ses verres ; `bubble='!'` ou `'?'`.
- Prévois 2 à 4 passages de ce genre par épisode, 1 à 3 s chacun, avec un changement d'expression dans chacun.
- Fais évoluer `yaw`, `pitch`, `k` **par paliers** (`round(k * 4) / 4`) : c'est plus rétro, comme un dessin animé image par image, et les
  contours ne tremblent pas. Pour la caméra, centre le zoom sur le visage : `(zoom, 92, 160)`.

**Une réaction jouée : `img, cam = fx.reaction(decor, tt, 'calme', 'peur', t0=.4, light='froid', look=(.18, 0))`** : les yeux partent, il
cligne, la tête suit, puis l'expression tombe avec un petit sursaut. À préférer dès qu'il découvre quelque chose.

**Par-dessus son épaule : `fx.epaule(img, tt, 'gauche')`** pose sa tête de dos au premier plan, face au SCP. Laisser le sujet du côté opposé.

**Buste simple : `chars.portrait(...)`** (`brow`, `mouth`, `blink`, `glint`, `bubble`), 100 px de large, à poser soi-même
quand il partage l'écran avec autre chose.

**Les autres personnages** doivent être au même niveau que lui :
- humains en gros plan : `ELLE = face.personne(coiffure='long', cheveux=(150, 78, 44), jeune=1, tenue='chale', ...)` puis
  `fx.closeup(..., **ELLE)`, `fx.reaction(..., **ELLE)` ou `fx.epaule(..., **ELLE)`. Coiffures `court`, `long`, `chauve` ; tenues `pull`, `chale`,
  `costume`, `blouse` ; `chapeau=True` (visage dans l'ombre), `lunettes`, `barbe`, `rides`, `peau`, `iris`. Garder les mêmes réglages dans tout l'épisode ;
- agents de la Fondation : `chars.agent(...)` en pied, `face.visage(perso=face.AGENT, ...)` de près ;
- statue, objet, créature sans visage humain : `sculpt.sculpture(...)` transforme des volumes simples en pixel art éclairé (voir la statue de `ep026.py`) ;
- petites silhouettes au loin : formes + `outline()`, avec micro-animations, et `fx.rim_light(sprite, couleur, côté)` pour les accrocher à la lumière.
`img.yeux` (après `fx.closeup`) donne la position des yeux dans l'image : pratique pour y poser une lueur avec `glow`.

## 3. Direction artistique (obligatoire)

- Pixel art net, palette limitée par scène, dégradés tramés (`dither_grad`). Le rendu évite déjà noir et blanc purs.
- **Plus d'aplats** : les murs, sols, portes et rochers se font avec `decor.py`. La recette (à mettre en cache avec `@lru_cache`) :
  ```
  fond = new(W, H); fond.paste(matiere('beton', W, 250, (120, 130, 140), seed=3), (0, 0))   # metal, brique, pierre, bois, planches, carrelage, terre, platre, papier
  fond.paste(sol('carrelage', 70, (104, 112, 118)), (0, 250))                                # le même choix de matières, en perspective
  salir(fond, (150, 82, 44), .62, seed=5, zone=...); fissures(fond, 3, seed=2); ombrer(fond, (0, 0, W, 250), 'haut')
  # puis à chaque image, une fois les personnages posés :
  reflet(img, 252, .35); eclairer(img, [(90, 70, 130, (220, 240, 255), 1.0)], ambiance=(.24, .30, .42)); brume(img, t, 180, 300)
  ```
  `eclairer` fait l'ambiance : pièce sombre et froide + une ou deux lampes (x, y, rayon, couleur, force). Faire varier la force = néon qui lâche.
  Ajouter `fx.faisceau` (rayon de lampe, soleil, projecteur) et `fx.poussieres` (visibles seulement dans la lumière).
- **Profondeur** : trois couches par plan (lointain, sujet, premier plan flou avec `effets['avant']`). `fx.flouter(img, r)` met un décor hors du point.
- **Décors nouveaux à chaque épisode**, adaptés au SCP. Éclairage qui raconte : lumière froide dehors, néons qui
  clignotent dedans, une seule ampoule qui oscille dans le lieu le plus inquiétant ; ombres au sol
  (`fx.ground_shadow` avec `light_x`), halos (`glow`), reflets.
- Rien n'est statique : neige ou poussière en parallaxe (`fx.snow_layers`), fumée (`fx.smoke`), affiches qui
  frémissent, écrans CRT (`fx.crt`, `fx.magnetic`, horodatage qui défile), cœurs et notes en cloche (`fx.bell_float`).
- Cinématographie : plan large d'ouverture (isolement), plan de coupe ×3 (`fx.crop2`) sur un détail, plan subjectif,
  travelling avec premier plan en parallaxe, jump cuts pour accélérer les marches, gros plans `fx.closeup` en silence
  avant une rencontre, **contre-plongée** pour la révélation menaçante, push-in lent sur le visage du docteur,
  tremblement bref (`fx.shake`) sur un choc. `fx.crop2` redessine les contours en agrandissant : prendre w = 90, 60, 45 ou 30.
  Alterner sans cesse plan large, gros plan et détail ; jamais plus de 3 s sans changement (coupe, geste, lumière, mouvement de caméra).
- **Montrer, ne pas dire** : la menace passe par une ombre, un objet, une lumière qui s'éteint, une ombre qui ne
  correspond pas à la pose, un mouvement saccadé (pose mise à jour 5 fois par seconde)… pas par un gros texte.
- Pour un SCP effrayant : par défaut, suggérer sans montrer (silhouettes, coupures de lumière, yeux dans le noir).
- **Contenus sensibles (règles assouplies par le propriétaire le 21/12/2026), sans en abuser :**
  - Les SCP avec des enfants sont acceptés. Jamais rien de sexuel ; si un enfant est blessé, c'est hors champ.
  - Les scènes choquantes ou un peu de gore sont permis avec modération, stylisés en pixel art, sans complaisance.
    Le sang visible réduit la diffusion TikTok (fil « Pour toi ») : à garder rare et bref.
  - Automutilation : le SCP peut être traité, mais le geste n'est **jamais montré ni décrit** (ni méthode, ni outil,
    ni blessure visible). On l'évoque par la narration et une ellipse (coupe au noir, regard du docteur).
  - Dans tous ces cas, l'épisode s'ouvre sur un **carton d'avertissement** d'environ 2,4 s avant le titre :
    dans la scène 1, `if fx.warning_card(calque, ("SCÈNES CHOQUANTES",), t): return image_noire, None, calque, {}`
    puis décaler le reste de la scène de 2,4 s. Le carton remplace le début de la scène, pas la narration :
    prévoir que la voix commence pendant ou juste après le carton.
  - Toujours exclu : tout contenu sexuel.
- Textes avec `fx.caption(calque, texte, t_début, t, y=22 ou 286, accent=..., glitch=True pour les alertes rouges)` :
  28 caractères maximum, majuscules accentuées (pas de `Ù`), bip par lettre. Ouverture : `fx.titre(calque, t, N)`
  (le logo animé avec la croix rouge, « ÉPISODE N » compris), pendant l'accroche et sans attendre. Fin : **chute** (une lumière s'éteint, le docteur se retourne…), coupe au noir, puis
  « PROCHAIN PATIENT... » et le crédit `SCP-XXX : AUTEUR` / `SCP WIKI - CC BY-SA 3.0`.
  Jamais « À SUIVRE... » (demande du propriétaire le 25/12/2026 : il n'y a pas de suite, chaque épisode est un nouveau SCP),
  même si les épisodes 20 à 28 l'affichent. Le texte est trop large pour une ligne, on le tape sur deux (`t0` = début) :
  ```python
  if t < t0 + 1.2:
      fx.typewriter(calque, "PROCHAIN", t0, t, y=128)
  else:
      ligne = fx.text_img("PROCHAIN", (236, 232, 226), shadow=(40, 10, 16), scale=2)
      fx.paste(calque, ligne, (fx.W - ligne.width) // 2, 128)
      fx.typewriter(calque, "PATIENT...", t0 + 1.2, t, y=150)
  ```
  Compter environ 2,7 s pour la frappe, et laisser le texte complet au moins 1 s à l'écran.

## 4. Son

- Les pas viennent seuls de `fx.doctor(phase=...)` selon `SOUND["surface"]`.
- Bruitages ponctuels dans les scènes : `fx.once("clé", "type", t=instant)` (une seule fois) ou `fx.ev("type")`.
  Types : voir `fx.SFX_KINDS` (creak, thud, slam, scurry, chime, whisper, boing, hop, boop, paper, hit, drip, clank,
  reveal, static, crt, switch, buzz, breath, key...).
- Arc musical type : `curious` au début, `silence` net au moment clé, `box` si moment mignon, `hit` sur la
  révélation de la classe, `dark` pour la fin, `cut` à la coupe au noir finale. La voix reste au premier plan
  (la musique baisse automatiquement sous la voix ; niveau général réduit de 4 dB à la demande du propriétaire le 25/12/2026, `ecart=13` dans `musique.py`).
- **Musique de fond : obligatoire, accordée au SCP de l'épisode** (demande du propriétaire le 25/12/2026). `musique.py` compose
  un thème original (aucun morceau existant, donc aucun problème de droits) qui suit l'arc de `SOUND["music"]`. À écrire dans l'épisode :
  ```python
  "theme": {"univers": "abysses", "motif": [(0, 74), (1.5, 75), (4, 69), ...], "bpm": 62},   # dans SOUND
  ```
  - `univers` (à choisir selon le SCP, et différent de l'épisode précédent si deux conviennent) :
    `berceuse` (enfants, poupées, maison, corps qui change), `traque` (prédateur, poursuite), `abysses` (eau, profondeur, trou, espace),
    `machine` (objet, robot, usine, ordinateur), `rituel` (dieu, culte, forêt, légende ancienne), `melancolie` (SCP touchant, triste, amical).
  - `motif` : la mélodie propre à l'épisode, à inventer à chaque fois (jamais un air connu) : 15 à 30 couples (temps, note) sur 32 temps,
    notes MIDI de 60 à 86 en ré mineur (ré=62/74, mi=64, fa=65/77, sol=67, la=69/81, si bémol=70, do=72), avec une ou deux notes
    « fausses » (mi bémol=63/75, la bémol=68/80) pour le malaise. `bpm` : facultatif.
  - Accords : écrire le motif sur ceux de l'univers (listes `_LAMENT`, `_FIXE`, `_DOUX` de `musique.py`, un accord par mesure de 4 temps).
  - Contrôle : la musique s'entend pendant toute la vidéo, sauf les `silence` voulus (courts, 6 s au plus) et après `cut`.

### Le modèle vocal est imposé (demande du propriétaire, 26/12/2026)

La voix du docteur est « Charon » lue par `gemini-3.1-flash-tts-preview` (`TTS_MODEL` dans `build.py`). Les autres
modèles Gemini ont aussi un « Charon », mais il sonne différemment : il n'y a donc aucun repli. Si le modèle échoue,
le rendu réessaie, puis tente en deux parties, puis échoue sans rien publier. Dans ce cas, relancer le rendu ; si rien
n'y fait, prévenir le propriétaire. Ne jamais livrer une vidéo faite avec un autre modèle. Le journal du rendu doit
contenir « Gemini OK (gemini-3.1-flash-tts-preview, voix Charon) ».

## 5. Vérifier avant de pousser

Pendant l'écriture, regarder chaque scène en quelques secondes, avec le vrai rendu final :
```
cd drpixel && python3 planche.py episodes/epNNN.py 3                # toute la scène 3 (une image toutes les 0,8 s) -> /tmp/planche_3.png
python3 planche.py episodes/epNNN.py 3 4.2 --grand                   # une image en 1080x1920
```
Puis l'essai complet, sans voix (4 à 6 minutes, une scène par coeur : le lancer en arrière-plan ou avec un délai de 10 minutes) :
```
DRY_RUN=1 python3 build.py episodes/epNNN.py /tmp/essai
```
Regarder `/tmp/essai/apercu_*.jpg` et une planche extraite avec ffmpeg. `timing.json` donne la durée des scènes et le nombre de bruitages
(au moins 100). À contrôler à chaque fois : aucun visage ni texte coupé par le cadre, aucune zone brûlée ou illisible, un gros plan joué dans
presque chaque scène, et les plans qui changent bien sur les mots prévus (dans l'essai, les instants sont estimés).

**Retoucher l'image d'un épisode déjà publié sans changer sa voix** (quand le propriétaire demande une correction visuelle) : télécharger le
`plan.json` de la release d'origine dans `episodes/epNNN.plan.json`, mettre `META["reprise"] = "dp-NNN"` (l'étiquette de cette version) et
augmenter `META["rev"]`. Le rendu garde alors exactement la même bande-son et le même minutage ; ne déplacer ni les plans ni les bruitages.
