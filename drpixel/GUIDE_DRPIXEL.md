# Guide des épisodes « Dr Pixel » — format v3 « horreur rétro » (validé par le propriétaire)

Chaque épisode est un fichier Python `drpixel/episodes/epNNN.py` (NNN = numéro d'épisode sur 3 chiffres,
le suivant dans la liste). Le pousser lance le workflow GitHub **« Rendu Dr Pixel »** (6 à 12 minutes) qui :
génère la voix Gemini **Charon** d'un seul bloc, la cale scène par scène, rend la vidéo 1080×1920 à 30 i/s
avec effets, transitions et bande-son, et la publie en release `dp-NNN` (ou `dp-NNN-rX` si `META["rev"] = X`)
avec 6 images `apercu_*.jpg` :
`https://github.com/alexandrebeaudin56530-ai/scp-pixel-tiktok/releases/download/<tag>/<META["file"]>`

**Modèle de référence : `drpixel/episodes/ep020.py` (SCP-1048).** Copie sa structure, son rythme et ses procédés,
avec des décors, des personnages et des idées nouvelles pour chaque SCP. Les outils communs sont dans
`drpixel/fx.py` (lis-le) ; `lib.py` = dessin pixel, `chars.py` = le docteur en pied et les agents,
`face.py` = son visage, `sculpt.py` = volumes en pixel art (pour le SCP).
Les anciens épisodes (ep003 à ep019, sans `FORMAT`) restent au format simple et ne sont plus des modèles.

## 1. Ce qu'un épisode doit définir

- `FORMAT = "v3"` (obligatoire, active le nouveau rendu).
- `SCENES` : 5 à 8 classes de scène. Chacune a `dur` (durée minimale) et `frame(self, t)` qui renvoie
  **`(image, caméra, calque_textes, effets)`** :
  - `image` : RGBA 180×320 (décor + personnages) ;
  - `caméra` : `None` ou `(zoom, cx, cy)` en pixels natifs, zoom appliqué en haute définition (push-in lents 1 → 1,3) ;
  - `calque_textes` : `new(W, H)` sur lequel on écrit les textes (jamais zoomés) ;
  - `effets` : `{'tension': 0..1, 'vignette': 0..1}` (la tension ajoute l'aberration chromatique sur les bords).
  La durée réelle d'une scène suit la voix (souvent 8 à 12 s) : découpe chaque scène en **plusieurs plans**
  minutés (`if t < 2.6: ... elif t < 4.0: ...`) et termine par un plan qui tient proprement jusqu'à la fin.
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
Ne la modifie pas et ne le redessine jamais dans un épisode : utilise uniquement ces trois fonctions.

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
- `look=(x, y)` dirige son regard ; `reflect=image` fait apparaître le SCP **dans ses lunettes** (très fort, à garder pour
  un moment clé) ; `glint=0..1` fait passer un éclat sur ses verres ; `bubble='!'` ou `'?'`.
- Prévois 2 à 4 passages de ce genre par épisode, 1 à 3 s chacun, avec un changement d'expression dans chacun.
- Fais évoluer `yaw`, `pitch`, `k` **par paliers** (`round(k * 4) / 4`) : c'est plus rétro, et chaque nouvelle pose coûte
  environ une seconde de calcul. Pour la caméra, centre le zoom sur le visage : `(zoom, 92, 160)`.

**Buste simple : `chars.portrait(...)`** (`brow`, `mouth`, `blink`, `glint`, `bubble`), 100 px de large, à poser soi-même
quand il partage l'écran avec autre chose.

Le SCP et les autres personnages sont dessinés dans l'épisode (formes + `outline()`), avec des micro-animations
(clignement, tête qui penche). Pour qu'ils soient au niveau du docteur : `sculpt.sculpture(...)` transforme des volumes
simples en pixel art éclairé (pierre, métal, chair, avec ombres et contre-plongée réelle, voir la statue de `ep026.py`), et
`chars.agent(...)` donne des agents de la Fondation animés comme lui (visage : `face.visage(perso=face.AGENT, ...)`).

## 3. Direction artistique (obligatoire)

- Pixel art net, palette limitée par scène, dégradés tramés (`dither_grad`). Le rendu évite déjà noir et blanc purs.
- **Décors nouveaux à chaque épisode**, adaptés au SCP. Éclairage qui raconte : lumière froide dehors, néons qui
  clignotent dedans, une seule ampoule qui oscille dans le lieu le plus inquiétant ; ombres au sol
  (`fx.ground_shadow` avec `light_x`), halos (`glow`), reflets.
- Rien n'est statique : neige ou poussière en parallaxe (`fx.snow_layers`), fumée (`fx.smoke`), affiches qui
  frémissent, écrans CRT (`fx.crt`, `fx.magnetic`, horodatage qui défile), cœurs et notes en cloche (`fx.bell_float`).
- Cinématographie : plan large d'ouverture (isolement), plan de coupe ×3 (`fx.crop2`) sur un détail, plan subjectif,
  travelling avec premier plan en parallaxe, jump cuts pour accélérer les marches, gros plans `fx.closeup` en silence
  avant une rencontre, **contre-plongée** pour la révélation menaçante, push-in lent sur le visage du docteur,
  tremblement bref (`fx.shake`) sur un choc.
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
  28 caractères maximum, majuscules accentuées (pas de `Ù`), bip par lettre. Ouverture : « DR PIXEL » + « ÉPISODE N »
  sur le calque. Fin : **chute** (une lumière s'éteint, le docteur se retourne…), coupe au noir, puis
  `fx.typewriter(calque, "À SUIVRE...", t, t)` et le crédit `SCP-XXX : AUTEUR` / `SCP WIKI - CC BY-SA 3.0`.

## 4. Son

- Les pas viennent seuls de `fx.doctor(phase=...)` selon `SOUND["surface"]`.
- Bruitages ponctuels dans les scènes : `fx.once("clé", "type", t=instant)` (une seule fois) ou `fx.ev("type")`.
  Types : voir `fx.SFX_KINDS` (creak, thud, slam, scurry, chime, whisper, boing, hop, boop, paper, hit, drip, clank,
  reveal, static, crt, switch, buzz, breath, key...).
- Arc musical type : `curious` au début, `silence` net au moment clé, `box` si moment mignon, `hit` sur la
  révélation de la classe, `dark` pour la fin, `cut` à la coupe au noir finale. La voix reste au premier plan
  (la musique baisse automatiquement sous la voix).

## 5. Vérifier avant de pousser

```
cd drpixel && DRY_RUN=1 python3 build.py episodes/epNNN.py /tmp/essai
```
(voix remplacée par du silence, 3 à 5 minutes), puis regarde `/tmp/essai/apercu_*.jpg` et quelques images extraites
avec ffmpeg aux moments chargés. `timing.json` donne la durée des scènes et le nombre de bruitages (au moins 100).
