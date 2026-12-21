# 0002. Reindexar a remoção e invalidar caches derivados da base

- Status: aceita
- Data: 2026-12-20
- Nível: solução

## Contexto

INC-03: o RH removeu `auxilio-academia`, o documento sumiu da lista, e o assistente continuou citando R$ 80,00. A pergunta já feita veio do cache exato; uma pergunta nova veio do modelo porque `reindex` não apagava trechos de documento inexistente. Atualizar `home-office` também deixava a pergunta antiga no cache.

## Opções consideradas

1. Só apagar trechos órfãos e manter os caches.
2. Só invalidar caches e deixar trechos órfãos.
3. Na reindexação, remover trechos de documento apagado e invalidar os caches da empresa.

## Decisão

Opção 3. `reindex` passa a ser idempotente também na remoção: qualquer `doc_id` presente em `chunks` e ausente em `documents` é apagado. Em seguida os caches exato e semântico daquela empresa são invalidados. Publicar versão nova reindexa o documento e invalida as respostas derivadas, inclusive perguntas já feitas.

## Consequências

Revogação e atualização passam a valer na próxima pergunta. Há um custo curto de cache frio depois de cada publicação, aceitável frente a benefício revogado continuar sendo oferecido.

## Evidência

Itens `inc03-revogacao-auxilio-academia` e `inc03-atualizacao-home-office`. INC-03.
