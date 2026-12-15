[![English](https://img.shields.io/badge/Language-English-red)](README.md) [![Français](https://img.shields.io/badge/Langue-Fran%C3%A7ais-blue)](README.fr.md)

# Blue Connect Local pour Home Assistant 🐬
[![hacs_badge](https://img.shields.io/badge/HACS-Custom-0288D1.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/v/release/Adrien40/ha-blue-connect-local)](https://github.com/Adrien40/ha-blue-connect-local/releases)
[![License: GPL v3](https://img.shields.io/badge/Licence-GPLv3-blue.svg)](https://github.com/Adrien40/ha-blue-connect-local/blob/main/LICENSE)
[![Quality Scale](https://img.shields.io/badge/HA%20Quality%20Scale-Platinum-e5e4e2)](https://github.com/Adrien40/ha-blue-connect-local/blob/main/custom_components/blue_connect_local/quality_scale.yaml)

[![Tests](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/tests.yaml?branch=main&label=tests)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/tests.yaml)
[![Linting](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/ruff.yaml?branch=main&label=lint)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/ruff.yaml)
[![Typing](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/mypy.yaml?branch=main&label=mypy%20--strict)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/mypy.yaml)
[![HACS](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/hacs.yaml?branch=main&label=hacs)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/hacs.yaml)
[![Hassfest](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/hassfest.yaml?branch=main&label=hassfest)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/hassfest.yaml)
[![CodeQL](https://img.shields.io/github/actions/workflow/status/Adrien40/ha-blue-connect-local/codeql.yaml?branch=main&label=codeql)](https://github.com/Adrien40/ha-blue-connect-local/actions/workflows/codeql.yaml)
[![Résolution du pH](https://img.shields.io/badge/pH-R%C3%A9solution%200.01-blueviolet)](#-ph-haute-résolution-blue-connect-zodiac-mode-actif)

Si ce projet vous est utile, vous pouvez soutenir son développement 🙏

<a href="https://www.buymeacoffee.com/adrien40"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" width="160"></a>

---

## ⚡ En résumé
- 🔬 **pH haute résolution (2 décimales), exclusif** : absent de l'application officielle, qui affiche 0,1 (ZODIAC, Mode Actif)
- 🎛️ **Calibrez votre sonde depuis Home Assistant** : pH et ORP, envoyés directement dans le Blue Connect (Mode Actif)
- 🔌 Fonctionnement 100 % local via Bluetooth (BLE)
- 🏠 Compatible Home Assistant (sans cloud)
- 🏷️ Détection Automatique du modèle (Gold / Silver)
- 🔵 Sondes au profil Blueriiot (Blue Connect Plus) prises en charge, avec découverte automatique (voir *Compatibilité*)
- 🌡️ Mesures : Température, pH, ORP (Redox), Salinité, Conductivité, Batterie
- 🎯 Analyse Manuelle : Possibilité de forcer une nouvelle analyse de l'eau à la demande, à distance
- ⚖️ Statut de Flottaison
- 🔋 Optimisé pour préserver la batterie
- ⚙️ Installation via le Marketplace ou HACS en 2 minutes

---

## 📸 Exemples dans Home Assistant

### 📊 Visualisation

<p align="center">
  <img src="docs/screenshots/dashboard_overview.png" width="700">
</p>

<p align="center">
  <em>📊 Vue d’ensemble des données de la piscine dans Home Assistant</em>
  <br>
  👉 <a href="docs/dashboard_example.fr.md"><strong>Obtenir le YAML du dashboard</strong></a>
</p>

---

### 🔍 Détails techniques

<p align="center">
  <img src="docs/screenshots/entities_overview.png" width="700">
</p>

<p align="center">
  <em>🔍 Entités exposées par l’intégration & ⚙️ Options de Configuration avancées</em>
</p>

---

Une **intégration 100% locale pour Home Assistant** qui transforme votre analyseur Blue Connect en capteur Bluetooth Low Energy (BLE), afin de piloter et surveiller votre piscine sans aucune dépendance au Cloud. 🛡️

> ⚠️ **Avertissement** : Cette intégration interroge le Blue Connect directement en Bluetooth.

### 💡 Pourquoi cette intégration ?
Cette intégration libère votre Blue Connect du Cloud en exploitant directement son protocole BLE pour une gestion domotique sans compromis :

* **🔒 100 % local :** Fonctionne sans internet. Vos données transitent directement de la piscine à Home Assistant.
* **⏱️ Sans limite d'API :** Écoute passive des trames régulières et possibilité de forcer une mesure à la demande, sans aucune restriction.
* **🛡️ Pérennité :** Indépendance totale vis-à-vis des serveurs officiels, garantissant le fonctionnement de votre matériel sur le long terme.

**Blue Connect Local** est le fruit d'un travail de **Reverse Engineering** approfondi pour transformer votre analyseur en un véritable capteur industriel local, capable de communiquer directement avec votre instance Home Assistant.
Blue Connect Local permet de remplacer le cloud par une solution de **local control**, tout en offrant un système fiable de **pool monitoring** basé sur un **BLE sensor**.

---

### ✅ Compatibilité / Prérequis
* 🏷️ **Modèles supportés** : ZODIAC Blue Connect (Gold / Silver) avec **détection et adaptation automatiques** des capteurs (Conductivité et Salinité).
* 🏅 **Testé sur** : Validé sur le **ZODIAC Blue Connect Gold et Silver**.
* 🔵 **Sondes au profil Blueriiot (Blue Connect Plus)** : prises en charge depuis **1.3.0**. L'intégration détecte le profil GATT Blueriiot lors de la connexion et décode la température, le pH, l'ORP, la conductivité, la salinité et la batterie. **Mode Actif uniquement** (Code d'Accès requis). Confirmé par un contributeur sur un **Blue Connect Plus (firmware 2.3.0)**. Ces sondes sont découvertes automatiquement lorsque leur nom Bluetooth commence par **B20** (vu sur un Blue Connect Plus) ; sinon, ajoutez-les manuellement avec leur adresse MAC et leur code d'accès. Sur un Blue Connect Plus, le code d'accès est la clé affichée dans l'application Blueriiot (*Clé d'accès*, 8 ou 9 caractères).
* 🔑 **Code d'Accès (Optionnel)** : Le code d'accès de votre appareil : **9 caractères** sur un Blue Connect (ZODIAC), **8 ou 9 caractères** sur un Blue Connect Plus (Blueriiot, affiché dans son application). S'il n'est pas obligatoire pour l'écoute passive, il est **indispensable** pour les analyses à la demande.
* 🛠️ **Matériel requis** : Adaptateur Bluetooth interne, clé USB Bluetooth ou **Bluetooth Proxy ESPHome** (Fortement recommandé, [installation facile ici](https://esphome.github.io/bluetooth-proxies/)).
* 📶 **Qualité du signal** : Un signal RSSI stable (idéalement **supérieur à -75 dBm**) est indispensable pour garantir la connexion au Blue Connect. Les tests montrent qu'un signal inférieur à -90 dBm entraîne des échecs de lecture fréquents.
* ⏱️ **Surveillance en temps réel** : Une entité `sensor.*_signal_bluetooth` exploite l'écoute passive de Home Assistant pour vous permettre de surveiller la force du signal en direct, le tout sans drainer la batterie du Blue Connect !

> 📡 **Vous utilisez un Proxy Bluetooth ESPHome ?** Les capteurs de diagnostic ZODIAC demandent deux réglages supplémentaires sur le proxy : voir [Proxy Bluetooth ESPHome : réglages pour les capteurs de diagnostic](#-proxy-bluetooth-esphome--réglages-pour-les-capteurs-de-diagnostic).

---

### ✨ Points forts
* 🏠 **100% Local (BLE)** : Aucune dépendance au Cloud, pas d'abonnement, pas de latence.
* 🏷️ **Détection intelligente du modèle** : Identification automatique de votre variante (Gold ou Silver) en mode actif comme en mode passif. Les capteurs de conductivité et de salinité sont automatiquement activés ou désactivés selon votre sonde matérielle.
* 🌡️ **Remontée des capteurs bruts** : Température, pH, ORP, Salinité, Conductivité, Batterie (%).
* 🚀 **Analyse en temps réel** : Lancez une mesure manuelle quand vous le souhaitez.
* 🧪 **Intelligence Chimique Avancée** :
  * Calcul de l'**Indice de Langelier** (ISL) pour déterminer si l'eau est équilibrée, entartrante ou corrosive.
* 🟤 **Support Multi-Traitements** : Prise en charge du **Brome** (désactive automatiquement l'entité CyA, non pertinente pour ce traitement) et des piscines sans stabilisant (CYA = 0). Le type de traitement et le taux de CyA sont conservés pour un usage futur : **aucune valeur calculée n'en dépend pour le moment**.
* ⚙️ **Configuration 100% UI** : Découverte automatique Bluetooth, calibrage des sondes et réglage des seuils d'alerte directement depuis l'interface Home Assistant (aucun YAML requis).
* 🔬 **pH haute résolution**, absent de l'application officielle (ZODIAC, Mode Actif) : pH à 2 décimales au lieu des 0,1 affichés par l'application, avec la calibration du pH enregistrée dans la sonde (voir *pH haute résolution* ci-dessous).
* 🎛️ **Calibrez la sonde depuis Home Assistant** : relevez les mV dans vos solutions tampons (pH) ou dans une solution étalon (ORP), saisissez-les dans les options et envoyez la calibration dans le Blue Connect, comme l'assistant de l'application officielle (Mode Actif ; voir *Calibration en mV de l'intégration* et *Calibration de l'ORP* plus bas).
* 🔄 **Modes de Synchronisation** : Mode Passif (écoute silencieuse préservant la batterie) et Mode Actif (analyses Bluetooth à la demande via le code d'accès).
* ⏱️ **Analyses planifiées sur des créneaux fixes** (Mode Actif) : réglez un **Intervalle d'Analyse** et une **Heure de Référence** ; les analyses tombent aux mêmes heures chaque jour au lieu de suivre un intervalle glissant (voir *Analyses planifiées* plus bas).
* 🌍 **Multi-langue** : Développé en Français 🇫🇷 et disponible en EN, ES, DE, IT, NL, PL, PT, PT-BR, SV, RU, ZH-HANS, ZH-HANT, CS, HU, EL, HR, DA, NB (Traduction via IA).

---

### 🚀 Installation

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Adrien40&repository=ha-blue-connect-local&category=integration)

#### Via le Marketplace (Home Assistant à partir de la 2026.11)
Depuis la 2026.11, HACS est intégré à Home Assistant sous le nom de **Marketplace**. Ce dépôt n'étant pas (encore) dans son catalogue, ajoutez-le depuis son lien. Cliquez sur ce bouton pour ouvrir le Marketplace, puis continuez à l'étape 2 :

[![Ouvrir votre instance Home Assistant et afficher les dépôts personnalisés ajoutés au Marketplace.](https://my.home-assistant.io/badges/marketplace_repositories.svg)](https://my.home-assistant.io/redirect/marketplace_repositories/)

Ou ouvrez-le à la main (étape 1) :

1. Allez dans **Paramètres** > **Marketplace** (administrateurs uniquement). La première fois, lisez l'avertissement et acceptez-le.
2. Cliquez sur **Ajouter grâce à un lien**, en haut à droite.
3. Saisissez `https://github.com/Adrien40/ha-blue-connect-local` puis cliquez sur **Ajouter**.
4. Recherchez **Blue Connect Local**, cliquez dessus, puis cliquez sur **Installer**, puis de nouveau sur **Installer** pour confirmer.
5. La page de configuration s'ouvre d'elle-même. Sinon, ou si Home Assistant demande un redémarrage (**Paramètres** > **Système** > **Réparations**), redémarrez, puis allez dans **Paramètres** > **Appareils et Services** > **Ajouter une intégration** et cherchez « Blue Connect Local ».

Les mises à jour apparaissent ensuite dans **Paramètres** > **Mises à jour**. Redémarrez Home Assistant après la mise à jour de l'intégration.

<details>
<summary><h4>Via HACS (Home Assistant jusqu'à la 2026.10)</h4></summary>

Ce dépôt n'étant pas (encore) dans la liste officielle par défaut, vous devez l'ajouter en tant que dépôt personnalisé.

1. Ouvrez **HACS** dans votre Home Assistant.
2. Cliquez sur les 3 petits points en haut à droite et sélectionnez **Dépôts personnalisés**.
3. Dans **Dépôt**, collez l'URL : `https://github.com/Adrien40/ha-blue-connect-local`
4. Dans **Type**, choisissez **Intégration** puis cliquez sur **Ajouter**.
5. Une fois ajouté, une fenêtre apparaît : cliquez sur **Télécharger** (sélectionnez la dernière version).
6. **Redémarrez complètement Home Assistant**.
7. Allez dans **Paramètres** > **Appareils et Services** > **Ajouter une intégration** et cherchez « Blue Connect Local ».

HACS ne peut plus être installé sur la 2026.11 et suivantes. Si vous l'utilisez déjà, rien à faire : Home Assistant le migre vers le Marketplace au démarrage qui suit la mise à jour, et l'intégration reste installée et continue de recevoir ses mises à jour.

</details>

<details>
<summary><h4>Manuelle</h4></summary>

Copiez le dossier `custom_components/blue_connect_local` dans le dossier `custom_components` de votre configuration Home Assistant, puis redémarrez.

</details>

---

### 🗑️ Suppression
1. Allez dans **Paramètres** > **Appareils et services**, trouvez votre appareil Blue Connect, cliquez sur les 3 points et choisissez **Supprimer**. Cela retire toutes les entités et arrête l'écoute/l'interrogation Bluetooth.
2. Si installé via le Marketplace : ouvrez **Paramètres** > **Marketplace**, ouvrez **Blue Connect Local**, cliquez sur les 3 points et choisissez **Désinstaller** (supprimez d'abord l'appareil, comme à l'étape 1 : une intégration encore configurée ne peut pas être désinstallée). Si installé via HACS (avant la 2026.11) : ouvrez **HACS**, trouvez **Blue Connect Local**, cliquez sur les 3 points et choisissez **Supprimer**.
3. Si installé manuellement : supprimez le dossier `custom_components/blue_connect_local`, puis redémarrez Home Assistant.

La suppression de l'intégration efface aussi son historique stocké localement (dernières valeurs connues, points de référence de calibration, code d'accès). Si vous voulez seulement mettre les mesures en pause sans perdre ces données, utilisez plutôt l'interrupteur **Analyses Automatiques**.

---

### 📊 Capteurs et Contrôles disponibles
| Entité | Unité / Type | Description |
| :--- | :--- | :--- |
| 💧 **pH** | pH | pH de l'eau : 2 décimales après une analyse active (**haute résolution**), 0,1 depuis une trame passive. Voir *pH haute résolution* ci-dessous. |
| 🔬 **pH Brut** | pH (diagnostic) | Potentiel de l'électrode lu comme un pH sans calibration : pH 7 à 0 mV, pente fixe de 59,16 mV par unité de pH (Mode Actif, code d'accès). Désactivé par défaut. |
| 🔬 **pH calibré sonde** | pH (diagnostic) | pH de la trame calculée, avec la calibration propre de la sonde (résolution 0,1). Désactivé par défaut. |
| 🔬 **pH Brut (mV)** | mV (diagnostic) | Potentiel de l'électrode avant toute calibration (ZODIAC, Mode Actif). Désactivé par défaut. |
| 🔬 **Calibration pH du Blue Connect** | Texte (diagnostic) | Les deux points de calibration enregistrés dans la sonde, sous la forme `pH 7.0 = 2.8 mV · pH 4.0 = 178.2 mV`, avec `ph_1`, `ph_2`, `mv_1`, `mv_2` en attributs. Désactivé par défaut (ZODIAC, Mode Actif, code d'accès). Les registres sont de toute façon lus à chaque analyse pour le pH haute résolution ; avec votre propre calibration en mV, ils ne sont lus que tant que ce capteur est activé. |
| ⚡ **ORP (Redox)** | mV | Potentiel d'oxydoréduction (Redox) : le potentiel brut de l'électrode plus la calibration utilisée (la vôtre si elle est renseignée, sinon celle de la sonde). L'attribut `calibration_source` indique laquelle. |
| 🔬 **ORP Brut (mV)** | mV (diagnostic) | Potentiel de l'électrode avant toute calibration (ZODIAC, Mode Actif). Désactivé par défaut. |
| 🔬 **ORP calibré sonde** | mV (diagnostic) | ORP de la trame calculée, avec la calibration propre de la sonde. Désactivé par défaut. |
| 🔬 **Calibration ORP du Blue Connect** | Texte (diagnostic) | La calibration enregistrée dans la sonde : les mV de la solution étalon, puis les mV lus par l'électrode dans cette solution, sous la forme `ORP 468 mV = 472 mV`, avec `reference`, `measured`, `correction` (référence moins mesure) et `status_code` en attributs. Désactivé par défaut (ZODIAC, code d'accès). |
| 🌡️ **Température** | °C | Température précise de l'eau. |
| 🧂 **Salinité** | g/L | Salinité de l'eau (activée automatiquement sur Blue Connect Gold). |
| 🧪 **Conductivité** | µS/cm | Conductivité électrique de l'eau (activée automatiquement sur Blue Connect Gold). |
| ⚖️ **Indice de Langelier** | ISL | Indicateur d'équilibre de l'eau (Corrosive, Équilibrée ou Entartrante). |
| 🎯 **pH d'Équilibre** | pH | Cible du pH idéal calculé selon la Balance de Taylor. |
| 🔋 **Batterie** | % et mV | Niveau de charge (%) et tension brute de la pile. |
| 📶 **Signal RSSI** | dBm | Force du signal Bluetooth reçu en temps réel. |
| 🔵 **État Bluetooth** | Statut | État détaillé de la connexion (Connecté, En veille, Erreur...). |
| ⏱️ **Prochaine Analyse** | Horodatage | Heure estimée de la prochaine relève de données. |
| 🚀 **Nouvelle Analyse** | Bouton | **Lancer une analyse instantanée (~60s).** |
| ⏸️ **Analyses Automatiques** | Interrupteur | Activer/Désactiver la relève automatique (Mode Pause). |
| 🔄 **Intervalle d'Analyse** | Réglage (min) | Durée entre deux analyses planifiées (5 – 1440), Mode Actif. |
| 🕒 **Heure de Référence** | Réglage (heure) | Heure sur laquelle les créneaux d'analyse sont calés (08:00 par défaut). |
| 📡 **Analyses Internes du Blue Connect (Passives)** | Interrupteur | Utiliser les relevés que la sonde émet d'elle-même. |
| 💧 **TAC / TH / TDS / CyA** | Réglages (mg/L, ppm) | Paramètres de l'eau utilisés pour l'indice de Langelier et le pH d'équilibre (le CyA est conservé pour un usage futur). |

> 🛠️ **Fiche appareil & Diagnostic** : Le **Numéro de Série**, le **Numéro de Modèle (SKU)** et l'**Adresse MAC** sont nativement intégrés dans l'en-tête de l'appareil Home Assistant. L'intégration expose également des capteurs de diagnostic avancés (pH brut, ORP brut en mV, trame hexadécimale complète, statut de flottaison et alertes binaires). Les plus techniques (trames calculée et électrique, type de trame calculée, Batterie ADC, Cloud ID / SN, accéléromètre et capteurs de pH et d'ORP bruts) sont désactivés par défaut sur les nouvelles installations : activez-les depuis la page de l'appareil quand vous en avez besoin.

> 🔧 **Capteurs de diagnostic ZODIAC (désactivés par défaut)** : **Numéro de série de la sonde**, **Première connexion**, **Date de remplacement de la sonde**, **Dernière calibration du pH** et **Dernière calibration de l'ORP**. Ils sont lus sur la sonde après une analyse active et conservés au redémarrage ; les versions matérielle et logicielle apparaissent aussi dans la fiche de l'appareil. Ils sont *indisponibles* sur les sondes Blueriiot. Derrière un proxy Bluetooth ESPHome, ils peuvent rester *inconnus* tant que le proxy n'est pas réglé comme [décrit plus bas](#-proxy-bluetooth-esphome--réglages-pour-les-capteurs-de-diagnostic).

> ℹ️ **Sur Blue Connect Silver** (sans sonde de conductivité) : les entités Conductivité et Salinité sont désormais désactivées automatiquement. Si vous avez mis à jour une installation existante où Conductivité était déjà présente, l'intégration détecte le modèle Silver et désactive ces entités elle-même — aucune action manuelle requise.

---

### 🧪 Expertise Chimique : Une analyse de niveau Professionnel

👉 Pas besoin de comprendre ces calculs : tout est automatisé dans Home Assistant.

<details>
<summary>🔬 Voir les détails scientifiques</summary>

#### Équilibre de l'eau : Indice de Saturation de Langelier & Balance de Taylor ⚖️
L'Indice de Saturation de Langelier (ISL) est le complément indispensable de la **Balance de Taylor**. Il permet de vérifier si votre eau est :
* **Corrosive (ISL < -0.3)** : L'eau attaque vos joints, liner et métaux.
* **Équilibrée (ISL entre -0.3 et +0.3)** : L'eau parfaite.
* **Entartrante (ISL > +0.3)** : Risque de dépôts calcaires.

Renseignez votre TAC, TH et TDS dans les options, et Home Assistant calculera votre équilibre en direct selon la température lue par le Blue Connect !

</details>

---

### 🎯 Note sur la précision des mesures
Les valeurs affichées dans Home Assistant peuvent différer légèrement de celles de l'application officielle Blue Connect.

Blue Connect Local permet une calibration « haute précision ». Contrairement à l'application mobile qui utilise des valeurs fixes, notre intégration vous permet de saisir la valeur exacte de votre solution tampon (pH 7.02, 4.01, etc.) ajustée à la température lors de votre calibration. C'est cette rigueur scientifique qui peut créer un léger décalage, signe d'une mesure plus proche de la réalité de votre bassin. 🔬 Sur une sonde ZODIAC en Mode Actif, le *pH haute résolution* va aussi plus loin que les 0,1 affichés par l'application officielle (voir *pH haute résolution* plus bas), ce qui peut s'ajouter à l'écart.

---

## 🚀 Configuration
> ⚠️ Nécessite **Home Assistant 2026.3.0 ou plus récent** (première version livrée avec Python 3.14). Testé sur 2026.3.0 et 2026.10.

1. Allez dans **Paramètres** > **Appareils et services**.
2. L'intégration devrait détecter automatiquement votre Blue Connect si votre antenne Bluetooth est à portée. Sinon, cliquez sur **Ajouter une intégration** et recherchez **Blue Connect Local**.
3. Suivez les instructions à l'écran pour définir le type de traitement (Chlore, Brome) et le calibrage/décalage de vos sondes.

### ⚙️ Options, Calibrations et Alertes
Une fois l'appareil ajouté, vous pouvez cliquer sur **Configurer** ⚙️ pour :
* Ajuster les valeurs de vos solutions de calibration (pH 4, pH 7, ORP).
* Modifier les paramètres de votre eau (TAC, TH, TDS, Stabilisant) directement via les contrôles exposés.
* Régler l'**Intervalle d'Analyse** et l'**Heure de Référence** (section ⏱️ *Synchronisation*), voir *Analyses planifiées* plus bas.
* Définir vos **seuils d'alerte personnalisés** (pH Min/Max, ORP Min/Max, etc.) pour piloter vos propres automatisations.

> Retrouvez la procédure pas à pas (calibration en mV ou par valeur de pH, ORP, ajustement selon la température et Seuils d'Alerte) dans le **[Guide de Calibration](docs/calibration_help.fr.md)**. Les notes de version sont dans le **[Journal des modifications](CHANGELOG.fr.md)**.

### ⏱️ Analyses planifiées (Mode Actif)
Quand un **Code d'Accès** est renseigné (Mode Actif), les analyses automatiques ne se déclenchent pas « toutes les N minutes après la précédente » : elles sont calées sur des **créneaux fixes**, ce qui donne des relevés à des heures prévisibles, quoi qu'il se soit passé avant (redémarrage, analyse manuelle, erreur).

| Réglage | Défaut | Plage | Rôle |
| :--- | :--- | :--- | :--- |
| 🔄 **Intervalle d'Analyse** | 60 min | 5 – 1440 min | Durée entre deux analyses planifiées. |
| 🕒 **Heure de Référence** | 08:00 | HH:MM | Heure sur laquelle les créneaux sont calés. |

* **Exemple** : avec un intervalle de **120 min** et une heure de référence de **08:00**, les analyses ont lieu à 08:00, 10:00, 12:00, 14:00… (et 06:00, 04:00… avant).
* **Où les modifier** : **Configurer** ⚙️ > section **⏱️ Synchronisation**, ou directement depuis les entités **Intervalle d'Analyse** et **Heure de Référence** de l'appareil (catégorie configuration), par exemple sur un tableau de bord.
* **Prise en compte immédiate** : la prochaine analyse est replanifiée dès que vous changez l'un des deux réglages.
* **Conseil** : choisissez un intervalle qui divise 24 h en parts égales (5, 10, 15, 20, 30, 60, 120, 180, 240, 360, 480, 720 ou 1440 min). Sinon les créneaux se décalent d'un jour à l'autre, car ils sont recalés chaque jour sur l'Heure de Référence.
* Un créneau situé à moins de 10 secondes est ignoré au profit du suivant.
* **Nouvelle Analyse** (nécessite un code d'accès) s'exécute immédiatement et ne modifie pas la planification.
* **Analyses Automatiques** désactivées : les analyses planifiées sont ignorées. Les réactiver ne lance **pas** d'analyse par elles-mêmes ; la suivante a lieu au prochain créneau (ou appuyez sur **Nouvelle Analyse**).
* **Sans code d'accès (Mode Passif)**, il n'y a pas de planification : Home Assistant utilise les relevés que la sonde émet d'elle-même, environ un par heure.

### 🔬 pH haute résolution (Blue Connect ZODIAC, Mode Actif)
> ✨ **Absent de l'application officielle**, qui affiche le pH à 0,1. Blue Connect Local va plus loin en lisant lui-même le potentiel de l'électrode.

Le pH de la trame calculée est arrondi à 0,1 par la sonde. Avec un code d'accès, chaque analyse lit aussi le potentiel de l'électrode (*trame électrique*) et le convertit avec une **calibration à deux points** : par défaut, celle **enregistrée dans la sonde** (les mêmes registres que l'application officielle écrit), lue une fois et mise en cache jusqu'à ce que la date de calibration de la sonde change. Elle reproduit la formule de la sonde elle-même (elle a retrouvé son pH arrondi sur des centaines de trames réelles), moins l'arrondi : vous obtenez le pH avec **2 décimales**. C'est une *résolution* plus fine : la *justesse* dépend toujours de votre électrode et d'une bonne calibration.

* Le capteur **pH** affiche 2 décimales tant que la dernière trame provient d'une analyse active et que la trame électrique a pu être lue (`source: high_resolution`, `resolution: 0.01`, `calibration_source: probe` ou `integration`). Sinon (trame passive, trame électrique illisible), il revient au pH de la trame calculée (0,1, `source: standard`), calibré avec la calibration standard du pH de l'intégration comme avant. Cette calibration standard ne s'applique **pas** au pH haute résolution.
* **Recommandé** : avec un code d'accès, désactivez **Analyses Internes du Blue Connect (Passives)**, sinon chaque trame passive remplace le pH à 2 décimales par celui à 0,1. Home Assistant le suggère dans **Paramètres > Réparations**, et c'est désactivé par défaut sur les nouvelles installations avec un code d'accès. La sonde continue de mesurer ; Home Assistant ignore simplement ses trames passives.
* Non disponible sur le Blue Connect Plus (Blueriiot).

#### Calibration en mV de l'intégration (optionnelle, prioritaire)
*Options > Calibration des Sondes* (vide par défaut). Avec la sonde plongée dans chaque solution tampon (pH 4 / pH 7), relevez le capteur **pH Brut (mV)** et saisissez les deux valeurs avec le pH cible de chaque solution : les deux, ou aucune. Une fois renseignée, cette calibration remplace celle de la sonde pour le pH haute résolution ; videz les deux valeurs pour revenir en arrière. Sans code d'accès, la calibration par valeur de pH reste disponible dans la section repliée *Calibration par valeur de pH (sans code d'accès)*. Pas à pas : **[Guide de Calibration](docs/calibration_help.fr.md)**.

La case **Envoyer les calibrations au Blue Connect** (nécessite un code d'accès) écrit la ou les calibrations renseignées dans le formulaire dans les registres de la sonde à la prochaine analyse et met à jour leur date de calibration, comme l'assistant de l'application officielle. Elle envoie le pH (les deux valeurs en mV renseignées) et/ou l'ORP (les deux valeurs renseignées), **uniquement ce qui a changé depuis le dernier envoi réussi** : la cocher pour envoyer l'ORP ne réécrit jamais le pH, ni ne rafraîchit sa date. Elle n'est jamais enregistrée. ⚠️ Elle recalibre aussi le pH et l'ORP *standard* de la sonde, ce qu'affiche l'application officielle et ce à quoi ses seuils d'alerte internes sont comparés : ne l'envoyez qu'avec des valeurs auxquelles vous faites confiance. Pour vérifier ce que contient la sonde, activez les capteurs de diagnostic **Calibration pH du Blue Connect** ou **Calibration ORP du Blue Connect** (désactivés par défaut), par exemple `pH 7.0 = 2.8 mV · pH 4.0 = 178.2 mV`.

### ⚡ Calibration de l'ORP (Blue Connect ZODIAC, Mode Actif)
L'ORP de la trame calculée porte déjà la correction propre de la sonde (*référence − mesure*, deux registres écrits par la calibration de l'application officielle). Avec un code d'accès, chaque analyse lit aussi le **potentiel brut de l'électrode** : le capteur **ORP** est ce potentiel plus la correction de la calibration utilisée, donc une calibration n'est jamais appliquée deux fois.

* **Par défaut**, la calibration de la sonde est utilisée (la même valeur que la trame calculée). *Options > Calibration des Sondes* contient deux champs ORP, **vides par défaut** : les mV lus par **ORP Brut (mV)** avec la sonde plongée dans une solution étalon, et les mV de cette solution. Renseignez les deux, ou aucun. Une fois renseignés, ils sont prioritaires sur ceux de la sonde ; videz-les pour revenir en arrière. Ils s'appliquent au potentiel brut, donc ils nécessitent un code d'accès.
* Une trame que la sonde diffuse seule (Mode Passif) n'a pas de trame électrique : le potentiel brut est retrouvé en retirant la correction de la sonde, lue lors de la dernière analyse active, pour que l'ORP ne change pas selon la façon dont la trame est arrivée.
* **Calibration anormale** : si l'écart entre la référence et la valeur mesurée dépasse **100 mV**, ou si la pente de l'électrode pH sort de **50-63 mV/pH** ou son offset à pH 7 dépasse **±60 mV**, un **avertissement** apparaît dans *Paramètres > Réparations* (solution erronée ou périmée, électrode encrassée, ou sonde en fin de vie). Rien n'est bloqué : vous restez libre de conserver et même d'envoyer n'importe quelle calibration. Ces limites sont des repères génériques pour les électrodes, pas une spécification Blue Connect.

### 📡 Proxy Bluetooth ESPHome : Réglages pour les capteurs de diagnostic
La Température, le pH, l'ORP, la Conductivité et la Batterie fonctionnent avec n'importe quel proxy. Les **capteurs de diagnostic ZODIAC** (*Numéro de série de la sonde*, *Première connexion*, *Date de remplacement de la sonde*, *Dernière calibration du pH*, *Dernière calibration de l'ORP*) et les **versions matérielle / logicielle** de la fiche appareil peuvent rester **inconnus** derrière un proxy ESPHome, à cause d'une limite par défaut du proxy : ESP-IDF garde au plus **40 caractéristiques** lors de la découverte d'un appareil (`CONFIG_BT_GATTC_MAX_CACHE_CHAR`, 40 par défaut). Le Blue Connect en a davantage, donc sa table GATT est coupée et `70ea0023` ainsi que les caractéristiques suivantes ne sont jamais vues. Un adaptateur Bluetooth direct n'est pas concerné.

**Correction, dans le YAML ESPHome de votre Proxy** (Framework ESP-IDF requis) :

```yaml
esp32:
  board: esp32dev
  framework:
    type: esp-idf
    sdkconfig_options:
      CONFIG_BT_GATTC_MAX_CACHE_CHAR: "200"

bluetooth_proxy:
  active: true
  cache_services: false
```

* `CONFIG_BT_GATTC_MAX_CACHE_CHAR: "200"` permet au proxy de renvoyer la table complète.
* `cache_services: false` désactive le cache de services du proxy, stocké en mémoire flash : il peut encore contenir l'ancienne table tronquée et la renvoyer malgré la limite relevée. Les services sont alors découverts à chaque connexion, ce qui peut rendre les connexions un peu plus lentes.
* Si votre YAML de proxy est découpé (un modèle commun inclus avec `packages:` plus un petit fichier par appareil), vous pouvez mettre ces clés dans le petit fichier : elles sont fusionnées avec le modèle. Avec plusieurs proxys, appliquez-les à chacun (Home Assistant utilise celui qui reçoit le mieux la sonde).

**Les appliquer :**
1. Dans le tableau de bord ESPHome, cliquez sur **Valider**, puis **Installer > Sans fil** (la première compilation après un changement d'`sdkconfig` est longue).
2. Quand le proxy est de nouveau en ligne, **redémarrez Home Assistant**.
3. Lancez une **Nouvelle analyse**. Les capteurs sont désactivés par défaut : activez-les d'abord dans les entités de l'appareil, ils se remplissent après l'analyse.

**Vérifier :** activez le journal de debug (`custom_components.blue_connect_local: debug`) et cherchez la ligne `GATT table (N characteristics)` pendant une analyse. Avec la correction, elle liste `70ea0023-…` jusqu'à `70ea0030-…` ; sans elle, la liste s'arrête à `70ea0022-…`.

---

### 🐛 Dépannage

<details>
<summary>⚠️ Voir les problèmes fréquents</summary>
  
* **Les capteurs de diagnostic (numéro de série de la sonde, dates) restent `inconnus`** : ils n'existent que sur les sondes ZODIAC, demandent un code d'accès et une analyse active, et doivent d'abord être activés. Derrière un proxy ESPHome, appliquez les [réglages du proxy](#-proxy-bluetooth-esphome--réglages-pour-les-capteurs-de-diagnostic).
* **Erreurs Bluetooth fréquentes** : L'intégration gère automatiquement les tentatives de connexion. Si le capteur indique `Signal Perdu`, le Blue Connect est hors de portée. Rapprochez votre antenne ou [installez un Proxy Bluetooth ESPHome](https://esphome.github.io/bluetooth-proxies/) au plus près du bassin (nécessite juste un ESP32 (~10€) et un chargeur USB).
* **Code d'Accès invalide** : L'intégration vérifie votre code d'accès dès la connexion, donc s'il est erroné vous verrez `Invalid access code` sur le capteur d'état Bluetooth en quelques secondes — inutile d'attendre le timeout complet de l'analyse. Home Assistant vous propose aussi de le ressaisir via une notification **Ré-authentifier** ; vous pouvez également le corriger dans **Configurer ⚙️**, une analyse se déclenche automatiquement dès l'enregistrement.

</details>

---

### 🎯 Cas d'usage
* **Automatisation de sécurité piscine** : déclenchez une notification ou coupez la pompe de filtration si le pH ou l'ORP sort de votre plage de sécurité, grâce aux capteurs binaires `Statut pH` / `Statut ORP (Redox)`.
* **Protection contre le gel** : combinez le capteur binaire `Statut Température` avec une automatisation de chauffage ou de volet lorsque les températures d'hiver approchent de zéro.
* **Rappels de dosage** : utilisez le capteur Statut de l'Indice de Langelier pour être prévenu quand votre eau devient corrosive ou entartrante, avant qu'elle n'abîme votre équipement.
* **Surveillance passive seule** : sans code d'accès, Blue Connect Local fournit tout de même une lecture par heure à partir des émissions de la sonde — utile si vous ne souhaitez pas d'analyses à la demande.

### 🤖 Exemples d'automatisations

<details>
<summary>📋 Notifier quand le pH sort de la plage</summary>

```yaml
automation:
  - alias: "pH piscine hors plage"
    trigger:
      - platform: state
        entity_id: binary_sensor.blue_connect_ph_status
        to: "on"
    action:
      - action: notify.mobile_app_votre_telephone
        data:
          title: "⚠️ Alerte pH piscine"
          message: "Le pH est actuellement {{ states('sensor.blue_connect_ph') }}, hors de la plage configurée."
```
</details>

<details>
<summary>📋 Alerter si la sonde n'a pas donné signe de vie depuis longtemps</summary>

```yaml
automation:
  - alias: "Blue Connect injoignable trop longtemps"
    trigger:
      - platform: event
        event_type: repairs_issue_registry_updated
        event_data:
          action: create
          domain: blue_connect_local
    action:
      - action: notify.mobile_app_votre_telephone
        data:
          title: "🔌 Blue Connect injoignable"
          message: "La sonde Blue Connect n'a pas répondu depuis un moment. Vérifiez sa pile et la portée Bluetooth."
```
</details>

### ⚠️ Limitations connues
* **Portée Bluetooth** : comme tout appareil BLE, le Blue Connect doit rester à portée d'un adaptateur Bluetooth ou d'un [proxy ESPHome](https://esphome.github.io/bluetooth-proxies/). Une bâche épaisse, la distance et les structures métalliques peuvent affaiblir le signal.
* **Pas de notification poussée depuis la sonde** : hors analyses à la demande, les données sont rafraîchies selon les créneaux planifiés (Mode Actif) ou quand la sonde émet son propre relevé, environ une fois par heure (Mode Passif), pas en flux continu.
* **L'ORP (Redox) n'est pas une mesure de chlore** : il reflète le pouvoir oxydant de l'eau (pH, température, stabilisant, vieillissement de la sonde), pas une concentration. Utilisez la valeur ORP avec vos propres seuils et un kit d'analyse pour le taux de chlore réel.
* **Une sonde par entrée** : si vous possédez plusieurs Blue Connect, ajoutez chacune comme une entrée d'intégration distincte.
* **Matériel Blueriiot** (Blue Connect Plus) : Mode Actif uniquement, sans numéro de série, modèle (SKU) ni état du flotteur, car ils viennent de caractéristiques propres aux ZODIAC. Un code d'accès erroné n'est signalé qu'après le délai d'attente de l'analyse. Non testé par moi-même sur du vrai matériel.

---

### 🤝 Contributions & Support
Pour tout bug ou demande d'amélioration, merci d'ouvrir une [Issue](https://github.com/Adrien40/ha-blue-connect-local/issues) sur ce dépôt.

### ⚠️ Avertissement (Disclaimer)
Cette intégration est un projet indépendant. Elle n'a aucun lien, de près ou de loin, avec l'entreprise FLUIDRA/ZODIAC. L'utilisation de ce logiciel se fait sous votre propre responsabilité.

### ⚖️ Licence
Projet sous licence **GPLv3**. Indépendant de la société FLUIDRA. Utilisation sous votre entière responsabilité.

---

**Développé avec ❤️ par @Adrien40**

<a href="https://www.buymeacoffee.com/adrien40"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" width="180"></a>

<!-- Keywords: Home Assistant custom integration, BLE sensor, pool monitoring, local control -->
