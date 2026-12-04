# Gerador de Flashcards com LLM (P0)

## Problema Escolhido
Estudantes gastam muito tempo resumindo slides extensos manualmente para criar material de revisão ativa.

## Usuário / Público-alvo
Estudantes universitários e vestibulandos que utilizam revisão espaçada (flashcards) para memorizar conteúdos de aulas.

## Justificativa para Utilizar um LLM
A extração de conceitos-chave e a formulação de perguntas e respostas objetivas a partir de texto livre exige compreensão semântica e capacidade de síntese, tarefas que algoritmos baseados em regras fixas não conseguem executar com precisão.

## Funcionamento da Solução
A aplicação em Python recebe um texto de aula via terminal, valida se a entrada não está vazia e envia o conteúdo estruturado em um prompt para a API do Gemini. O modelo retorna até 3 flashcards no formato `Pergunta / Resposta`.

### Evolução por Nível
- [x] **Básico:** Fluxo via terminal, validação de entrada, tratamento de exceções (`try/except`), `.env` e `requirements.txt`.
- [x] **Intermediário:** Modularização em 6 funções + `main()`, validação de resposta, tratamento diferenciado de erros com *timeout* e testes simulados.
- [x] **Avançado:** Parâmetros de geração configuráveis via `.env`, logs seguros (`execucao.log`), suíte automatizada com `unittest` e validação em ambiente limpo.

## Limites do Projeto
- Processa apenas texto colado diretamente no terminal (ainda não lê arquivos `.pdf` ou `.pptx`).
- Gera no máximo 3 flashcards por execução.
- Não possui persistência em banco de dados ou exportação direta para o Anki nesta versão.

## Ambiente e Dependências

* **Python:** `3.12.3`
* **Bibliotecas principais:**
  * `google-genai` (`3.3.0`) — SDK oficial para comunicação com a API do Gemini.
  * `python-dotenv` (`1.2.4`) — Carregamento seguro de variáveis de ambiente via `.env`.

## Instalação

1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone [https://github.com/lmarifm/Desenvolvimento-de-Agentes-de-IA-Trends-IA.git]
   cd Desenvolvimento-de-Agentes-de-IA-Trends-IA/"p0-Primeiro fluxo com LLM"
   ```

2. Crie e ative o ambiente virtual:
   ```bash
   python3 -m venv venv
   # No Linux/macOS:
   source venv/bin/activate
   # No Windows:
   venv\Scripts\activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Configuração de Acesso

1. Crie uma chave de API gratuita no [Google AI Studio](https://aistudio.google.com/).
2. Copie o arquivo de exemplo para criar o seu `.env`:
   ```bash
   cp .env.example .env
```
3. Preencha o arquivo `.env` com a sua chave real:

```env
GEMINI_API_KEY=sua_chave_de_api_aqui
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TIMEOUT=30
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=500
```

> **Segurança:** Nunca versione o arquivo `.env`. Ele já está listado no `.gitignore`.

---

## Execução

Com o ambiente virtual ativado (`source venv/bin/activate`), execute:

```bash
python3 gerador.py
```

### Exemplo de Entrada e Saída

**Entrada:**
> A memória RAM é volátil e armazena dados temporários enquanto o computador está ligado. Já o SSD é uma memória não volátil usada para armazenamento permanente.

**Saída esperada:**

```text
--- FLASHCARDS PRONTOS ---
Pergunta: Qual é a principal característica da memória RAM em relação à volatilidade?
Resposta: Ela é volátil, ou seja, armazena dados temporariamente apenas enquanto o computador está ligado.

Pergunta: Para que serve o SSD no computador?
Resposta: É uma memória não volátil utilizada para armazenamento permanente de dados.

Pergunta: Qual a diferença central entre RAM e SSD?
Resposta: A RAM perde os dados ao desligar (temporária), enquanto o SSD mantém os dados salvos (permanente).
------------------------------
```

---

## Registros de Execução (Logs)

A aplicação registra eventos básicos da execução (inicialização, parâmetros ativos, tamanho da entrada em caracteres, tempo de resposta e tipo de falha) no arquivo local `execucao.log`, ignorado pelo `.gitignore`. Nenhuma chave, token, credencial ou conteúdo do slide do usuário é gravado.

---

## Testes

| Tipo de Teste | Como executar | Cenários validados |
| :--- | :--- | :--- |
| **Testes Automatizados (Sem API)** | `python3 -m unittest -v` | Suíte `test_gerador.py` (8 testes): carregamento de configuração, validação de parâmetros inválidos, montagem do prompt, tratamento de resposta válida/vazia/fora do padrão e erros simulados (*timeout* e `503`). |
| **Testes Reais** | `python3 gerador.py` | Fluxo completo com a API do Gemini, entrada vazia, credencial ausente/inválida, configuração inválida e falha de conexão (sem internet). |

## Limitações Conhecidas
- **Dependência de conexão:** O sistema não funciona offline.

## Vídeo de Entrega
[Clique aqui para assistir](https://youtu.be/ImMHYcIvmNg)