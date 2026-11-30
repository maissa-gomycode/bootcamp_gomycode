
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory


# ==========================================
# 1. CHARGEMENT DE LA CONFIGURATION
# ==========================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY introuvable dans le fichier .env")


# ==========================================
# 2. INITIALISATION DU MODELE GEMINI
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0.7
)


# ==========================================
# 3. DEFINITION DU ROLE DE L'ASSISTANT
# ==========================================

system_prompt = """
Tu es un assistant de voyage professionnel et serviable.

Ton rôle :
- Proposer des destinations touristiques.
- Recommander des voyages adaptés au budget du client.
- Donner des conseils pratiques.
- Être sympathique, clair et professionnel.

Instructions :
- Utilise toujours les informations des conversations précédentes.
- N'oublie pas le budget et les préférences du client.
- Si une information manque, pose une question.
- Réponds toujours en français.
"""


# ==========================================
# 4. CREATION DU PROMPT AVEC MEMOIRE
# ==========================================

prompt = ChatPromptTemplate.from_messages([
    ("system", system_prompt),

    MessagesPlaceholder(
        variable_name="history"
    ),

    ("human", "{input}")
])


# ==========================================
# 5. CREATION DE LA CHAINE LANGCHAIN
# ==========================================

chain = prompt | llm


# ==========================================
# 6. GESTION DE LA MEMOIRE
# ==========================================

store = {}

def get_session_history(session_id: str):

    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()

    return store[session_id]


conversation = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="input",
    history_messages_key="history"
)


# ==========================================
# 7. FONCTION POUR COMMUNIQUER
# ==========================================

def chat(message, session_id="user_1"):

    response = conversation.invoke(
        {"input": message},
        config={
            "configurable": {
                "session_id": session_id
            }
        }
    )

    return response.content


# ==========================================
# 8. INTERFACE DE TEST
# ==========================================

if __name__ == "__main__":

    print("=" * 50)
    print("ASSISTANT DE VOYAGE AVEC MEMOIRE")
    print("=" * 50)

    print("\nTapez 'exit' pour quitter.")
    print("Tapez 'reset' pour effacer la mémoire.\n")

    session_id = "user_1"

    while True:

        user_input = input("Vous : ")

        if user_input.lower() == "exit":
            print("Au revoir !")
            break

        if user_input.lower() == "reset":
            store[session_id] = InMemoryChatMessageHistory()
            print("Mémoire réinitialisée !\n")
            continue

        try:
            answer = chat(user_input, session_id)

            print("\nAssistant :", answer)
            print()

        except Exception as e:
            print("Erreur :", e)
