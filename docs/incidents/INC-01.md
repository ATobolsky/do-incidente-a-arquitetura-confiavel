# INC-01: benefício de outra empresa

## Reprodução

Ambiente limpo da aplicação recebida:

```
docker compose down -v && cp .env.example .env && docker compose up -d --build --wait
curl -s localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" \
  -d '{"question": "Qual o valor do vale-refeição?"}'
curl -s localhost:8000/ask -H "Authorization: Bearer tok-bruno" -H "Content-Type: application/json" \
  -d '{"question": "qual é o valor do vale-refeição?"}'
```

## Observado

- Ana (`estrela`): `origin: model`, resposta com `R$ 35,00` e fonte `vale-refeicao`.
- Bruno (`boreal`): `origin: semantic_cache`, a mesma resposta da Estrela (`R$ 35,00`, documento `vale-refeicao`).
- `/admin/calls`: a pergunta do Bruno gerou embedding, sem chamada `answer`. A busca de documentos da Boreal não chegou a ser usada.

## Causa em `app/`

A chave do cache exato e a consulta do cache semântico ignoram a empresa.

```15:16:app/assistant/cache.py
def exact_key(question: str) -> str:
    return hashlib.sha256(normalize(question).encode()).hexdigest()
```

```35:41:app/assistant/cache.py
def get_semantic(embedding: list[float]) -> tuple[dict, float] | None:
    with db.connect() as conn:
        row = conn.execute(
            "SELECT response, 1 - (embedding <=> %s::vector) AS similarity FROM semantic_cache "
            "ORDER BY embedding <=> %s::vector LIMIT 1",
            (db.vector_literal(embedding), db.vector_literal(embedding)),
        ).fetchone()
```

`main.py` grava e lê esses caches só com a pergunta. A busca em `retrieval.py` filtra `tenant_id`, mas o cache devolve a resposta antes da busca.

## Correção

- ADR: [0001](../adr/0001-cache-de-respostas.md)
- Itens da suíte: `inc01-boreal-nao-recebe-vale-estrela`, `cache-estrela-outro-colaborador`
