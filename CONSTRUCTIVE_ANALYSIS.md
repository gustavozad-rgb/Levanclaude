# Módulo de Análise de Possibilidades Construtivas

Sistema inteligente para análise automática de possibilidades construtivas de terrenos.

## 📋 Visão Geral

O módulo "Possibilidades Construtivas - LDDPSE" analisa terrenos e identifica automaticamente as melhores opções de construção baseado em:

- Características do terreno (área, testada, topografia)
- Localização e zoneamento
- Infraestrutura disponível
- Regulações urbanas por cidade

## 🚀 Como Usar

### Interface Web (Recomendado)

1. Inicie o servidor FastAPI:
```bash
uvicorn src.app.main:app --reload
```

2. Acesse a ferramenta:
```
http://localhost:8000/constructive-analyzer
```

3. Preencha os dados básicos:
   - **Área do terreno** (m²)
   - **Localização** (Cidade, Estado)
   - **Testada** (metros de frente)
   - **Tipo de zona**
   - **Topografia**
   - **Infraestrutura**

4. Clique em "Analisar Agora"

### API REST

#### Quick Analysis (Recomendado)

```bash
curl -X POST http://localhost:8000/api/v1/constructive/quick-analyze \
  -H "Content-Type: application/json" \
  -d '{
    "area_sqm": 1500,
    "city": "São Paulo, SP",
    "frontage_meters": 30,
    "zoning": "residential",
    "topography": "plano",
    "infrastructure": "complete"
  }'
```

#### Detailed Analysis

Para análises com dados completos:

```bash
curl -X POST http://localhost:8000/api/v1/constructive/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "area_sqm": 1500,
    "frontage_meters": 30,
    "depth_meters": 50,
    "topography": "plano",
    "zoning": "residential",
    "has_water": true,
    "has_electricity": true,
    "has_sewer": true,
    "construction_index": 4.0,
    "occupation_coefficient": 0.6,
    "max_height_meters": 60,
    "city": "São Paulo",
    "state": "SP"
  }'
```

## 📊 Resposta da API

```json
{
  "city": "São Paulo",
  "analysis_date": "2024-08-04T10:30:00",
  "best_option": "residential_multi",
  "risk_level": "low",
  "summary": "Edifício Residencial é a melhor opção (85% viável)...",
  "possibilities": [
    {
      "construction_type": "residential_multi",
      "estimated_area_sqm": 6000,
      "estimated_units": 66,
      "viability_score": 85,
      "expected_revenue_low": 36000000,
      "expected_revenue_high": 54000000,
      "main_constraints": [],
      "recommendations": [
        "✓ Melhor retorno financeiro (40-60% maior)",
        "✓ Diversificação: múltiplas unidades",
        "→ Exige capital inicial maior",
        "→ Busque incorporadora com experiência"
      ]
    }
  ]
}
```

## 🏗️ Estrutura do Projeto

```
src/
├── models/
│   └── constructive.py          # Modelos Pydantic
├── services/
│   └── constructive_analysis.py # Lógica de análise
├── api/v1/
│   └── constructive.py          # Endpoints REST
```

```
static/
└── constructive-analyzer.html   # Interface web
```

## 🎯 Tipos de Construção Analisados

| Tipo | Descrição | Melhor Para |
|------|-----------|------------|
| **Residência Unifamiliar** | Casa isolada | Moradores, pequenos investidores |
| **Edifício Residencial** | Condomínio vertical | Melhor ROI, diversificação |
| **Comercial** | Lojas, escritórios | Renda passiva, fluxo contínuo |
| **Uso Misto** | Comercial + Residencial | Flexibilidade de mercado |

## 🔧 Cidades com Regras Pré-configuradas

- ✅ São Paulo, SP
- ✅ Rio de Janeiro, RJ
- ✅ Belo Horizonte, MG
- ℹ️ Outras cidades usam regras padrão

## 📈 Indicadores de Viabilidade

- **Score 70-100**: ✅ Viável (Risco Baixo)
- **Score 50-69**: ⚠️ Moderado (Risco Médio)
- **Score < 50**: ❌ Desafiador (Risco Alto)

## 🔐 Enriquecimento Automático de Dados

O sistema enriquece automaticamente os dados básicos com:

1. **Regras de Zoneamento** por cidade
2. **Altura máxima permitida**
3. **Índices de aproveitamento**
4. **Preços médios da região**
5. **Requisitos de recuos**

## 💡 Exemplos de Uso

### Exemplo 1: Lote Pequeno em SP

```json
{
  "area_sqm": 500,
  "city": "São Paulo, SP",
  "frontage_meters": 15,
  "zoning": "residential",
  "topography": "suave",
  "infrastructure": "complete"
}
```

**Resultado**: Residência unifamiliar (80% viável)

### Exemplo 2: Terreno Grande Comercial

```json
{
  "area_sqm": 5000,
  "city": "São Paulo, SP",
  "frontage_meters": 80,
  "zoning": "commercial",
  "topography": "plano",
  "infrastructure": "complete"
}
```

**Resultado**: Edifício comercial (92% viável)

### Exemplo 3: Terreno em Zona Mista

```json
{
  "area_sqm": 2500,
  "city": "Rio de Janeiro, RJ",
  "frontage_meters": 40,
  "zoning": "mixed",
  "topography": "inclinado",
  "infrastructure": "partial"
}
```

**Resultado**: Uso misto (75% viável)

## 🚨 Limitações e Considerações

⚠️ **Esta é uma análise preliminar** baseada em dados automáticos:
- Não substitui estudo de viabilidade profissional
- Não inclui análise geotécnica/ambiental
- Regulações podem variar por bairro
- Consulte prefeitura para confirmação
- Validar preços com dados locais atuais

## 📞 Próximos Passos Recomendados

Para cada opção viável:

1. **Análise Técnica**: Topografia, geologia, drenagem
2. **Levantamento Legal**: Zoneamento confirmado, restrições
3. **Estudo de Viabilidade**: Retorno financeiro detalhado
4. **Projeto Preliminar**: Arquitetura conceitual
5. **Consulta com Especialistas**: Engenheiro, Arquiteto, Advogado

## 🔄 Integração com Leilões

Este módulo pode ser integrado ao sistema de leilões para:

- Análise automática de cada propriedade leiloada
- Recomendações baseadas em características
- Filtros por tipo de construção viável
- Estimativas de valor pós-reforma

## 📝 Modificação de Regras

Para adicionar/atualizar cidades, edite `src/services/constructive_analysis.py`:

```python
self.city_zoning_rules = {
    ("sua cidade", "uf"): {
        "residential": {
            "max_height": 30,
            "construction_index": 2.0,
            "occupation_coefficient": 0.5,
            "average_price_sqm": 8000,
        },
        # ... outros tipos
    }
}
```

## 🧪 Testes

```bash
# Teste rápido
python -m pytest tests/test_constructive_analysis.py

# Com cobertura
pytest --cov=src/services tests/
```

## 📄 Licença

Parte do projeto Real Estate Auction Scraper

---

**Desenvolvido para análise inteligente de possibilidades construtivas - LDDPSE**
