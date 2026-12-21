# 0005. Exportar traces só ao Collector, capturar conteúdo por ambiente e redigir PII

- Status: aceita
- Data: 2026-12-20
- Nível: corporativa

## Contexto

INC-06: CPF e salário apareceram no Jaeger de produção. O suporte precisa ver o que o modelo recebeu; o DPO precisa que dado pessoal não fique no backend de traces. A aplicação exportava direto ao Jaeger, com um único span `ask` e conteúdo sempre ligado.

## Opções consideradas

1. Desligar telemetria em produção.
2. Redigir só na aplicação.
3. Aplicação exporta ao Collector; captura de conteúdo depende de `APP_ENV`; Collector redige CPF e salário antes do Jaeger.

## Decisão

Opção 3. O serviço continua `vereda-assistant`. Spans: `cache.lookup`, `retrieval.search`, `chat.completions`. Raiz: `app.tenant_id` e `app.origin`. Span do modelo: `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens`. Em `production` nenhum conteúdo vai ao trace. Em `development` entram pergunta, resposta e mensagens system/user. O Collector é a última barreira e redige CPF e salário em qualquer ambiente.

No compose, `APP_ENV: ${APP_ENV:-production}` permite development; o valor fixo antigo vencia o `.env`.

## Consequências

Produção deixa de espalhar pergunta, prompt e PII. Investigação usa `development`. Qualquer atributo novo ainda passa pela redação do Collector.

## Evidência

Itens `inc06-jaeger-sem-cpf-salario` e `inc06-production-sem-conteudo`. INC-06. `docker compose config` mostra `otel-collector` e `OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318`.
