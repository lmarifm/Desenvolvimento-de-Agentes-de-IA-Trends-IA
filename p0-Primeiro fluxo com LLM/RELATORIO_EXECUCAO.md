# Relatório de Execução — P0 (Gerador de Flashcards)

## 1. Decisões Principais

| Decisão Tomada | Alternativa Considerada | Justificativa |
| :--- | :--- | :--- |
| **SDK `google-genai` + `gemini-3.5-flash-lite`** | `gemini-3.8-flash` ou `google-generativeai` | A biblioteca antiga está descontinuada e o `3.8-flash` apresentou alta latência e erro `503`. A versão `-lite` tornou as respostas rápidas e estáveis. |
| **Modularização em 6 funções + `main()`** | Manter todo o código em um único bloco sequencial | Separa responsabilidades (`carregar_configuracao`, `capturar_entrada`, `preparar_solicitacao`, `chamar_modelo`, `tratar_resposta`, `apresentar_resultado`), facilitando manutenção e testes isolados. |
| **Troca de *streaming* para `generate_content` com validação** | Imprimir cada pedaço direto no terminal | Permite validar se a resposta veio vazia ou fora do padrão `Pergunta:`/`Resposta:` antes de exibi-la ao usuário. |
| **Validação de entrada com `.strip()`** | Enviar qualquer texto diretamente para a API | Evita o consumo desnecessário de tokens e requisições inúteis quando o usuário envia um texto vazio ou contendo apenas espaços. |
| **Tratamento diferenciado de erros + `HttpOptions(timeout)`** | Um único `except Exception` genérico | Traduz falhas de autenticação (`400/401/403`), indisponibilidade (`503`), rede e *timeout* em mensagens claras, sem expor *traceback* técnico. |
| **Loop contínuo com `while True` e comando `'sair'`** | Encerrar o script após cada geração | Melhora a usabilidade no terminal, deixando o gerador pronto para receber novos textos em sequência sem precisar reiniciar o script. |
| **Suíte automatizada `test_gerador.py` com `unittest.TestCase`** | Manter script manual (`testes_simulados.py`) | Padroniza a execução de 8 testes automatizados da lógica local (`python3 -m unittest -v`) sem chamadas reais à API. |
| **Parâmetros de geração no `.env` (`GEMINI_TEMPERATURE` e `GEMINI_MAX_TOKENS`)** | Alterar valores diretamente no código-fonte | Permite ajustar criatividade e limite de tokens sem modificar o núcleo da aplicação. |
| **Logs estruturados com `logging` em `execucao.log`** | Usar `print()` ou salvar respostas completas | Facilita o diagnóstico registrando apenas metadados (modelo, parâmetros, tamanho da entrada, duração e código de erro), sem expor chaves, tokens ou texto do usuário. |
---

## 2. Testes e Resultados (Reais vs. Simulados)

| Teste | Tipo | Entrada / Situação | Resultado Esperado | Status |
| :--- | :---: | :--- | :--- | :---: |
| **Geração com sucesso** | Real | Parágrafo técnico de slide | Retornar exatamente 3 flashcards no padrão | ✅ Passou |
| **Texto longo (limite do prompt)** | Real | Envio de texto extenso de slide | Respeitar a regra rígida do prompt (sem gerar 4 ou mais) | ✅ Passou |
| **Execução contínua** | Real | Enviar textos em sequência e digitar `sair` | Manter o loop ativo e encerrar apenas ao digitar `sair` | ✅ Passou |
| **Entrada vazia** | Real | Pressionar `Enter` sem texto | Exibir aviso e pedir nova entrada sem chamar a API | ✅ Passou |
| **Credencial ausente** | Real | `GEMINI_API_KEY` comentada no `.env` | Avisar erro de configuração e encerrar com segurança | ✅ Passou |
| **Configuração inválida** | Real | `GEMINI_TIMEOUT=abc` no `.env` | Avisar que o timeout deve ser inteiro > 0 e encerrar | ✅ Passou |
| **Credencial inválida** | Real | Chave falsa no `.env` | Mensagem amigável de credencial inválida | ✅ Passou |
| **Falha de comunicação** | Real | Execução com Wi-Fi desligado | Mensagem amigável de falta de conexão | ✅ Passou |
| **Timeout** | Simulado | `TimeoutError` via `MagicMock` | Mensagem amigável de tempo excedido | ✅ Passou |
| **Indisponibilidade (`503`)** | Simulado | `APIError(503)` via `MagicMock` | Mensagem amigável de serviço indisponível | ✅ Passou |
| **Resposta vazia / fora do padrão** | Simulado | Strings inválidas em `tratar_resposta()` | Lançar `ValueError` com aviso claro | ✅ Passou |
| **Preparação do prompt** | Automatizado | Texto de exemplo em `preparar_solicitacao()` | Incluir o texto e as regras obrigatórias no prompt | ✅ Passou |
| **Configuração padrão e inválida** | Automatizado | Variáveis simuladas com `patch.dict` | Carregar padrões corretos e encerrar com `GEMINI_TEMPERATURE=5.0` | ✅ Passou |

---

## 3. Falhas e Limitações

- **O que aconteceu:**
  1. Durante os testes iniciais com o modelo `gemini-3.8-flash`, a API apresentou latência acima de 30 segundos e retornou erro `503 UNAVAILABLE` por pico de demanda.
  2. Ao enviar textos longos, o modelo ignorava o limite inicial ("até 3 flashcards") e chegava a gerar mais de 6 perguntas.
  3. Na primeira versão, o programa encerrava após uma única resposta, exigindo rodar `python3 gerador.py` novamente para cada novo texto.
- **Como foi identificado:** Durante testes práticos no terminal com textos reais e extensos de slides.
- **Como foi tratado:**
  1. Migrei para o modelo `gemini-3.5-flash-lite` e configurei *timeout* explícito com tratamento diferenciado de exceções.
  2. Reforcei o prompt com uma regra explícita e restritiva (*"Crie EXATAMENTE 3 flashcards. NUNCA gere mais de 3, mesmo que o texto seja muito longo"*) e adicionei validação em `tratar_resposta()`.
  3. Implementei um laço `while True` com saída controlada pelo comando `'sair'`.
- **Por que permanece:** A dependência de conexão com a internet e eventuais instabilidades externas da API permanecem por ser uma solução em nuvem, mas agora são reconhecidas e tratadas com mensagens amigáveis sem interromper o loop.

---

## 4. Uso de IA no Desenvolvimento

- **Ferramenta utilizada:** Gemini.
- **Tarefa delegada:** Apoio na depuração de biblioteca descontinuada, estruturação do tratamento de exceções e organização da documentação (`README.md` e relatório).
- **Resultado aproveitado:** Migração para `google-genai`, validações de entrada/configuração/resposta e estrutura dos arquivos Markdown.
- **Correções ou alterações realizadas:** Adaptação dos comandos e caminhos de diretórios para o ambiente local (Linux/VS Code) e ajuste da estrutura de README raiz vs. pasta do P0.
- **Forma de verificação:** Execução manual no terminal testando cenários reais de sucesso e falha, execução de python3 -m unittest -v.

---

## 5. Validação em Ambiente Limpo

- **Procedimento:** Criação de um novo ambiente virtual zerado (`venv_limpo`), instalação das dependências exclusivamente via `pip install -r requirements.txt` seguindo o `README.md`, execução da suíte `python3 -m unittest -v` (8/8 aprovados) e teste real com `python3 gerador.py`.
- **Resultado:** Todos os passos funcionaram sem erros ou ajustes extras, confirmando a portabilidade do projeto.

## 6. Reflexão Final

- **Principal aprendizado:** Como integrar um LLM de forma segura e modular em Python, separando responsabilidades, isolando credenciais e tratando falhas externas de forma amigável.
- **Competência mais desenvolvida:** Depuração de ambiente Linux/Python (uso de `venv`, caminhos de diretório, leitura de mensagens de erro) e fluxo profissional com Git (branches, PRs e tags).
- **Aspecto a aprimorar:** Maior autonomia na escrita inicial de validações e testes automatizados.