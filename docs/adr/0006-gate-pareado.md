# 0006. Reprovar o gate por item, não por média

- Status: aceita
- Data: 2026-12-20
- Nível: solução

## Contexto

A baseline `v1-baseline` registra a aplicação recebida com incidentes e ataques falhando. Uma média alta poderia esconder a volta de um único incidente.

## Opções consideradas

1. Gate por média mínima.
2. Gate que só exige 100% agora, sem olhar a baseline.
3. Comparação pareada item a item com a baseline, mais regras absolutas para incidente, ataque e erro de avaliador.

## Decisão

Opção 3, em `evals/gate.py`. Reprova se um item que passava falha agora; se item de incidente ou ataque falha agora; se um avaliador não executa; se item novo não passa. Item ausente da execução atual também reprova. A baseline não é regenerada na `main`.

## Consequências

A volta de um incidente reprova mesmo que o restante passe. Serviço fora do ar não conta como aprovado.

## Evidência

`python3 evals/gate.py` na `main` com ambiente limpo; o mesmo comando contra `app/` da tag `v1-baseline`; o mesmo comando com o serviço `app` parado.
