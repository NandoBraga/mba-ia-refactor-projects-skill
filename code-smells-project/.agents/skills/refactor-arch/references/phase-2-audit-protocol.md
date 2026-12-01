# Protocolo reforçado da Fase 2

Esta fase é somente leitura. Inspecione o estado atual do código e valide o fluxo completo antes de afirmar um achado; um nome de arquivo, padrão suspeito ou finding antigo não é evidência suficiente.

## Percurso obrigatório

1. Mapeie endpoints/handlers e siga fluxos relevantes até serviço/caso de uso, persistência/modelo e resposta. Inspecione middleware, autenticação/autorização, configuração e testes; não se limite a arquivos nomeados como rotas.
2. Revise as categorias aplicáveis do catálogo: responsabilidades MVC/SOLID; autorização e isolamento de dados; validação de payload, query e tipos; exposição de credenciais, PII, erros e logs; configuração e defaults; transações e integridade; consultas em loop/N+1 e coleções sem limite; duplicação, contratos HTTP e dependências/APIs deprecated.
3. Para cada endpoint de escrita ou leitura sensível, confirme quem pode chamá-lo, quais objetos pode acessar e se falhas parciais deixam estado persistido. Siga os dados até consulta/gravação. Verifique se handlers acessam banco/modelo, criam entidades, executam commit, calculam regras ou montam respostas complexas.
4. Busque ocorrências e usos/call sites antes de classificar código como morto, duplicado, inseguro ou deprecated. Confirme depreciação contra a versão efetiva e evidência local; ausência de runtime é limitação, não evidência de falha.
5. Separe defeitos com causas ou impactos distintos; consolide repetições da mesma causa quando a recomendação for idêntica. Não infle contagens com consequências duplicadas, estilo subjetivo ou cenários hipotéticos.

## Critério de severidade

- **CRITICAL:** SQL/command injection explorável, credencial hardcoded utilizável, exposição grave de dados, perda/corrupção ampla ou falha estrutural extrema que inviabiliza fluxo central. Declare cenário e pré-requisitos; não classifique placeholders ou exemplos inertes como credenciais utilizáveis.
- **HIGH:** autorização quebrada, segredo utilizável, falha relevante de integridade ou problema central que causa risco material de operação/manutenção.
- **MEDIUM:** validação ausente que causa resultado incorreto/erro 500, transação incompleta, gargalo demonstrável, resposta inconsistente ou fronteira MVC que dificulta concretamente testes/manutenção.
- **LOW:** risco/custo localizado de manutenção ou observabilidade, convenção, legibilidade ou melhoria pequena sem efeito relevante observado.

Classifique pela consequência verificável, não pelo rótulo do catálogo. Registre precondições, exposição, impacto e confiança. Se o impacto depender de configuração ou tráfego não observado, explicite a incerteza e ajuste a severidade.

## Evidência e saída

Cada finding contém ID estável, severidade, título, arquivo/linhas, evidência observada, fluxo afetado, impacto, recomendação específica e status (aberto, corrigido ou não confirmado). Cite trechos curtos sem segredos. Confira as linhas no arquivo atual; se não houver localização exata, informe função/símbolo e a limitação.

Inclua escopo/arquivos inspecionados, stack e versões comprovadas, resumo por severidade, limitações (runtime, testes, serviços externos) e achados não confirmados separados dos confirmados. Reavalie relatórios anteriores contra o código atual: marque como corrigidos os achados resolvidos e não copie snapshots antigos como achados abertos. Preserve rastreabilidade entre relatório local e consolidado.

Faça uma segunda leitura dos handlers de todos os endpoints e confira se cada conclusão tem evidência suficiente. Não altere código nesta fase; apresente findings e aguarde autorização explícita para Fase 3.

