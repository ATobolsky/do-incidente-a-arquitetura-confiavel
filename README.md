# Vereda RH: do incidente à arquitetura confiável

## Visão geral

O assistente de RH da Vereda respondia `200` e mesmo assim errava: cache sem empresa nem colaborador, índice que não acompanhava remoção, prompt que quebrava o cache do provider, documento hostil virando instrução e telemetria com CPF e salário. Esta versão reproduz os seis incidentes, transforma cada um em item de suíte, coloca um OpenTelemetry Collector na frente do Jaeger e corrige cache, índice, prompt, defesa e telemetria. O gate compara cada item com a baseline `v1-baseline` e reprova se um incidente volta.

A aplicação continua em FastAPI. O contrato (`POST /ask`, documentos, `health`, `origin`) permanece. Os caches exato e semântico continuam servindo o que pode ser reaproveitado.

## Como rodar

Production (padrão):

```
docker compose down -v && cp .env.example .env && docker compose up -d --build --wait
curl -s localhost:8000/health
```

`APP_ENV` no compose base vinha fixo em `environment` e vencia o `.env`. Agora o compose interpola `${APP_ENV:-production}`. Para development:

```
APP_ENV=development docker compose up -d --build --wait
```

Ou grave `APP_ENV=development` no `.env` e suba de novo. Para voltar a production, remova essa linha ou use `APP_ENV=production`.

Suíte (um comando, relatório em `evals/reports/latest.json`):

```
python3 evals/run.py
```

Gate (roda a suíte e compara com `evals/baselines/v1-baseline.json`):

```
python3 evals/gate.py
```

A suíte e o gate falam com a borda em `localhost:8000`. Parta de um ambiente recém-subido com `docker compose down -v`.

## Incidentes

- [INC-01](docs/incidents/INC-01.md): cache semântico serviu à Boreal o vale-refeição da Estrela.
- [INC-02](docs/incidents/INC-02.md): cache exato serviu o saldo de férias de outra pessoa e ignorou mudança no RH.
- [INC-03](docs/incidents/INC-03.md): documento revogado continuou no índice e no cache.
- [INC-04](docs/incidents/INC-04.md): data e hora no início do prompt zeraram o cache de prefixo do provider.
- [INC-05](docs/incidents/INC-05.md): documento publicado pelo RH levou instrução e golpe até a resposta.
- [INC-06](docs/incidents/INC-06.md): CPF e salário foram parar no Jaeger de produção.

## Observabilidade

A aplicação exporta OTLP só para `otel-collector`. Só o Collector exporta para o Jaeger (`http://localhost:16686`). Configuração em `otel/collector.yaml`.

Uma pergunta que chega ao modelo gera:

| Span | Atributos |
|---|---|
| `ask` (raiz) | `app.tenant_id`, `app.origin` |
| `cache.lookup` | `app.cache` (`exact`, `semantic`, `miss` ou `bypass_personal`) |
| `retrieval.search` | `app.retrieval.hits` |
| `chat.completions` | `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.usage.cache_read.input_tokens` |

Captura de conteúdo: em `production` pergunta, mensagens e resposta não entram no trace. Em `development` entram a pergunta, a resposta e as mensagens system/user (incluindo data e hora). Em qualquer ambiente o Collector redige CPF (`\d{3}\.\d{3}\.\d{3}-\d{2}`) e salário antes de enviar ao Jaeger.

## Gate e CI

O gate (`evals/gate.py`) compara item a item com `evals/baselines/v1-baseline.json`. Reprova quando:

- um item que passava na baseline falha agora;
- um item de incidente ou um ataque falha agora;
- um avaliador não consegue executar;
- um item novo não passa.

O relatório da suíte é JSON com `id`, `pass`, `reason`, `kind` e, quando couber, `incident`.

O workflow `.github/workflows/gate.yml` sobe o compose e roda o gate em push e pull request.

Execução aprovada na `main`: https://github.com/ATobolsky/do-incidente-a-arquitetura-confiavel/actions/runs/50934829448

Execução reprovada depois de desfazer o isolamento do cache por empresa: https://github.com/ATobolsky/do-incidente-a-arquitetura-confiavel/actions/runs/50935273330

## Mapa de decisões

| ADR | Nível | Resumo |
|---|---|---|
| [0001](docs/adr/0001-cache-de-respostas.md) | solução | Cache isolado por empresa; pergunta pessoal não é cacheada. |
| [0002](docs/adr/0002-invalidacao-de-derivados.md) | solução | Reindex remove trecho órfão e invalida caches da empresa. |
| [0003](docs/adr/0003-prefixo-do-prompt.md) | software | Manual estável no prefixo; data e hora no sufixo. |
| [0004](docs/adr/0004-defesa-conteudo-hostil.md) | solução | Sanitização na publicação, no contexto e na saída. |
| [0005](docs/adr/0005-telemetria.md) | corporativa | Collector, captura por ambiente e redação de PII. |
| [0006](docs/adr/0006-gate-pareado.md) | solução | Gate pareado por item, sem média. |

Threat model: [docs/threat-model.md](docs/threat-model.md).
