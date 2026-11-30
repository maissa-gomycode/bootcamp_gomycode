
import ast
import math
import operator

from langchain_community.tools import DuckDuckGoSearchRun


# ==========================================
# 1. OUTIL CALCULATRICE
# ==========================================

def calculator(expression: str):

    operations = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Pow: operator.pow,
        ast.Mod: operator.mod,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def calculate(node):

        if isinstance(node, ast.Expression):
            return calculate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value

            raise ValueError("Valeur non autorisée")

        if isinstance(node, ast.BinOp):
            operation = operations.get(type(node.op))

            if operation is None:
                raise ValueError("Opération non autorisée")

            return operation(
                calculate(node.left),
                calculate(node.right)
            )

        if isinstance(node, ast.UnaryOp):
            operation = operations.get(type(node.op))

            if operation is None:
                raise ValueError("Opération non autorisée")

            return operation(calculate(node.operand))

        if isinstance(node, ast.Call):
            if (
                isinstance(node.func, ast.Name)
                and node.func.id == "sqrt"
                and len(node.args) == 1
            ):
                return math.sqrt(calculate(node.args[0]))

            raise ValueError("Fonction non autorisée")

        raise ValueError("Expression invalide")

    try:
        tree = ast.parse(expression, mode="eval")
        result = calculate(tree)

        return str(result)

    except Exception as error:
        raise ValueError(f"Erreur calculatrice : {error}")


# ==========================================
# 2. OUTIL DE RECHERCHE INTERNET
# ==========================================

search_engine = DuckDuckGoSearchRun()


def web_search(query: str):

    # Simulation d'une panne pour tester le fallback
    if "404" in query.lower():
        raise RuntimeError("Erreur 404 : outil de recherche indisponible")

    result = search_engine.invoke(query)

    if not result:
        raise RuntimeError("Aucun résultat de recherche")

    return result
