
import os
import json
import pandas as pd

from pathlib import Path
from datetime import date
from dotenv import load_dotenv

from pydantic import BaseModel, Field, field_validator

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_google_genai import ChatGoogleGenerativeAI


# ==========================================
# 1. CONFIGURATION
# ==========================================

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise ValueError("GOOGLE_API_KEY introuvable dans .env")

BASE_DIR = Path(__file__).resolve().parent

DOCUMENTS_DIR = BASE_DIR / "documents"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)


# ==========================================
# 2. MODELE PYDANTIC
# ==========================================

class DocumentMetadata(BaseModel):

    titre: str = Field(
        ...,
        min_length=2,
        description="Titre du document"
    )

    auteur: str = Field(
        ...,
        min_length=2,
        description="Auteur du document"
    )

    date_de_publication: date = Field(
        ...,
        description="Date au format AAAA-MM-JJ"
    )

    mots_cles: list[str] = Field(
        ...,
        min_length=1,
        description="Liste des mots-clés"
    )

    type_document: str = Field(
        ...,
        description="Type : rapport, article, étude, etc."
    )

    @field_validator("titre", "auteur", "type_document")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Ce champ ne doit pas être vide")
        return value.strip()

    @field_validator("mots_cles")
    @classmethod
    def validate_keywords(cls, value):
        cleaned = [word.strip() for word in value if word.strip()]

        if not cleaned:
            raise ValueError("Au moins un mot-clé est requis")

        return cleaned


# ==========================================
# 3. INITIALISATION DU PARSEUR JSON
# ==========================================

parser = JsonOutputParser(
    pydantic_object=DocumentMetadata
)


# ==========================================
# 4. INITIALISATION DU MODELE GEMINI
# ==========================================

model = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    temperature=0
)


# ==========================================
# 5. CREATION DU PROMPT
# ==========================================

prompt = PromptTemplate(
    template="""
Tu es un expert en analyse et extraction de documents.

Ta mission est d'extraire les métadonnées du document fourni.

Champs obligatoires :
- titre
- auteur
- date_de_publication
- mots_cles
- type_document

Instructions :
1. Extrais uniquement les informations présentes dans le document.
2. N'invente aucune information.
3. Si une information est absente, utilise null.
4. La date doit être au format AAAA-MM-JJ.
5. Les mots-clés doivent être une liste de chaînes.
6. Le résultat doit respecter strictement le format JSON.

IMPORTANT :
Retourne uniquement les données JSON.

Format attendu :
{format_instructions}

Document à analyser :
{document_text}
""",
    input_variables=["document_text"],
    partial_variables={
        "format_instructions": parser.get_format_instructions()
    }
)


# ==========================================
# 6. CREATION DE LA CHAINE LANGCHAIN
# ==========================================

chain = prompt | model | parser


# ==========================================
# 7. LECTURE DES DOCUMENTS
# ==========================================

def load_documents():

    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):

        try:
            content = file_path.read_text(encoding="utf-8")

            documents.append({
                "filename": file_path.name,
                "content": content
            })

        except Exception as error:
            print(f"Erreur de lecture {file_path.name}: {error}")

    return documents


# ==========================================
# 8. EXTRACTION ET VALIDATION
# ==========================================

def extract_metadata(documents):

    structured_metadata = []
    rejected_documents = []

    for document in documents:

        print(f"\nAnalyse de : {document['filename']}")

        try:

            # Extraction avec Gemini et JsonOutputParser
            extracted_data = chain.invoke({
                "document_text": document["content"]
            })

            # Validation stricte avec Pydantic
            validated_data = DocumentMetadata.model_validate(
                extracted_data
            )

            # Conversion en dictionnaire
            metadata = validated_data.model_dump(mode="json")

            metadata["nom_fichier"] = document["filename"]

            structured_metadata.append(metadata)

            print("Document validé avec succès !")
            print(metadata)

        except Exception as error:

            rejected_documents.append({
                "nom_fichier": document["filename"],
                "erreur": str(error)
            })

            print("Document rejeté :", error)

    return structured_metadata, rejected_documents


# ==========================================
# 9. EXPORTATION JSON
# ==========================================

def export_json(metadata):

    output_file = OUTPUT_DIR / "metadata.json"

    with open(output_file, "w", encoding="utf-8") as file:

        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"\nFichier JSON créé : {output_file}")


# ==========================================
# 10. EXPORTATION CSV
# ==========================================

def export_csv(metadata):

    if not metadata:
        print("Aucune donnée valide à exporter en CSV.")
        return

    dataframe = pd.DataFrame(metadata)

    # Conversion de la liste de mots-clés en texte
    dataframe["mots_cles"] = dataframe["mots_cles"].apply(
        lambda keywords: ", ".join(keywords)
    )

    output_file = OUTPUT_DIR / "metadata.csv"

    dataframe.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Fichier CSV créé : {output_file}")


# ==========================================
# 11. PROGRAMME PRINCIPAL
# ==========================================

if __name__ == "__main__":

    print("=" * 55)
    print("SYSTEME D'EXTRACTION DE METADONNEES")
    print("=" * 55)

    # Lecture
    documents = load_documents()

    print(f"\nNombre de documents trouvés : {len(documents)}")

    # Extraction + validation
    metadata, rejected = extract_metadata(documents)

    # Exportation
    export_json(metadata)
    export_csv(metadata)

    # Rapport final
    print("\n" + "=" * 55)
    print("RAPPORT FINAL")
    print("=" * 55)

    print(f"Documents traités : {len(documents)}")
    print(f"Documents validés : {len(metadata)}")
    print(f"Documents rejetés : {len(rejected)}")

    if rejected:
        print("\nDocuments rejetés :")

        for item in rejected:
            print(item)

    print("\nTraitement terminé !")
