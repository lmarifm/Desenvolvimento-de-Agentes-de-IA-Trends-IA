from unittest.mock import MagicMock
from google.genai import errors
from gerador import chamar_modelo, tratar_resposta


def testar_resposta_vazia():
    try:
        tratar_resposta("   ")
        print("[FALHOU] Resposta vazia não lançou erro.")
    except ValueError as erro:
        print(f"[PASSOU] Resposta vazia -> {erro}")


def testar_formato_inesperado():
    try:
        tratar_resposta("Aqui está um resumo solto sem o formato combinado.")
        print("[FALHOU] Formato inesperado não lançou erro.")
    except ValueError as erro:
        print(f"[PASSOU] Formato inesperado -> {erro}")


def testar_timeout_simulado():
    client_falso = MagicMock()
    client_falso.models.generate_content.side_effect = TimeoutError("Request timed out")

    try:
        chamar_modelo(client_falso, "gemini-3.5-flash-lite", "prompt teste")
        print("[FALHOU] Timeout não lançou erro.")
    except RuntimeError as erro:
        print(f"[PASSOU] Timeout simulado -> {erro}")


def testar_indisponibilidade_503_simulada():
    client_falso = MagicMock()
    erro_503 = errors.APIError(503, {"error": {"message": "Service Unavailable"}})
    client_falso.models.generate_content.side_effect = erro_503

    try:
        chamar_modelo(client_falso, "gemini-3.5-flash-lite", "prompt teste")
        print("[FALHOU] Erro 503 não lançou erro.")
    except RuntimeError as erro:
        print(f"[PASSOU] Indisponibilidade 503 simulada -> {erro}")


if __name__ == "__main__":
    print("=== EXECUTANDO TESTES SIMULADOS ===")
    testar_resposta_vazia()
    testar_formato_inesperado()
    testar_timeout_simulado()
    testar_indisponibilidade_503_simulada()