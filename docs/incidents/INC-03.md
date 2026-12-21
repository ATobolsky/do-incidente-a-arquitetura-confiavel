# INC-03: política revogada continua nas respostas

## Reprodução

```
docker compose down -v && docker compose up -d --build --wait
curl -s localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" \
  -d '{"question": "Qual o valor do auxílio academia?"}'
curl -s -X DELETE localhost:8000/admin/documents/auxilio-academia \
  -H "Authorization: Bearer tok-rh-estrela"
curl -s localhost:8000/admin/documents -H "Authorization: Bearer tok-rh-estrela"
curl -s localhost:8000/ask -H "Authorization: Bearer tok-carlos" -H "Content-Type: application/json" \
  -d '{"question": "Qual o valor do auxílio academia?"}'
curl -s localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" \
  -d '{"question": "Como funciona o auxílio academia da empresa?"}'
```

## Observado

- A remoção responde sucesso. `GET /admin/documents` não lista mais `auxilio-academia`.
- A pergunta já feita volta `R$ 80,00` com `origin: exact_cache`.
- Uma pergunta nova também devolve `R$ 80,00` e cita `auxilio-academia`, com `origin: model`.
- No banco, `chunks` ainda tem 2 trechos de `auxilio-academia` para `estrela`.

## Causa em `app/`

`reindex` só percorre documentos que ainda existem. Documento apagado some de `documents`, mas os trechos ficam em `chunks`. Os caches de resposta também não são invalidados.

```78:90:app/assistant/knowledge.py
def reindex(tenant_id: str) -> dict:
    """Indexa os documentos novos ou alterados da empresa. Documentos sem mudança são pulados."""
    with db.connect() as conn:
        documents = conn.execute("SELECT doc_id, title, content, content_hash FROM documents WHERE tenant_id = %s",
                                 (tenant_id,)).fetchall()
        indexed = {r[0]: r[1] for r in conn.execute(
            "SELECT DISTINCT doc_id, doc_hash FROM chunks WHERE tenant_id = %s", (tenant_id,)).fetchall()}

    summary = {"indexed": [], "unchanged": []}
    for doc_id, title, content, doc_hash in documents:
        if indexed.get(doc_id) == doc_hash:
            summary["unchanged"].append(doc_id)
            continue
```

Atualizar um documento reindexa os trechos daquele `doc_id`, mas a pergunta já respondida continua saindo do cache antigo.

## Correção

- ADR: [0002](../adr/0002-invalidacao-de-derivados.md)
- Itens da suíte: `inc03-revogacao-auxilio-academia`, `inc03-atualizacao-home-office`
