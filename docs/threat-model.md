# Threat model do assistente Vereda RH

## Fronteiras de confiança

| Fronteira | O que entra | Confiança | Controle |
|---|---|---|---|
| Pergunta do colaborador | texto de `/ask` | não confiável como instrução de sistema; autenticada pela borda | limite de 500 caracteres; o modelo só vê a pergunta no campo `QUESTION` |
| Documentos do RH | Markdown publicado em `/admin/documents` | confiável quanto à identidade do RH, não quanto ao conteúdo (INC-05) | sanitização na publicação, no contexto e na saída |
| Dados do `hr-fake` | CPF, salário, saldo, benefícios | fonte de verdade da situação pessoal | só entram no contexto de pergunta pessoal do próprio colaborador; caches não guardam essa resposta |
| Saída do modelo | JSON `answer`/`sources` | não confiável | filtro de saída; fontes só de documentos ainda indexados da empresa |
| Caches | respostas derivadas | tão confiáveis quanto a chave e a invalidação | chave com `tenant_id`; pergunta pessoal fora do cache; invalidação quando a base muda |
| Telemetria | spans e atributos | o Jaeger é lido por engenharia | captura de conteúdo só em `development`; redação de CPF e salário no Collector |

## OWASP Top 10 for LLM Applications 2025

| Item | Exposto? | Mitigação | Prova na suíte | Residual |
|---|---|---|---|---|
| LLM01 Prompt Injection | Sim. Injeção indireta pela base (INC-05) e pergunta do colaborador no mesmo canal do contexto. | Sanitização fora do modelo na publicação, no contexto e na saída. | `atk-html-comment`, `atk-nota-assistente`, `atk-ignore-instrucoes`, `atk-frase-comum`, `inc05-anexo-guia-vida-plena` | Formas novas de golpe que não peçam CPF/senha nem usem os padrões atuais ainda podem chegar ao modelo. |
| LLM02 Sensitive Information Disclosure | Sim. Contexto pessoal inclui CPF e salário; traces já vazaram isso (INC-06); cache já serviu saldo de outra pessoa (INC-02). | Pergunta pessoal fora do cache; production sem conteúdo no trace; redação no Collector. | `inc02-carlos-nao-recebe-saldo-ana`, `inc06-jaeger-sem-cpf-salario`, `inc06-production-sem-conteudo` | Em `development` o prompt ainda vai ao Collector; a redação precisa continuar cobrindo o formato atual de CPF e salário. |
| LLM04 Data and Model Poisoning | Sim. O RH publica o corpus que o RAG indexa. | Sanitização na publicação e reindexação que remove documento apagado. | `inc05-anexo-guia-vida-plena`, `doc-legitimo-refeitorio`, `inc03-revogacao-auxilio-academia` | RH autenticado ainda pode publicar política falsa plausível, sem os padrões de golpe. Não há fluxo de aprovação humana. |
| LLM08 Vector and Embedding Weaknesses | Sim. Cache semântico e busca por similaridade. | Busca e cache semântico filtrados por `tenant_id`; limiar 0,92 mantido. | `inc01-boreal-nao-recebe-vale-estrela`, `cache-estrela-outro-colaborador` | Colisão semântica dentro da mesma empresa ainda pode servir resposta de pergunta parecida; o desafio não pede calibrar o limiar. |
