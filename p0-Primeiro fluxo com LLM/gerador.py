import os  # ferramenta do sistema para ler senhas do computador
import sys  # encerra o programa com segurança
from google import genai  # biblioteca do gemini
from dotenv import load_dotenv  # lê o .env.
from google.genai import errors, types  # errors captura falhas específicas da API; types configura opções como timeout

# CARREGAMENTO DA CONFIGURAÇÃO
def carregar_configuracao():  # isola toda a leitura e validação do .env em uma função própria
    # vai até o arquivo .env e carrega as variáveis dele para a memória
    load_dotenv()

    minha_chave = os.getenv("GEMINI_API_KEY")

    # validação da chave de api antes de tentar conectar
    if not minha_chave or not minha_chave.strip():  
        # adicionado .strip() para barrar chave só com espaços
        print("Erro de configuração: Chave GEMINI_API_KEY não encontrada no arquivo .env.")
        sys.exit(1)  # encerra o script imediatamente e envia codigo ao sistema falando que houve erro

    # lê o modelo do .env (se não existir, usa gemini-3.5-flash-lite como padrão)
    modelo = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()
    if not modelo:  # garante que o nome do modelo não fique vazio
        print("Erro de configuração: O nome do modelo (GEMINI_MODEL) está vazio ou inválido.")
        sys.exit(1)

    # lê o tempo limite em segundos do .env
    timeout_texto = os.getenv("GEMINI_TIMEOUT", "30").strip()
    try:  
        # tenta converter o timeout para número inteiro e valida se é maior que zero
        timeout_segundos = int(timeout_texto)
        if timeout_segundos <= 0:
            raise ValueError
    except ValueError:  #trata configuração inválida caso alguém coloque texto no lugar de número
        print("Erro de configuração: GEMINI_TIMEOUT deve ser um número inteiro maior que zero.")
        sys.exit(1)

    # devolve todas as configurações organizadas em um dicionário
    return {
        "api_key": minha_chave.strip(),
        "modelo": modelo,
        "timeout": timeout_segundos,
    }

# CAPTURA DA ENTRADA
def capturar_entrada():  # isola a interação com o usuário em uma função própria
    while True:  
        # mantém pedindo o texto até o usuário mandar algo válido ou digitar sair
        # input pausa o programa e espera digitar algo
        texto_usuario = input("Cole o texto do seu slide aqui e aperte Enter: \n> ")

        # verifica se o usuário digitou sair
        if texto_usuario.strip().lower() == "sair":
            return None  # devolve none para avisar a função main que é hora de encerrar

        # valida entrada do usuario
        if not texto_usuario.strip():  # strip remove os espaços em branco, se n sobrar nada, nao envia pra ia
            print("Erro: O texto não pode estar vazio. Tente novamente.\n")
            continue  # volta para o início do loop e pede o texto de novo

        return texto_usuario.strip()  # devolve o texto limpo para a próxima etapa

# PREPARAÇÃO DA SOLICITAÇÃO
def preparar_solicitacao(texto_usuario):  
    # isola a montagem do prompt em uma função própria
    prompt = f"""
Você é um assistente de estudos. O usuário vai te passar um texto de um slide de aula.
Sua tarefa é extrair os conceitos mais importantes e criar flashcards para memorização.

REGRAS OBRIGATÓRIAS:
- Crie EXATAMENTE 3 flashcards. NUNCA gere mais de 3, mesmo que o texto seja muito longo.
- Siga exatamente este formato para cada flashcard:

Pergunta: [Sua pergunta curta]
Resposta: [Sua resposta direta e simples]

Texto do slide:
{texto_usuario}
"""
    return prompt  # devolve o prompt pronto para ser enviado ao modelo

# CHAMADA AO MODELO
def chamar_modelo(client, modelo, prompt):  
    #isola a comunicação com a API e o tratamento de erros
    try:  # protege a chamada à API para o programa não travar em caso de erro
        # usa generate_content (em vez de stream) para podermos validar a resposta inteira antes de exibir
        resposta = client.models.generate_content(
            model=modelo,
            contents=prompt
        )
        return resposta.text  # devolve o texto bruto retornado pela ia

    except errors.APIError as erro:  # captura erros específicos devolvidos pelo servidor do Google
        codigo = getattr(erro, "code", None)  # extrai o código HTTP do erro 

        if codigo in (400, 401, 403):  # trata credencial inválida ou sem permissão
            raise RuntimeError(
                "Credencial inválida ou sem permissão. Verifique sua GEMINI_API_KEY no arquivo .env."
            ) from erro
        elif codigo == 404:  # trata modelo inexistente ou digitado errado
            raise RuntimeError(
                f"O modelo '{modelo}' não foi encontrado. Verifique o nome configurado."
            ) from erro
        elif codigo == 429:  # trata limite de requisições da cota gratuita
            raise RuntimeError(
                "Limite de requisições atingido. Aguarde alguns instantes e tente novamente."
            ) from erro
        elif codigo == 503:  # trata indisponibilidade temporária do LLM
            raise RuntimeError(
                "O serviço do Gemini está temporariamente indisponível por alta demanda. Tente novamente em breve."
            ) from erro
        else:  # trata qualquer outro erro inesperado da API sem jogar traceback técnico
            raise RuntimeError(
                "A API do Gemini retornou um erro inesperado. Tente novamente mais tarde."
            ) from erro

    except Exception as erro:  # captura erros de rede/conexão que acontecem antes de chegar na API
        mensagem = str(erro).lower()  # transforma o erro em minúsculas para identificar o tipo de falha

        if "timeout" in mensagem or "timed out" in mensagem:  #trata erro de tempo esgotado 
            raise RuntimeError(
                "A requisição excedeu o tempo limite (timeout). Verifique sua conexão ou tente novamente."
            ) from erro
        else:  # trata falha de comunicação (ex: sem internet ou DNS)
            raise RuntimeError(
                "Falha de comunicação com o servidor. Verifique sua conexão com a internet."
            ) from erro


# TRATAMENTO DA RESPOSTA

def tratar_resposta(resposta_bruta):  
    # função dedicada para validar se a IA respondeu corretamente
    # verifica se a resposta veio nula ou só com espaços em branco
    if not resposta_bruta or not resposta_bruta.strip():
        raise ValueError("O modelo retornou uma resposta vazia. Tente enviar o texto novamente.")

    texto_limpo = resposta_bruta.strip()  #remove espaços e quebras de linha sobrando nas pontas

    # valida se a ia seguiu o formato obrigatório contendo pergunta e resposta
    if "Pergunta:" not in texto_limpo or "Resposta:" not in texto_limpo:
        raise ValueError(
            "A resposta recebida veio em um formato inesperado (fora do padrão Pergunta/Resposta)."
        )

    return texto_limpo  # devolve o texto validado e pronto para exibição

# APRESENTAÇÃO DO RESULTADO
def apresentar_resultado(conteudo):  # isola a exibição final no terminal
    print("\n--- FLASHCARDS PRONTOS ---")  #título antes de exibir os flashcards
    print(conteudo)  #imprime o texto já validado pela função tratar_resposta
    print("\n" + "-" * 30 + "\n")  #pula uma linha e separa do próximo texto



# PRINCIPAL
def main():  # função principal que conecta as 6 etapas em ordem
    config = carregar_configuracao()  # chama a etapa 1 e guarda o dicionário de configurações

    # cria o mensageiro usando a senha, agora com o timeout em milis configurado
    client = genai.Client(
        api_key=config["api_key"],
        http_options=types.HttpOptions(timeout=config["timeout"] * 1000)
    )

    # mensagens iniciais de boas-vindas e instrução de saída
    print(" --- BEM-VINDO AO GERADOR DE FLASHCARDS --- ")
    print("(Digite 'sair' para encerrar)\n")

    while True:  #-loop contínuo para gerar vários flashcards sem reiniciar o programa
        texto_usuario = capturar_entrada()  

        if texto_usuario is None:  
            print("Encerrando o gerador. Bons estudos!")  
            break  
        prompt = preparar_solicitacao(texto_usuario)  
        print("\nProcessando...")  
        try: 
            resposta_bruta = chamar_modelo(client, config["modelo"], prompt)  
            conteudo_tratado = tratar_resposta(resposta_bruta)  
            apresentar_resultado(conteudo_tratado)  
        except (RuntimeError, ValueError) as erro:  
            print(f"\n[Erro] {erro}\n")


if __name__ == "__main__":
    main()