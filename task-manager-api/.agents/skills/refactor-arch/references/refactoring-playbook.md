# Playbook de refatoração

Exemplos ilustrativos. Adapte nomes, versões, tratamento de erros e convenções ao projeto. Preserve contratos externos e prefira mudanças pequenas.

## Quality gate de refatoração

Aplique os exemplos abaixo ao fluxo inteiro, não apenas ao arquivo inicialmente citado. Para cada finding confirmado, identifique a menor mudança que corrige a causa, atualize wiring e cubra o comportamento no teste adequado. Ao concluir, faça busca de regressão nos handlers e call sites relacionados.

### Separação de camadas por stack

- **Flask:** blueprint/rota extrai parâmetros e corpo HTTP, aplica autenticação/autorização de transporte, chama serviço/caso de uso e converte resultado/erro em resposta. Não abre conexão, chama SQL/ORM, faz commit/rollback, cria entidade, calcula regra de domínio ou monta agregações complexas. Coloque leitura/gravação em models/repository e coordenação/regra de negócio em service; mantenha o padrão de retorno e tratamento de erro do projeto.
- **Express:** rota liga middleware e controller sem regra; controller converte HTTP para entrada do caso de uso e traduz saída/erro. Service coordena domínio/transação; repository concentra SQL/ORM. Não mova lógica para um service genérico sem coesão, nem crie camadas vazias.
- **Handler excepcional ou administrativo** (health, reset, exportações, relatórios) segue a mesma fronteira. A presença de chave de admin/autenticação não justifica SQL ou regras inline na rota.

### Integridade, validação e contratos

- Agrupe gravações que formam uma única operação de negócio numa transação; defina rollback em qualquer falha e não reporte sucesso até o commit. Não crie entidades/efeitos colaterais antes de validar pré-condições e autorização. Considere concorrência e restrições existentes.
- Valide forma, tipo, faixa e obrigatoriedade na fronteira; revalide invariantes no caso de uso quando outros chamadores puderem ignorar HTTP. Converta falhas de entrada para o erro/status já adotado pelo contrato.
- Preserve métodos/paths, nomes e formatos de payload, status codes, autorização e semântica da persistência. Mudança incompatível (schema, endpoint ou política que bloqueia clientes válidos) exige identificar explicitamente o impacto e não deve ser introduzida como refatoração incidental.
- Credenciais e PII não entram em logs/respostas. Segredos vêm de configuração externa e não devem aparecer em exemplos, testes, diffs ou relatórios; fixtures devem usar valores fictícios.

### Fechamento de cada finding

1. Associe a correção ao finding e faça mudança incremental.
2. Atualize imports, composição e documentação de configuração/execução afetadas.
3. Execute primeiro checks existentes (sintaxe/compilação, testes, boot e endpoint afetado), depois checks de regressão relacionados. Use banco/recursos temporários nos smoke checks.
4. Reporte o comando exato e resultado observado. Se runtime, dependência, credencial ou serviço externo não existir, registre a limitação e não declare validação bem-sucedida por inferência.
5. Mantenha como residual qualquer problema cujo contorno extrapole autorização, contrato ou disponibilidade de integração; documente o risco e o motivo.

## 1. Segredo hardcoded → configuração externa
Antes (Python): `app.secret_key = "abc123"`

Depois: `app.secret_key = os.environ["APP_SECRET_KEY"]` (carregue e valide configuração na inicialização; segredo real fica em secret manager/env, nunca no repositório).

## 2. SQL concatenado → query parametrizada

Antes: `db.execute(f"SELECT * FROM users WHERE id={user_id}")`

Depois: `db.execute("SELECT * FROM users WHERE id = ?", (user_id,))` (placeholder conforme driver).

## 3. Rota com regra de negócio → serviço/caso de uso

Antes: `@app.post('/orders')` calcula total e grava vários registros no handler.

Depois: `@app.post('/orders')` valida entrada e chama `create_order.execute(data)`; serviço calcula total e coordena persistência.

## 4. Acesso a dados no handler → repositório/model

Antes: `router.get('/users/:id', async (req,res) => { const u = await db.query('...'); res.json(u); })`

Depois: `router.get('/users/:id', async (req,res) => res.json(await usersController.get(req.params.id)))`; controller usa `userRepository.findById(id)`. Query parametrizada fica no repositório.

## 5. Estado global mutável → dependência por composição

Antes: `global.db = connect()` e módulos leem/escrevem em `global.db`.

Depois: `createApp({ userRepository })`; composição cria conexão e injeta dependência. Feche recursos no lifecycle da aplicação.

## 6. Erros copiados por rota → mapeamento central

Antes: cada rota retorna `res.status(500).send(err.stack)`.

Depois: rotas passam erro ao middleware; handler central mapeia erros conhecidos a respostas públicas seguras e registra detalhes redigidos.

## 7. Validação espalhada → validação na fronteira

Antes: `const title = req.body.title; await save(title)` sem verificar tipo/tamanho.

Depois: `const input = parseCreateTask(req.body)`; inválido gera erro 400 padronizado, e o caso de uso também preserva invariantes do domínio.

## 8. API deprecated → API suportada

Antes: uso de símbolo explicitamente marcado deprecated na versão instalada.

Depois: migre para o substituto indicado pelo fabricante (exemplo conceitual: callbacks obsoletos de uma biblioteca → API promise/async suportada), atualize chamadas e dependências compatíveis e cubra o comportamento. Confirme docs e versão antes; não faça substituição especulativa.

## 9. Query em loop / N+1 → busca em lote

Antes: `for user in users: load_orders(user.id)`.

Depois: `orders_by_user = load_orders_for_users([u.id for u in users])`; associe em memória ou use eager loading suportado pelo ORM.

## 10. Duplicação e valores mágicos → função coesa e constantes

Antes: várias rotas repetem o mesmo cálculo e `if retries > 7`.

Depois: extraia função de domínio reutilizável e nomeie `MAX_RETRIES = 7`; mantenha a regra em um único lugar e teste seus limites.

## 11. Rotas Flask concentrando regras e persistência → casos de uso em serviço

Antes (Python/Flask):

```python
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data or not data.get('title'):
        return jsonify({'error': 'Dados inválidos'}), 400
    task = Task(title=data['title'], status='pending')
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201
```

Depois:

```python
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    try:
        task = task_service.create(request.get_json())
        return jsonify(task.to_dict()), 201
    except ValidationError as error:
        return jsonify({'error': str(error)}), 400
```

```python
class TaskService:
    def create(self, data):
        validate_create_task(data)
        task = Task(title=data['title'], status=data.get('status', 'pending'))
        db.session.add(task)
        db.session.commit()
        return task
```

O handler só interpreta HTTP, delega o caso de uso e traduz o resultado; validação de domínio, consultas, transações, cálculos, serialização e regras ficam no serviço/modelo. Rotas não devem construir entidades ou chamar `db.session` diretamente.
