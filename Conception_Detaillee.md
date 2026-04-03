# Conception Technique Détaillée du Projet d'Automatisation VLAN

Ce document détaille l'architecture logicielle, la modélisation des données et la logique d'exécution de votre projet Python basé sur RESTCONF. Il est idéal pour rédiger un rapport de projet ou justifier vos choix techniques devant le jury.

## 1. Architecture Logicielle (L'approche Modulaire)

Le projet a été pensé selon une approche de conception modulaire séparant distinctement l'affichage, la logique métier et le réseau (similaire au modèle MVC) :

- **L'Interface (Vue) => `menu.py` :** Gère uniquement les interactions avec l'utilisateur (affichage des couleurs de la console, boucle infinie du menu, et saisie clavier).
- **Le Contrôleur & Validateur => `vlan.py` et `test_validation.py` :** C'est le centre de contrôle. Il s'assure que les données saisies par l'utilisateur sont propres (VLAN ID correct, Nom non vide) puis il assemble les informations pour formater une demande au système.
- **La Couche d'Accès aux Données (Modèle) => `api.py` :** C'est l'Unique moteur de communication. Il ignore ce qu'est un "VLAN" ; sa seule mission est d'acheminer sécuritairement un payload (paquet de données) en HTTP vers un serveur distant, et d'en rapporter la réponse brute.

---

## 2. Conception de l'Exécution (Étape par Étape)

Voici le cycle de vie précis complet d'une opération au sein de votre code, de la frappe clavier à l'application dans l'équipement réseau Cisco.

### Étape 1 : Désactivation SSL & Initialisation
Puisque le routeur virtuel expérimental (Cisco DevNet Sandbox) utilise souvent des certificats "auto-signés", l'étape 1 du programme (en haut de `api.py`) importe la librairie `urllib3` pour ordonner d'ignorer explicitement les vérifications de certificats HTTPS de "sécurité stricte". Cela permet à Python de ne pas bloquer la connexion (`verify=False`).

### Étape 2 : Le Filtrage des Entrées (Input Validation)
Lorsqu'une création de VLAN est sélectionnée, le programme invoque les méthodes de `test_validation.py`. Cette étape est cruciale en développement logiciel pour éviter une erreur serveur (HTTP 400 Bad Request). On force le VLAN à être un nombre entier défini, ce qui protège la requête asynchrone qui va suivre.

### Étape 3 : Modélisation YANG & Formatage JSON
L'API RESTCONF du routeur Cisco exige que lui on parle dans sa langue : les modèles **YANG** (ici le namespace `Cisco-IOS-XE-native`).
Le fichier `vlan.py` va générer (concevoir en mémoire) un objet dictionnaire en Python qui sera transformé (sérialisation) en **JSON** :
```json
{
    "Cisco-IOS-XE-vlan:vlan-list": [
        {
            "id": <ID_VLAN>,
            "name": "<NOM_VLAN>"
        }
    ]
}
```
C'est le "Payload" (La cargaison d'informations).

### Étape 4 : L'Armement de la Requête HTTPS (Les Headers)
Avant de l'envoyer au réseau, `api.py` appose les timbres sur l'enveloppe et y joint les clés :
- **L'authentification** : Utilisation de `HTTPBasicAuth` pour encoder les credentials (votre nom et mot de passe secret `6op-EUMe-13d61`).
- **Les Headers HTTP** : Ajout de la balise critique `Content-Type: application/yang-data+json` pour forcer le routeur à comprendre que l'on ne lui envoie pas un simple texte, mais des instructions d'infrastructure YANG traduites en JSON.

### Étape 5 : Le Transport et le Mapping C.R.U.D
L'application appelle la méthode HTTP appropriée grâce à la librairie `requests` via l'URL cible (`.../restconf/data/.../vlan`). La conception suit méticuleusement l'architecture d'API REST :
1. **Créer (Post)** : La requête `POST` est envoyée à la racine pour "pousser" un nouveau VLAN.
2. **Lire (Get)** : La requête `GET` demande au routeur de renvoyer le dictionnaire JSON de ce qu'il connait.
3. **Modifier (Put)** : La requête `PUT` requiert une URL spécifique au VLAN (`/vlan-list=ID`). Elle indique au routeur : "Écrase complétement le contenu de la cible par ces nouvelles données".
4. **Supprimer (Delete)** : La requête `DELETE` est lancée sans aucun JSON (payload vide), juste sur l'URL spécifique, ordonnant au routeur la destruction de l'entrée.

### Étape 6 : Capture de Réponses et Exception Handling
La conception termine son exécution de manière robuste (slide 16 de votre PPT).
Le routeur Cisco répond à Python avec un **Code de Statut HTTP**.
L'`api.py` analyse immédiatement ce statut :
- **200 (OK), 201 (Créé) ou 204 (Aucun contenu retourné mais succès)** => Le code signale à `vlan.py` que c'est une réussite, qui renvoie en console le message de succès vert.
- En parallèle, un bloc massif d'exceptions `try/except` entoure l'étape 5. En cas de `requests.exceptions.Timeout` (le routeur ne répond plus) ou `ConnectionError` (vous n'avez plus de wifi), le code intercepte le crash système et affiche poliment : *"❌ Le switch met trop de temps à répondre"*. Cette conception "Fail-Safe" empêche la console de l'utilisateur de s'éteindre d'une erreur rouge illisible.
