# GenAI API Gateway

**Pilar:** Protocolos, Interoperabilidade & APIs  
**Status:** Mes 2 - PoC estrategica

Gateway reverso para LLMs com rate limiting, fallback de provedores, cache semantico e controle de custos.

## Problema

Times que consomem LLMs precisam de uma camada central para politicas, custos, resiliencia e observabilidade.

## MVP

- Endpoint compativel com chat
- Roteamento por politica
- Fallback entre provedores
- Rate limiting
- Contabilizacao de tokens/custo

## Arquitetura

- `rate_limiter.py`: token bucket real (algoritmo padrao, nao um contador que zera por timer), com clock injetavel para testes deterministicos.
- `cache.py`: cache semantico por similaridade de Jaccard sobre tokens - sem depender de um modelo de embedding.
- `providers.py`: dois provedores locais deterministicos (sem rede) para exercitar fallback sem precisar de chave de API.
- `cost.py`: contagem de tokens + tabela de preco por provedor.
- `gateway.py`: orquestra cache -> rate limit -> provider primario -> fallback -> custo.
- `api.py`: FastAPI (`POST /complete`).

## Diagrama

```mermaid
flowchart LR
    A0[POST /complete] --> A1{Cache hit?}
    A1 -->|sim| A5[Resposta, custo 0]
    A1 -->|nao| A2[Rate limiter: token bucket]
    A2 --> A3[Provider primario]
    A3 -->|ProviderError| A4[Provider fallback]
    A3 --> A6[Custo estimado + grava no cache]
    A4 --> A6
```

## Stack

- Python
- FastAPI + uvicorn
- unittest

## Como executar

Providers sao locais e deterministicos de proposito (sem chave de API): o
que este projeto demonstra e a camada de gateway em volta deles - rate
limit, fallback, cache, custo - nao a qualidade de um provedor real.
Trocar `providers.py` por chamadas HTTP reais nao muda `gateway.py`.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m genai_api_gateway   # sobe a API em http://localhost:8001
python -m unittest discover -s tests
```

```bash
curl -s localhost:8001/complete -H 'content-type: application/json' \
  -d '{"prompt": "summarize invoice risk"}'
```

## Testes

- `test_rate_limiter.py`: token bucket com clock falso (sem `sleep` real).
- `test_cache.py`: hit exato, hit por paráfrase acima do threshold, miss.
- `test_cost.py`: custo escala com tokens e varia por provedor.
- `test_gateway.py`: cache hit no 2º call identico, fallback em prompt com "outage", rate limit estourando, cache hit ignora o rate limiter.
- `test_api.py`: `/complete` via `TestClient` fim a fim.

## Riscos e decisoes

- Fallback pode alterar qualidade da resposta - por isso o `provider` usado sempre volta na resposta.
- Cache por Jaccard e mais grosseiro que embeddings reais, mas nao exige modelo nem chave; trocar `_similarity` por embeddings e um ponto de extensao isolado.
- Rate limiting usa um clock injetavel para os testes serem deterministicos e rapidos (sem `sleep`).

## Proximos passos

- Trocar `providers.py` por chamadas HTTP reais a provedores (com timeout e retry).
- Persistir custo/cache fora do processo (hoje e tudo em memoria).
- Adicionar autenticacao/API key por cliente do gateway.
