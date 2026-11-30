
# MCP Study Tools - Checkpoint Report

## 1. Présentation du projet

MCP Study Tools est un serveur local basé sur
le Model Context Protocol (MCP).

Son objectif est de fournir des outils pédagogiques
à un assistant d'apprentissage.

Technologies :
- Python
- MCP Python SDK
- FastMCP
- Communication STDIO

## 2. Architecture MCP

Le projet utilise une architecture client-serveur.

Client :
- Se connecte au serveur.
- Découvre les outils disponibles.
- Appelle les outils.
- Consulte les ressources.

Serveur :
- Expose les outils pédagogiques.
- Valide les paramètres.
- Retourne des résultats structurés.
- Expose les ressources en lecture seule.

Transport : STDIO.

## 3. Liste des outils

### explain_topic

Paramètres :
- topic : sujet à expliquer.
- level : niveau de l'apprenant.

Fonction :
Retourne une explication pédagogique.

### create_study_plan

Paramètres :
- topic : sujet d'étude.
- days : nombre de jours.

Fonction :
Crée un programme de révision.

Contrainte :
1 <= days <= 14.

### generate_revision_checklist

Paramètres :
- topic : sujet à réviser.

Fonction :
Génère une liste de tâches.

## 4. Ressources MCP

Resource 1 :
project://course-outline

Description :
Retourne le programme pédagogique.

Resource 2 :
project://status

Description :
Retourne l'état du serveur.

Les deux ressources sont accessibles en lecture seule.

## 5. Résultats des tests clients

Test 1 : Liste des outils
Résultat : Succès.

Test 2 : explain_topic avec MCP
Résultat : Succès.

Test 3 : create_study_plan avec 5 jours
Résultat : Succès.

Test 4 : Lecture de course-outline
Résultat : Succès.

Test 5 : Sujet vide
Résultat :
{
  "success": false,
  "error": "EMPTY_TOPIC",
  "message": "Veuillez fournir un sujet à expliquer."
}

Test 6 : Nombre de jours = 20
Résultat :
{
  "success": false,
  "error": "DAYS_OUT_OF_RANGE",
  "message": "Le nombre de jours doit être compris entre 1 et 14."
}

## 6. Démonstration agent

Requête :
"Prépare-moi un plan de 5 jours pour apprendre Python."

Décision :
create_study_plan

Arguments :
{
  "topic": "Python",
  "days": 5
}

Résultat :
Le serveur retourne un planning de 5 jours.

L'agent vérifie que l'outil appartient
à la liste des outils autorisés avant son appel.

## 7. Gestion des erreurs

Le serveur contrôle :
- Les sujets vides.
- Les sujets trop longs.
- Les niveaux non autorisés.
- Les durées hors limites.
- Les types de données incorrects.

Les erreurs sont retournées sous forme
de résultats JSON structurés et compréhensibles.

## 8. Notes de sécurité

- Aucun code utilisateur n'est exécuté.
- Aucun accès arbitraire aux fichiers n'est autorisé.
- Le nombre de jours est limité entre 1 et 14.
- Les sujets sont limités à 100 caractères.
- Le client utilise une liste blanche d'outils.
- Les ressources sont en lecture seule.
- Le serveur utilise STDIO local.

## 9. Conclusion

Ce projet démontre comment créer un serveur MCP
local et permettre à un assistant d'apprentissage
d'utiliser des outils externes de manière structurée.

Le client découvre les outils, vérifie leur autorisation
et les appelle à travers le protocole MCP.
