
import asyncio
import sys
import json

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


BASE_DIR = Path(__file__).resolve().parent
SERVER_PATH = BASE_DIR / "server.py"


# =========================================
# 1. SELECTION DE L'OUTIL
# =========================================

def choose_tool(user_request):

    request = user_request.lower()

    if "plan" in request or "jours" in request:

        return {
            "tool_name": "create_study_plan",
            "arguments": {
                "topic": extract_topic(request),
                "days": extract_days(request)
            }
        }

    elif "checklist" in request or "révision" in request:

        return {
            "tool_name": "generate_revision_checklist",
            "arguments": {
                "topic": extract_topic(request)
            }
        }

    else:

        return {
            "tool_name": "explain_topic",
            "arguments": {
                "topic": extract_topic(request),
                "level": "beginner"
            }
        }


# =========================================
# 2. EXTRACTION DES INFORMATIONS
# =========================================

def extract_days(request):

    import re

    match = re.search(r"\b(\d+)\s*(?:jours?|days?)\b", request)

    if match:
        return int(match.group(1))

    return 3


def extract_topic(request):

    words = request.split()

    ignored_words = [
        "crée", "creer", "créer", "moi", "un", "une",
        "le", "la", "les", "de", "pour", "apprendre",
        "explique", "explique-moi", "génère", "une",
        "checklist", "révision", "plan", "jours", "jour",
        "me", "sur", "à", "du", "des"
    ]

    topic_words = [
        word for word in words
        if word.lower() not in ignored_words
        and not word.isdigit()
    ]

    return " ".join(topic_words).strip()


# =========================================
# 3. VALIDATION DE L'OUTIL
# =========================================

def validate_decision(decision, available_tools):

    tool_name = decision.get("tool_name")
    arguments = decision.get("arguments")

    allowed_tools = {
        tool.name for tool in available_tools
    }

    if tool_name not in allowed_tools:
        raise ValueError("Outil non autorisé.")

    if not isinstance(arguments, dict):
        raise ValueError("Arguments invalides.")

    if tool_name in [
        "explain_topic",
        "create_study_plan",
        "generate_revision_checklist"
    ]:

        topic = arguments.get("topic")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Le sujet est obligatoire.")

    if tool_name == "create_study_plan":

        days = arguments.get("days")

        if type(days) is not int or not 1 <= days <= 14:
            raise ValueError("Le nombre de jours doit être entre 1 et 14.")

    return tool_name, arguments


# =========================================
# 4. EXECUTION DE L'AGENT
# =========================================

async def main():

    user_request = input(
        "\nQue souhaitez-vous faire ? "
    )

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            await session.initialize()

            # Récupérer les outils disponibles
            tools_response = await session.list_tools()

            available_tools = tools_response.tools

            print("\nOutils disponibles :")

            for tool in available_tools:
                print("-", tool.name)

            try:

                # L'agent choisit un outil
                decision = choose_tool(user_request)

                print("\nDécision de l'agent :")
                print(json.dumps(
                    decision,
                    indent=4,
                    ensure_ascii=False
                ))

                # Validation
                tool_name, arguments = validate_decision(
                    decision,
                    available_tools
                )

                print("\nOutil validé :", tool_name)

                # Appel MCP
                result = await session.call_tool(
                    tool_name,
                    arguments
                )

                if result.isError:
                    print("\nErreur retournée par le serveur :")

                    for content in result.content:
                        if hasattr(content, "text"):
                            print(content.text)

                else:
                    print("\nRésultat de l'agent :")

                    print(json.dumps(
                        result.structuredContent,
                        indent=4,
                        ensure_ascii=False
                    ))

            except Exception as error:

                print("\nErreur de l'agent :", str(error))


if __name__ == "__main__":
    asyncio.run(main())
