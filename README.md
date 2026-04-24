# MyClaude — Meu Primeiro MCP Local

Assistente de linha de comando 100% local, construído do zero com Python + [Ollama](https://ollama.com/) (modelo `phi3`). Este projeto foi minha primeira experiência criando um **MCP (Model-Context Protocol)** — um padrão para integrar ferramentas externas a um LLM de forma estruturada.

---

## Objetivo

Explorar na prática como um LLM pode ser aumentado com ferramentas reais, sem depender de nenhuma API paga. A pergunta do usuário ativa automaticamente uma ou mais ferramentas, o contexto coletado é montado num prompt e o modelo responde com base nos dados reais.

```
Você: Devo ligar o ventilador hoje?
[tool: get_weather]
Assistente: Sim, com 31°C e vento fraco de 6,4 km/h o calor é intenso. O uso de ventilador é recomendado.
```

---

## Como funciona

```
Entrada do usuário
      │
      ▼
  Orchestrator ──► find_tools()  ──► match por keywords
      │
      ├─► [tool: get_location]   ──► ipwho.is (IP geolocation)
      ├─► [tool: get_weather]    ──► Open-Meteo API
      │         └─► geocoding    ──► detecta cidade no texto (regex)
      │
      ▼
  PROMPT_TEMPLATE (contexto acumulado)
      │
      ▼
  Ollama / phi3  ──► resposta limpa (max 2 frases)
```

---

## Ferramentas disponíveis

| Tool | O que faz |
|------|-----------|
| `get_location` | Retorna IP, cidade, região, provedor via ipwho.is |
| `get_weather` | Busca temperatura e vento atual via Open-Meteo. Detecta cidade no texto ou usa IP como fallback. Recomenda ligar/desligar ventilador ou ar-condicionado |

---

## Pontos interessantes

- **Zero custo**: Ollama roda local, Open-Meteo e ipwho.is são gratuitos e sem autenticação.
- **Encadeamento de tools**: o orchestrador executa todas as ferramentas que fazem match e junta os contextos antes de chamar o LLM — o modelo recebe tudo de uma vez.
- **Detecção de cidade no texto**: usa regex para extrair nomes de cidades em português do texto livre (`"clima em Juazeiro do Norte"` → geocodifica automaticamente).
- **Limiares calibrados pro nordeste**: os thresholds de ventilador (≥25°C) e ar-condicionado (≥32°C) foram ajustados para cidades quentes.
- **Output blacklist**: impede que o modelo vaze o prompt ou responda em inglês com frases de instrução.

---

## O que este projeto não resolve

- **Sem memória de conversa**: cada pergunta é independente, o histórico não é mantido.
- **Match de ferramentas por keyword**: se a pergunta não contiver uma palavra-chave exata, a tool não é ativada — frágil para paráfrases.
- **Localização por IP é imprecisa**: em redes corporativas ou VPN o resultado pode ser incorreto.
- **Sem streaming**: a resposta só aparece depois que o modelo termina de gerar tudo.
- **Somente português**: as keywords e o prompt estão hardcoded em pt-BR.
- **Modelo limitado**: o `phi3` é leve e rápido, mas comete erros em raciocínios complexos.

---

## Setup

```bash
# 1. Instale o Ollama e baixe o modelo
ollama pull phi3

# 2. Clone e instale dependências
git clone https://github.com/Dowingows/clima-local.git
cd clima-local
pip install requests

# 3. Rode
python main.py
```

---

## Estrutura

```
myclaude/
├── main.py              # loop de input/output
├── config.py            # URLs, modelo, limiares
├── core/
│   ├── orchestrator.py  # find_tools + montagem do prompt
│   ├── llm.py           # chamada ao Ollama
│   └── cleaner.py       # pós-processamento da resposta
└── tools/
    ├── base.py          # classe abstrata Tool
    ├── weather.py       # WeatherTool + geocoding + decisão de aparelho
    └── location.py      # LocationTool
```

---

> Projeto de aprendizado — feito para entender como LLMs e ferramentas se conectam na prática.
