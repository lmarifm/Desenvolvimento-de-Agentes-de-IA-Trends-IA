import os
import unittest
from unittest.mock import MagicMock, patch
from google.genai import errors
import gerador


class TestGeradorFlashcards(unittest.TestCase):
    
    # teste de preparação da solicitação
    def test_preparar_solicitacao_inclui_texto_e_regras(self):
        texto = "A memória RAM é volátil."
        prompt = gerador.preparar_solicitacao(texto)

        self.assertIn(texto, prompt)
        self.assertIn("EXATAMENTE 3 flashcards", prompt)
        self.assertIn("Pergunta:", prompt)
        self.assertIn("Resposta:", prompt)

    # teste de carregamento de configuração 
    @patch("gerador.load_dotenv")
    @patch.dict(os.environ, {"GEMINI_API_KEY": "chave-falsa-teste"}, clear=True)
    def test_carregar_configuracao_padrao(self, _mock_dotenv):
        config = gerador.carregar_configuracao()

        self.assertEqual(config["api_key"], "chave-falsa-teste")
        self.assertEqual(config["modelo"], "gemini-3.5-flash-lite")
        self.assertEqual(config["timeout"], 30)
        self.assertEqual(config["temperature"], 0.7)
        self.assertEqual(config["max_tokens"], 500)

    # teste de carregamento de configuração (parâmetro inválido)
    @patch("gerador.load_dotenv")
    @patch.dict(
        os.environ,
        {"GEMINI_API_KEY": "chave-falsa", "GEMINI_TEMPERATURE": "5.0"},
        clear=True,
    )
    def test_carregar_configuracao_temperatura_invalida(self, _mock_dotenv):
        with self.assertRaises(SystemExit):
            gerador.carregar_configuracao()

    # teste de tratamento de resposta válida
    def test_tratar_resposta_valida(self):
        bruta = "  Pergunta: O que é RAM?\nResposta: Memória volátil.  "
        resultado = gerador.tratar_resposta(bruta)

        self.assertEqual(resultado, "Pergunta: O que é RAM?\nResposta: Memória volátil.")

    # teste de tratamento de resposta vazia
    def test_tratar_resposta_vazia(self):
        with self.assertRaises(ValueError):
            gerador.tratar_resposta("   ")

    # teste de tratamento de resposta fora do padrão
    def test_tratar_resposta_fora_do_padrao(self):
        with self.assertRaises(ValueError):
            gerador.tratar_resposta("Aqui está um resumo sem o formato esperado.")

    # teste de erro simulado: Timeout
    def test_chamar_modelo_timeout(self):
        client_mock = MagicMock()
        client_mock.models.generate_content.side_effect = TimeoutError("timed out")

        with self.assertRaises(RuntimeError) as contexto:
            gerador.chamar_modelo(client_mock, "gemini-3.5-flash-lite", "prompt teste")

        self.assertIn("timeout", str(contexto.exception).lower())

    # teste de erro simulado
    def test_chamar_modelo_indisponibilidade_503(self):
        client_mock = MagicMock()
        erro_503 = errors.APIError(503, {"error": {"message": "Service Unavailable"}})
        client_mock.models.generate_content.side_effect = erro_503

        with self.assertRaises(RuntimeError) as contexto:
            gerador.chamar_modelo(client_mock, "gemini-3.5-flash-lite", "prompt teste")

        self.assertIn("indisponível", str(contexto.exception).lower())


if __name__ == "__main__":
    unittest.main()