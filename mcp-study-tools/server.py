
from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.exceptions import ToolError

# ==================================================
# 1. CREATION DU SERVEUR MCP
# ==================================================

mcp = FastMCP("mcp-study-tools")


# ==================================================
# 2. OUTIL : EXPLAIN_TOPIC
# ==================================================

@mcp.tool()
def explain_topic(topic: str, level: str = "beginner") -> dict:
    """
    Explique un sujet informatique selon le niveau
    de l'apprenant.
    """

    # Validation du sujet
    if not isinstance(topic, str) or not topic.strip():
        raise ToolError(
            "Le sujet est obligatoire. Veuillez saisir un sujet valide."
        )

    allowed_levels = ["beginner", "intermediate", "advanced"]

    if level not in allowed_levels:
        raise ToolError(
            "Niveau invalide. Choisissez beginner, intermediate ou advanced."
        )

    explanations = {
        "python": "Python est un langage de programmation polyvalent.",
        "mcp": "MCP est un protocole permettant aux applications IA de communiquer avec des outils et des ressources.",
        "api": "Une API permet à deux applications de communiquer entre elles.",
        "fastapi": "FastAPI est un framework Python pour créer des API web."
    }

    explanation = explanations.get(
        topic.lower().strip(),
        f"{topic} est le sujet que nous allons étudier."
    )

    return {
        "success": True,
        "tool": "explain_topic",
        "topic": topic,
        "level": level,
        "explanation": explanation
    }


# ==================================================
# 3. OUTIL : CREATE_STUDY_PLAN
# ==================================================

@mcp.tool()
def create_study_plan(topic: str, days: int = 3) -> dict:
    """
    Génère un plan d'apprentissage organisé par jour.
    """

    if not isinstance(topic, str) or not topic.strip():
        raise ToolError(
            "Le sujet du plan d'étude ne peut pas être vide."
        )

    if type(days) is not int or days < 1 or days > 14:
        raise ToolError(
            "Le nombre de jours doit être compris entre 1 et 14."
        )

    plan = []

    for day in range(1, days + 1):

        plan.append({
            "day": day,
            "title": f"Jour {day} : {topic}",
            "task": f"Étudier et pratiquer la partie {day} de {topic}."
        })

    return {
        "success": True,
        "tool": "create_study_plan",
        "topic": topic,
        "total_days": days,
        "plan": plan
    }


# ==================================================
# 4. OUTIL : GENERATE_REVISION_CHECKLIST
# ==================================================

@mcp.tool()
def generate_revision_checklist(topic: str) -> dict:
    """
    Génère une liste de contrôle pour réviser un sujet.
    """

    if not isinstance(topic, str) or not topic.strip():
        raise ToolError(
            "Le sujet de révision ne peut pas être vide."
        )

    checklist = [
        f"Comprendre les concepts fondamentaux de {topic}.",
        f"Réviser les définitions importantes de {topic}.",
        f"Étudier des exemples pratiques de {topic}.",
        f"Réaliser des exercices sur {topic}.",
        f"Tester ses connaissances sur {topic}."
    ]

    return {
        "success": True,
        "tool": "generate_revision_checklist",
        "topic": topic,
        "total_items": len(checklist),
        "checklist": checklist
    }


# ==================================================
# 5. RESSOURCE EN LECTURE SEULE
# ==================================================

@mcp.resource("project://course-outline")
def course_outline() -> str:
    """
    Retourne le programme du projet MCP.
    Cette ressource est accessible en lecture seule.
    """

    return """
    Programme du projet MCP Study Tools

    1. Introduction au Model Context Protocol.
    2. Architecture Host, Client et Server.
    3. Création des outils MCP.
    4. Utilisation des ressources.
    5. Validation des entrées.
    6. Création d'un client MCP.
    7. Intégration avec un agent IA.
    8. Sécurité et gestion des erreurs.
    """


# ==================================================
# 6. DEMARRAGE DU SERVEUR
# ==================================================

if __name__ == "__main__":
    mcp.run(transport="stdio")
