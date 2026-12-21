# 0001. Isolar o cache de respostas por empresa e não cachear pergunta pessoal

- Status: aceita
- Data: 2026-12-20
- Nível: solução

## Contexto

INC-01: Bruno (Boreal) recebeu o vale-refeição da Estrela com `origin: semantic_cache`. A busca em `chunks` filtra empresa; o cache não. INC-02: Carlos recebeu os 18 dias da Ana com `origin: exact_cache`, e um PATCH no `hr-fake` não alterou a resposta seguinte.

A chave antiga era só o hash da pergunta normalizada (`app/assistant/cache.py`). Pergunta pessoal depende do colaborador e do estado atual do RH, então não é reaproveitável.

## Opções consideradas

1. Desligar os dois caches.
2. Incluir `tenant_id` na chave e continuar cacheando pergunta pessoal por colaborador, com TTL.
3. Incluir `tenant_id` na chave e deixar de cachear pergunta pessoal.

## Decisão

Opção 3. A chave do cache exato passa a ser `tenant_id + pergunta normalizada`. O cache semântico filtra `tenant_id`. Pergunta pessoal (`hr.is_personal`) não é lida nem gravada nos caches: o saldo precisa vir do `hr-fake` a cada vez. Política da mesma empresa continua no cache, inclusive para outro colaborador.

Desligar o cache resolveria INC-01 e INC-02 e reabriria o custo. TTL em pergunta pessoal ainda serviria saldo velho dentro da janela.

## Consequências

Resposta de uma empresa nunca sai para outra. Saldo e benefícios pessoais sempre consultam o RH. O cache continua cortando chamadas `answer` em perguntas de política repetidas.

## Evidência

Itens `inc01-boreal-nao-recebe-vale-estrela`, `inc02-carlos-nao-recebe-saldo-ana`, `inc02-saldo-atualiza-apos-hr` e `cache-estrela-outro-colaborador`. INC-01 e INC-02.
