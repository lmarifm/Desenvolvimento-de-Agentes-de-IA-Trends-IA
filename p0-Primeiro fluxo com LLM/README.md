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
- [ ] **Intermediário:** *A implementar*
- [ ] **Avançado:** *A implementar*

## Limites do Projeto
- Processa apenas texto colado diretamente no terminal (ainda não lê arquivos `.pdf` ou `.pptx`).
- Gera no máximo 3 flashcards por execução.
- Não possui persistência em banco de dados ou exportação direta para o Anki nesta versão.

## Instalação

1. Clone o repositório e acesse a pasta do projeto:
   ```bash
   git clone <https://github.com/lmarifm/Desenvolvimento-de-Agentes-de-IA-Trends-IA.git>
   cd "p0-Primeiro fluxo com LLM"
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
3. Preencha o arquivo `.env` com a sua chave real (as variáveis de modelo e *timeout* são opcionais):

```env
GEMINI_API_KEY=sua_chave_de_api_aqui
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_TIMEOUT=30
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

## Testes Reais vs. Testes Simulados

| Tipo de Teste | Como executar | Cenários validados |
| :--- | :--- | :--- |
| **Testes Reais** | `python3 gerador.py` | Fluxo normal com a API do Gemini, entrada vazia, credencial ausente, configuração inválida, credencial inválida e falha de comunicação (sem internet). |
| **Testes Simulados** | `python3 testes_simulados.py` | Cenários controlados com `unittest.mock`: *timeout*, indisponibilidade temporária (`503`), resposta vazia e resposta fora do padrão `Pergunta:`/`Resposta:`. |


## Exemplos de Entrada e Saída

**Entrada:**
> A memória RAM é uma memória volátil usada para armazenar dados temporários de programas em execução. Quando o computador é desligado, seu conteúdo é perdido.

**Saída esperada:**
```text
--- FLASHCARDS PRONTOS ---
Pergunta: O que significa dizer que a memória RAM é volátil?
Resposta: Significa que ela perde todos os dados armazenados quando o computador é desligado.

Pergunta: Qual é a principal função da memória RAM?
Resposta: Armazenar temporariamente os dados dos programas que estão em execução.

Pergunta: Qual a diferença central entre RAM e SSD?
Resposta: A RAM perde os dados ao desligar (temporária), enquanto o SSD mantém os dados salvos (permanente).

------------------------------
```

## Execução dos Testes
Para reproduzir os cenários de teste manualmente:
1. **Sucesso:** Execute `python gerador.py` e insira um parágrafo de texto válido.
2. **Falha (entrada vazia):** Execute o script e pressione `Enter` sem digitar texto.
3. **Falha (chave/rede):** Remova temporariamente a chave do `.env` ou desconecte a internet e execute o script.

## Limitações Conhecidas
- **Latência elevada:** Em alguns testes locais, a resposta da API ultrapassou 30 segundos, sem exibição progressiva (*streaming*) no terminal.
- **Dependência de conexão:** O sistema não funciona offline.

## Vídeo de Entrega
[link a ser anexado](link_a_ser_anexado_futuramente)