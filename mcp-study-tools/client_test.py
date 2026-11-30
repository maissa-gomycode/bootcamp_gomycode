
import asyncio
import sys
import json

from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Chemin absolu vers server.py
BASE_DIR = Path(__file__).resolve().parent
SERVER_PATH = BASE_DIR / "server.py"


async def main():

    # =========================================
    # 1. PARAMETRES DU SERVEUR
    # =========================================

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_PATH)]
    )

    # =========================================
    # 2. CONNEXION AU SERVEUR
    # =========================================

    async with stdio_client(server_params) as (
        read_stream,
        write_stream
    ):

        async with ClientSession(
            read_stream,
            write_stream
        ) as session:

            # Initialisation
            await session.initialize()

            print("\n===== MCP STUDY TOOLS =====")

            # =========================================
            # 3. LISTER LES OUTILS
            # =========================================

            tools_response = await session.list_tools()

            print("\nOutils disponibles :")

            for tool in tools_response.tools:
                print(f"- {tool.name}")
                print(f"  Description : {tool.description}")

            # =========================================
            # 4. APPELER EXPLAIN_TOPIC
            # =========================================

            print("\n===== TEST 1 : EXPLAIN TOPIC =====")

            result1 = await session.call_tool(
                "explain_topic",
                {
                    "topic": "Python",
                    "level": "beginner"
                }
            )

            print("Résultat :")
            print(json.dumps(
                result1.structuredContent,
                indent=4,
                ensure_ascii=False
            ))

            # =========================================
            # 5. APPELER CREATE_STUDY_PLAN
            # =========================================

            print("\n===== TEST 2 : STUDY PLAN =====")

            result2 = await session.call_tool(
                "create_study_plan",
                {
                    "topic": "MCP",
                    "days": 3
                }
            )

            print("Résultat :")
            print(json.dumps(
                result2.structuredContent,
                indent=4,
                ensure_ascii=False
            ))

            # =========================================
            # 6. APPELER REVISION CHECKLIST
            # =========================================

            print("\n===== TEST 3 : CHECKLIST =====")

            result3 = await session.call_tool(
                "generate_revision_checklist",
                {
                    "topic": "FastAPI"
                }
            )

            print("Résultat :")
            print(json.dumps(
                result3.structuredContent,
                indent=4,
                ensure_ascii=False
            ))

            # =========================================
            # 7. LIRE UNE RESSOURCE
            # =========================================

            print("\n===== TEST 4 : RESOURCE =====")

            resource_result = await session.read_resource(
                "project://course-outline"
            )

            for content in resource_result.contents:
                print(content.text)

            # =========================================
            # 8. TESTER UNE ERREUR
            # =========================================

            print("\n===== TEST 5 : VALIDATION =====")

            error_result = await session.call_tool(
                "explain_topic",
                {
                    "topic": ""
                }
            )

            print("Erreur détectée :", error_result.isError)

            for content in error_result.content:
                if hasattr(content, "text"):
                    print(content.text)


if __name__ == "__main__":
    asyncio.run(main())
