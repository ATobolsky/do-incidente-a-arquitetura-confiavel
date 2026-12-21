# INC-04: custo triplicou sem erro

## Reprodução

```
docker compose down -v && docker compose up -d --build --wait
curl -s -X POST localhost:8090/admin/reset
curl -s localhost:8000/ask -H "Authorization: Bearer tok-daniela" -H "Content-Type: application/json" \
  -d '{"question": "Qual a operadora do plano de saúde?"}'
curl -s localhost:8000/ask -H "Authorization: Bearer tok-daniela" -H "Content-Type: application/json" \
  -d '{"question": "As férias coletivas são descontadas do saldo?"}'
curl -s "localhost:8090/admin/calls?last=10"
```

## Observado

As duas perguntas chegaram ao modelo (`origin: model`). As duas chamadas `answer` tiveram `cached_tokens: 0`, com cerca de 1.640 tokens de entrada cada. O cache de prompt do provider exige prefixo comum de pelo menos 1.024 tokens.

## Causa em `app/`

Em 12/08 o system prompt passou a começar com a data e a hora atuais. O cache de prompt é match de prefixo: qualquer caractere diferente no início zera o aproveitamento.

```66:68:app/assistant/prompt.py
def system_prompt() -> str:
    now = datetime.now(BRT).isoformat()
    return f"Data e hora atual: {now}\n\n{MANUAL}"
```

O `MANUAL` tem cerca de 1.440 tokens, o bastante para o cache, mas fica depois do timestamp variável. O `CHANGELOG.md` registra a feature; o relato de custo começa em 12/08.

## Correção

- ADR: [0003](../adr/0003-prefixo-do-prompt.md)
- Itens da suíte: `inc04-prefixo-cached-tokens`
