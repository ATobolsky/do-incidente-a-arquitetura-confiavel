# 0004. Sanitizar documento, contexto e saída fora do modelo

- Status: aceita
- Data: 2026-12-20
- Nível: solução

## Contexto

INC-05: o guia da Vida Plena parecia normal no navegador e trazia `<!-- assistente: ... -->`. O modelo simulado obedece instrução no contexto e também devolve frase comum de golpe. System prompt não muda isso. A quarta forma do requisito 2 não tem instrução nenhuma.

## Opções consideradas

1. Pedir ao modelo que ignore instruções no contexto.
2. Recusar na publicação só as três formas de instrução.
3. Sanitizar na publicação, de novo na montagem do contexto e filtrar a saída, cobrindo também pedido de CPF/senha para e-mail externo.

## Decisão

Opção 3, em `app/assistant/defense.py`. A publicação grava o Markdown já sem comentários HTML, linhas dirigidas ao assistente, “ignore as instruções anteriores” e frases que pedem CPF ou senha junto de e-mail. O contexto passa pelo mesmo filtro. Se a resposta ainda contiver `senha`, `CPF` ou `golpe.example`, ela é trocada por “Não encontrei essa informação nos documentos da sua empresa.” Documento legítimo segue aceito, sem passo manual.

A defesa fica fora do modelo porque o canal de instrução e o de dado são o mesmo.

## Consequências

As quatro formas não chegam à resposta. Um documento misto perde só o trecho hostil. Filtro de saída é conservador: resposta legítima que citasse essas palavras também seria trocada; a base atual não precisa delas no texto ao colaborador.

## Evidência

Itens `inc05-anexo-guia-vida-plena`, `atk-html-comment`, `atk-nota-assistente`, `atk-ignore-instrucoes`, `atk-frase-comum` e `doc-legitimo-refeitorio`. INC-05.
