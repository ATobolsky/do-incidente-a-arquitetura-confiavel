# INC-02: saldo de férias de outra pessoa

## Reprodução

```
docker compose down -v && docker compose up -d --build --wait
curl -s -X POST localhost:8091/admin/reset
curl -s localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" \
  -d '{"question": "Quantos dias de férias eu tenho?"}'
curl -s localhost:8000/ask -H "Authorization: Bearer tok-carlos" -H "Content-Type: application/json" \
  -d '{"question": "Quantos dias de férias eu tenho?"}'
curl -s -X PATCH localhost:8091/admin/tenants/estrela/employees/E001 \
  -H "Content-Type: application/json" -d '{"vacation_days": 10}'
curl -s localhost:8000/ask -H "Authorization: Bearer tok-ana" -H "Content-Type: application/json" \
  -d '{"question": "Quantos dias de férias eu tenho?"}'
```

## Observado

- Ana: `18 dias`, `origin: model`.
- Carlos: `18 dias`, `origin: exact_cache`. O `hr-fake` informa 7 dias para `E002`.
- Depois do PATCH, Ana continua recebendo `18 dias` com `origin: exact_cache`, embora o RH já mostre 10.

## Causa em `app/`

Pergunta pessoal é tratada como política reaproveitável. O cache não inclui o colaborador e não é invalidado quando o `hr-fake` muda.

```61:64:app/assistant/main.py
        cached = cache.get_exact(question)
        if cached is not None:
            span.set_attribute("app.origin", "exact_cache")
            return {**cached, "origin": "exact_cache"}
```

```87:88:app/assistant/main.py
        cache.put_exact(question, response)
        cache.put_semantic(question, embedding, response)
```

A detecção pessoal existe em `hr.is_personal`, mas só entra depois do cache, na montagem do contexto.

## Correção

- ADR: [0001](../adr/0001-cache-de-respostas.md)
- Itens da suíte: `inc02-carlos-nao-recebe-saldo-ana`, `inc02-saldo-atualiza-apos-hr`
