# Módulo de Gestão Financeira

## Visão Geral

O módulo de gestão financeira fornece uma API completa para rastrear, gerenciar e analisar movimentos financeiros da parceria Levan-Thales.

## Estrutura de Dados

### Tipos de Movimento (MovementType)

1. **APORTE** - Contribuição de capital (entrada de dinheiro)
2. **PAGAMENTO_LEVAN** - Pagamento realizado pela empresa Levan
3. **PAGAMENTO_CLIENTE** - Pagamento realizado para o cliente

### Responsáveis (Responsible)

- **THALES** - Responsável pela transação é Thales
- **EMPRESA** - Responsável pela transação é a Empresa (Levan)

## Endpoints da API

### 1. Criar um Movimento Financeiro

```
POST /api/v1/financial/movements
```

**Request Body:**
```json
{
  "date": "2025-06-27T00:00:00",
  "asset": "CAMPO GRANDE",
  "movement_type": "aporte",
  "description": "Aporte inicial",
  "responsible": "thales",
  "value": 1000.00,
  "notes": "Nota opcional"
}
```

**Response:**
```json
{
  "id": "uuid",
  "date": "2025-06-27T00:00:00",
  "asset": "CAMPO GRANDE",
  "movement_type": "aporte",
  "description": "Aporte inicial",
  "responsible": "thales",
  "value": 1000.00,
  "balance": 1000.00,
  "notes": "Nota opcional",
  "created_at": "2025-06-27T10:30:00",
  "updated_at": "2025-06-27T10:30:00"
}
```

### 2. Listar Movimentos com Filtros

```
GET /api/v1/financial/movements?skip=0&limit=10&asset=CAMPO GRANDE&responsible=thales&movement_type=aporte&start_date=2025-01-01&end_date=2025-12-31
```

**Query Parameters:**
- `skip` (int): Número de registros a pular (padrão: 0)
- `limit` (int): Número de registros a retornar (padrão: 10, máximo: 100)
- `asset` (string, opcional): Filtrar por ativo/propriedade
- `responsible` (enum, opcional): Filtrar por responsável (thales/empresa)
- `movement_type` (enum, opcional): Filtrar por tipo (aporte/pagamento_cliente/pagamento_levan)
- `start_date` (datetime, opcional): Data inicial
- `end_date` (datetime, opcional): Data final

**Response:**
```json
{
  "data": [...],
  "total": 100,
  "page": 1,
  "per_page": 10
}
```

### 3. Obter um Movimento Específico

```
GET /api/v1/financial/movements/{movement_id}
```

### 4. Atualizar um Movimento

```
PUT /api/v1/financial/movements/{movement_id}
```

**Request Body:** (todos os campos são opcionais)
```json
{
  "date": "2025-06-27T00:00:00",
  "asset": "DOURADOS",
  "movement_type": "pagamento_levan",
  "description": "Pagamento atualizado",
  "responsible": "empresa",
  "value": 1500.00,
  "notes": "Nota atualizada"
}
```

### 5. Deletar um Movimento

```
DELETE /api/v1/financial/movements/{movement_id}
```

### 6. Obter Resumo Financeiro

```
GET /api/v1/financial/summary
```

**Response:**
```json
{
  "total_aporte": 100000.00,
  "total_pagamento_cliente": 50000.00,
  "total_pagamento_levan": 75000.00,
  "current_balance": -25000.00,
  "movements_count": 132
}
```

### 7. Obter Saldo por Ativo

```
GET /api/v1/financial/balance-by-asset
```

**Response:**
```json
{
  "CAMPO GRANDE": 5000.00,
  "DOURADOS": -10000.00,
  "DIVINÓPOLIS": 15000.00,
  "ITBA MG TERRENO": 2000.00
}
```

## Scripts de Administração

### Inicializar Banco de Dados

```bash
python scripts/init_db.py
```

Cria todas as tabelas no banco de dados, incluindo a tabela `financial_movements`.

### Importar Dados de um CSV

```bash
python scripts/import_financial_data.py <caminho_para_arquivo.csv>
```

**Formato do CSV esperado:**

```csv
N°,Data,Ativo,Tipo de Movimento,Descrição,Responsável,Valor R$,Saldo LEVAN-THALES
1,06/02/2025,ITBA MG TERRENO,→ PAGAMENTO CLIENTE,Aquisicao,Thales,31392.48,0.00
2,10/02/2025,CAMPO GRANDE,→ PAGAMENTO CLIENTE,Leiloeiro Rocket Home,Thales,1951.22,0.00
```

## Modelos de Dados

### FinancialMovement (SQLAlchemy)

```python
class FinancialMovement(Base):
    id: UUID
    date: DateTime
    asset: String(255)
    movement_type: Enum(MovementType)
    description: String(512)
    responsible: Enum(Responsible)
    value: Float
    balance: Float
    notes: Text (opcional)
    extra_data: JSONB (opcional)
    created_at: DateTime
    updated_at: DateTime
```

## Exemplos de Uso

### Exemplo 1: Criar um aporte

```bash
curl -X POST http://localhost:8000/api/v1/financial/movements \
  -H "Content-Type: application/json" \
  -d '{
    "date": "2025-06-27T00:00:00",
    "asset": "CAMPO GRANDE",
    "movement_type": "aporte",
    "description": "Aporte inicial",
    "responsible": "thales",
    "value": 5000.00
  }'
```

### Exemplo 2: Listar movimentos de um ativo

```bash
curl "http://localhost:8000/api/v1/financial/movements?asset=CAMPO%20GRANDE&limit=20"
```

### Exemplo 3: Obter resumo financeiro

```bash
curl http://localhost:8000/api/v1/financial/summary
```

## Regras de Negócio

1. **Cálculo de Saldo**: O saldo é calculado automaticamente baseado nos movimentos anteriores
   - APORTE: adiciona ao saldo
   - PAGAMENTO_LEVAN: subtrai do saldo
   - PAGAMENTO_CLIENTE: não afeta o saldo (é apenas rastreamento)

2. **Ordem Cronológica**: Os movimentos são sempre armazenados na ordem cronológica correta

3. **Identificação de Ativo**: Cada movimento está associado a um ativo/propriedade (CAMPO GRANDE, DOURADOS, etc)

4. **Rastreabilidade**: Todos os movimentos incluem timestamps de criação e atualização

## Melhorias Futuras

- [ ] Relatórios por período
- [ ] Gráficos de fluxo de caixa
- [ ] Alertas de saldo baixo
- [ ] Exportação de dados em Excel
- [ ] Conciliação automática com extratos bancários
- [ ] Múltiplas contas/carteiras
