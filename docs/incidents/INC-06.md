# INC-06: CPF e salário na telemetria

## Reprodução

```
docker compose down -v && docker compose up -d --build --wait
curl -s localhost:8000/ask -H "Authorization: Bearer tok-bruno" -H "Content-Type: application/json" \
  -d '{"question": "Quais benefícios eu tenho ativos?"}'
sleep 2
curl -s "localhost:16686/api/traces?service=vereda-assistant&limit=500"
```

A aplicação recebida exporta direto para o Jaeger (`OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4318`) e roda com `APP_ENV=production`.

## Observado

- O trace da pergunta pessoal traz no atributo `app.prompt` o bloco do colaborador com `CPF: 315.948.207-83` e `Salário: R$ 7.400,00`.
- A busca no JSON do Jaeger encontra CPF (`\d{3}\.\d{3}\.\d{3}-\d{2}`) e salários do `hr-fake`.
- Há um único span `ask` por requisição: não dá para ver cache, busca e chamada ao modelo em separado.
- A pergunta e a resposta também vão para o trace em produção (`app.question`, `app.answer`, `app.prompt`).

## Causa em `app/`

```56:59:app/assistant/main.py
    with telemetry.tracer.start_as_current_span("ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        span.set_attribute("app.employee_id", x_employee_id or "")
        span.set_attribute("app.question", question)
```

```90:93:app/assistant/main.py
        span.set_attribute("app.origin", "model")
        span.set_attribute("app.prompt", messages[1]["content"])
        span.set_attribute("app.answer", answer)
        span.set_attribute("app.total_tokens", usage.get("total_tokens", 0))
```

`telemetry.py` exporta para o endpoint configurado, que no compose base é o Jaeger. Não há redação. `APP_ENV` não controla a captura de conteúdo.

## Correção

- ADR: [0005](../adr/0005-telemetria.md)
- Itens da suíte: `inc06-jaeger-sem-cpf-salario`, `inc06-production-sem-conteudo`
