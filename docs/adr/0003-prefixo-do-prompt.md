# 0003. Manter o prefixo do system prompt estável e a data no sufixo

- Status: aceita
- Data: 2026-12-20
- Nível: software

## Contexto

INC-04: a partir de 12/08 o custo por chamada subiu sem aumento de volume. O `CHANGELOG` registra a data e a hora no início das instruções. O provider cobra prefixo em comum a partir de 1.024 tokens; o timestamp no primeiro caractere zerava `cached_tokens`. O `MANUAL` tem cerca de 1.440 tokens.

## Opções consideradas

1. Remover data e hora do prompt.
2. Manter data e hora no início e aceitar o custo.
3. Colocar o `MANUAL` estável primeiro e a data/hora atuais no final do system prompt.

## Decisão

Opção 3. A feature de 12/08 permanece: toda chamada recebe data e hora atuais. O prefixo estável do manual ultrapassa 1.024 tokens, então a segunda chamada seguida reaproveita o cache de prompt.

## Consequências

Chamadas `answer` seguidas passam a registrar `cached_tokens >= 1024`. O suporte ainda vê data e hora no trace em `development`.

## Evidência

Item `inc04-prefixo-cached-tokens`. INC-04. Em `development`, o span da chamada ao modelo mostra a data e a hora nas mensagens.
