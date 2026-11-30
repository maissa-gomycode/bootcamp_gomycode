
import os
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_core.prompts import ChatPromptTemplate


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY introuvable dans .env")


# ==========================================
# 2. INITIALISATION DU MODELE GEMINI
# ==========================================

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


# ==========================================
# 3. DOCUMENT SOURCE
# ==========================================

document = """
La tour Eiffel, située à Paris, en France, a été construite
entre 1887 et 1889 pour servir d'arche d'entrée à
l'Exposition universelle de 1889.

Conçue par la société d'ingénierie de Gustave Eiffel,
elle a d'abord suscité des critiques de la part d'artistes
et d'intellectuels qui la jugeaient disgracieuse.

Aujourd'hui, la tour Eiffel est l'un des monuments les
plus visités au monde, attirant plus de 7 millions de
visiteurs par an.

En 2015, des systèmes d'éclairage spéciaux ont été ajoutés
afin d'embellir son apparence nocturne et d'améliorer
son efficacité énergétique.
"""


# ==========================================
# 4. FRACTIONNEMENT DU DOCUMENT
# ==========================================

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=200,
    chunk_overlap=30,
    separators=["\n\n", "\n", ". ", " ", ""]
)

chunks = text_splitter.split_text(document)

print("\n========== CHUNKS ==========")

for i, chunk in enumerate(chunks, start=1):
    print(f"\nChunk {i} :")
    print(chunk)


# ==========================================
# 5. EXTRACTION DES FAITS CLES
# ==========================================

facts_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Tu es un assistant spécialisé dans l'analyse documentaire.

        Ta mission est d'extraire les faits importants du document.

        Identifie :
        - Les dates
        - Les lieux
        - Les personnes
        - Les chiffres
        - Les événements
        - Les objectifs

        Ne crée aucune information.
        Réponds en français avec des listes structurées.
        """
    ),
    ("human", "Voici le document :\n{document}")
])

facts_chain = facts_prompt | llm

print("\n========== EXTRACTION DES FAITS ==========")

facts_response = facts_chain.invoke({
    "document": document
})

print(facts_response.content)


# ==========================================
# 6. GENERATION DU RESUME
# ==========================================

summary_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        Tu es un assistant spécialisé dans le résumé de documents.

        Génère un résumé court, clair et fidèle au document.

        Consignes :
        - Conserve les informations essentielles.
        - Mentionne les dates importantes.
        - Évite les répétitions.
        - Ne rajoute aucune information.
        - Réponds en français.
        """
    ),
    ("human", "Résume le document suivant :\n{document}")
])

summary_chain = summary_prompt | llm

print("\n========== RESUME DU DOCUMENT ==========")

summary_response = summary_chain.invoke({
    "document": document
})

print(summary_response.content)


# ==========================================
# 7. ANALYSE DE CHAQUE CHUNK (OPTIONNEL)
# ==========================================

print("\n========== ANALYSE DES CHUNKS ==========")

for i, chunk in enumerate(chunks, start=1):

    response = summary_chain.invoke({
        "document": chunk
    })

    print(f"\nRésumé du chunk {i} :")
    print(response.content)


# ==========================================
# 8. FIN DU PROGRAMME
# ==========================================

print("\nAnalyse terminée avec succès !")
