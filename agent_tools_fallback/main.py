
import os

from dotenv import load_dotenv
from typing import Literal
from pydantic import BaseModel, Field

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage

from tools import calculator, web_search


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY introuvable dans .env")


# ==========================================
# 2. INITIALISATION GEMINI
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


# ==========================================
# 3. MODELE DE DECISION
# ==========================================

class AgentDecision(BaseModel):

    action: Literal[
        "calculator",
        "search",
        "direct"
    ] = Field(
        description="Outil à utiliser ou réponse directe"
    )

    tool_input: str = Field(
        description="Expression mathématique ou requête de recherche. Vide si direct."
    )


# ==========================================
# 4. PROMPT DE DECISION
# ==========================================

router_prompt = """
Tu es le routeur d'un agent intelligent.

Tu dois analyser la question de l'utilisateur
et choisir la meilleure action.

Règles :

1. calculator :
   Pour les opérations mathématiques.
   Exemple : Combien font 12 * 8 ?
   Exemple : sqrt(144) + 5
   Dans tool_input, donne uniquement l'expression mathématique.

2. search :
   Pour rechercher des informations sur Internet.
   Exemple : Parle-moi des dernières actualités technologiques.
   Exemple : Parle-moi de la Tunisie.
   Exemple : Test de recherche 404.
   Dans tool_input, donne la requête de recherche.

3. direct :
   Pour les questions simples auxquelles tu peux répondre
   sans outil.
   Exemple : Qui es-tu ?
   Dans tool_input, mets une chaîne vide.

Retourne une seule décision structurée.
"""


router = llm.with_structured_output(AgentDecision)


# ==========================================
# 5. FONCTION DE FALLBACK
# ==========================================

def fallback_response(question, error):

    print("\n[LOG] Activation du FALLBACK")
    print("[LOG] Raison :", error)

    fallback_prompt = f"""
    Tu es un assistant intelligent.

    L'outil externe n'a pas fonctionné.

    Question de l'utilisateur :
    {question}

    Erreur rencontrée :
    {error}

    Réponds directement avec tes connaissances générales.

    Instructions :
    - Sois clair et utile.
    - N'invente pas une recherche Internet.
    - Si la question nécessite des informations récentes,
      précise que tu ne peux pas les vérifier actuellement.
    - Si la question est mathématique, explique ton raisonnement.
    """

    response = llm.invoke(fallback_prompt)

    return {
        "answer": response.content,
        "source": "FALLBACK",
        "success": True
    }


# ==========================================
# 6. AGENT INTELLIGENT
# ==========================================

def run_agent(question):

    print("\n" + "=" * 55)
    print("QUESTION :", question)
    print("=" * 55)

    try:

        # Etape 1 : Décision de l'agent
        decision = router.invoke([
            SystemMessage(content=router_prompt),
            HumanMessage(content=question)
        ])

        print("\n[LOG] Action choisie :", decision.action)

        # ==================================
        # CAS 1 : CALCULATRICE
        # ==================================

        if decision.action == "calculator":

            print("[LOG] Utilisation de la calculatrice")

            try:

                result = calculator(decision.tool_input)

                return {
                    "answer": result,
                    "source": "TOOL: CALCULATOR",
                    "success": True
                }

            except Exception as error:

                return fallback_response(question, error)

        # ==================================
        # CAS 2 : RECHERCHE INTERNET
        # ==================================

        elif decision.action == "search":

            print("[LOG] Utilisation de DuckDuckGo")

            try:

                result = web_search(decision.tool_input)

                # Vérification simple de confiance
                if len(result.strip()) < 60:
                    raise ValueError(
                        "Résultat de recherche trop court"
                    )

                return {
                    "answer": result,
                    "source": "TOOL: WEB SEARCH",
                    "success": True
                }

            except Exception as error:

                return fallback_response(question, error)

        # ==================================
        # CAS 3 : REPONSE DIRECTE
        # ==================================

        elif decision.action == "direct":

            print("[LOG] Réponse directe avec Gemini")

            response = llm.invoke(question)

            return {
                "answer": response.content,
                "source": "LLM DIRECT",
                "success": True
            }

    except Exception as error:

        return fallback_response(question, error)


# ==========================================
# 7. INTERFACE DE TEST
# ==========================================

if __name__ == "__main__":

    print("=" * 55)
    print("AGENT IA AVEC OUTILS ET FALLBACK")
    print("=" * 55)

    print("\nCommandes :")
    print("- exit : quitter")
    print("- reset : aucune mémoire à réinitialiser")

    while True:

        question = input("\nVous : ")

        if question.lower() == "exit":
            print("Au revoir !")
            break

        if not question.strip():
            continue

        result = run_agent(question)

        print("\n========== REPONSE ==========")
        print(result["answer"])

        print("\n========== PROVENANCE ==========")
        print("Source :", result["source"])
        print("Succès :", result["success"])

        print("=" * 55)
