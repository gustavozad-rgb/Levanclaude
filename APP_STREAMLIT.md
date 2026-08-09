# 🏗️ Analisador de Possibilidades Construtivas - App Streamlit

Um **app web interativo** para análise de possibilidades construtivas de terrenos.

## 🚀 Como Usar

### Opção 1: Rodar Localmente (Recomendado)

```bash
# 1. Instale o Streamlit
pip install streamlit

# 2. Rode o app
streamlit run app_constructive.py

# 3. Abra no navegador
# A URL aparecerá no terminal (geralmente http://localhost:8501)
```

### Opção 2: Rodar em um Servidor Remoto

```bash
# Com acesso remoto
streamlit run app_constructive.py --server.port 8501 --server.address 0.0.0.0
```

## 📋 Interface do App

### Barra Lateral (Inputs)
- **📐 Área (m²)**: Tamanho do terreno
- **📏 Testada (m)**: Metragem de frente
- **🏙️ Cidade, Estado**: Ex: "São Paulo, SP"
- **🗺️ Tipo de Zona**: Residencial, Comercial, Misto, Industrial
- **🏔️ Topografia**: Plano, Suavemente inclinado, Inclinado, Muito inclinado
- **💧 Infraestrutura**: Completa, Parcial, Nenhuma

### Botão
- **🚀 ANALISAR AGORA**: Executa a análise

### Resultados
- **✅ Status**: Análise concluída
- **4 Métricas principais**: Cidade, Área, Melhor opção, Nível de risco
- **Resumo**: Recomendação estratégica
- **Abas interativas**: Uma para cada tipo de construção
- **Tabela comparativa**: Comparação de todas as opções
- **Downloads**: Exportar em JSON ou CSV

## 🎯 Exemplos de Uso

### Exemplo 1: Terreno Residencial Pequeno

```
Área: 500 m²
Cidade: São Paulo, SP
Testada: 15 m
Zona: Residencial
Topografia: Plano
Infraestrutura: Completa

Resultado: Residência unifamiliar é a melhor opção
```

### Exemplo 2: Terreno Comercial Grande

```
Área: 5000 m²
Cidade: Rio de Janeiro, RJ
Testada: 80 m
Zona: Comercial
Topografia: Plano
Infraestrutura: Completa

Resultado: Comercial é a melhor opção (100% viável)
```

### Exemplo 3: Terreno em Zona Mista

```
Área: 2500 m²
Cidade: Belo Horizonte, MG
Testada: 40 m
Zona: Misto
Topografia: Suavemente inclinado
Infraestrutura: Parcial

Resultado: Uso misto é recomendado
```

## 📊 O que Cada Análise Retorna

### Para Cada Tipo de Construção:
- **🟢 Viabilidade %**: Score de 0-100%
- **📐 Área Construível**: Metragem que pode ser construída
- **🏠 Número de Unidades**: Quantas residências/lojas cabem
- **💵 Receita Estimada**: Cenários baixo e alto
- **⚠️ Restrições**: Desafios específicos
- **✅ Recomendações**: Dicas práticas

## 📥 Exportar Dados

O app oferece dois formatos de exportação:

### JSON
```json
{
  "data_analise": "2024-08-04T22:30:00",
  "terreno": {
    "area_sqm": 1500,
    "cidade": "São Paulo",
    "testada": 30,
    "zona": "residential"
  },
  "melhor_opcao": "residential_single",
  "possibilidades": [...]
}
```

### CSV
Tabela com todas as opções para comparação

## 🔧 Funcionalidades Principais

✅ **Entrada Simples**: Apenas dados essenciais
✅ **Análise Automática**: Enriquecimento com dados de cidades
✅ **4 Tipos de Construção**: Unifamiliar, Multifamiliar, Comercial, Misto
✅ **Scores de Viabilidade**: 0-100%
✅ **Estimativas de Receita**: Cenários otimista e pessimista
✅ **Restrições Identificadas**: Baseado em regulações
✅ **Recomendações Práticas**: Dicas por tipo
✅ **Comparação Tabular**: Ver todas as opções lado a lado
✅ **Exportação**: JSON e CSV
✅ **Interface Responsiva**: Funciona em desktop e mobile

## 🏙️ Cidades Suportadas

### Com Dados Pré-configurados:
- ✅ **São Paulo, SP**
  - IA: 4.0 | COS: 0.6 | Altura max: 60m
  - Preço médio: R$ 12.000/m²
  
- ✅ **Rio de Janeiro, RJ**
  - IA: 3.5 | COS: 0.55 | Altura max: 50m
  - Preço médio: R$ 10.000/m²
  
- ✅ **Belo Horizonte, MG**
  - IA: 3.0 | COS: 0.5 | Altura max: 45m
  - Preço médio: R$ 8.000/m²

### Outras Cidades:
- Utilizam regras padrão regionais
- Estimativas conservadoras

## ⚙️ Tecnologia

- **Framework**: Streamlit
- **Backend**: Python + FastAPI
- **Análise**: Serviço customizado
- **UI**: Streamlit Components

## 📝 Notas Importantes

⚠️ **Esta é uma análise preliminar** baseada em dados automáticos:
- Não substitui estudo de viabilidade profissional
- Consulte prefeituras locais para confirmação
- Validar preços com dados atuais
- Recomenda-se análise geotécnica antes de investir

## 🔄 Próximas Versões

- [ ] Integração com APIs de dados imobiliários reais
- [ ] Gráficos e visualizações mais avançadas
- [ ] Histórico de análises salvas
- [ ] Comparação de múltiplos terrenos
- [ ] Exportação em PDF com gráficos
- [ ] Integração com Google Maps

## 💡 Dicas de Uso

1. **Comece com dados conhecidos**: Use um terreno que você já conhece
2. **Teste variações**: Mude um parâmetro por vez para ver impacto
3. **Compare opções**: Use a tabela comparativa para decisões
4. **Exporte dados**: Guarde o JSON para referência
5. **Valide localmente**: Confirme com profissionais da região

## 📞 Suporte

Para reportar problemas ou sugestões:
1. Abra uma issue no GitHub
2. Descreva o comportamento esperado vs. obtido
3. Inclua os dados usados na análise

---

**Desenvolvido para análise inteligente de possibilidades construtivas - LDDPSE**

Versão: 1.0 | 2024
