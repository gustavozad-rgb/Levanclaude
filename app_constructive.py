"""Streamlit app for constructive analysis of land."""
import streamlit as st
import pandas as pd
from datetime import datetime

from src.services.constructive_analysis import (
    ConstructiveAnalysisService,
    AutoEnricherService,
)

# Page config
st.set_page_config(
    page_title="🏗️ Analisador de Possibilidades Construtivas",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize services
enricher = AutoEnricherService()
analyzer = ConstructiveAnalysisService()

# Title
st.title("🏗️ Analisador de Possibilidades Construtivas")
st.markdown("**Identifique as melhores opções de construção para seu terreno**")
st.markdown("---")

# Sidebar - Input data
st.sidebar.header("📋 Dados do Terreno")
st.sidebar.markdown("Preencha os dados essenciais do seu terreno:")

col1, col2 = st.sidebar.columns(2)
with col1:
    area = st.number_input(
        "📐 Área (m²)",
        min_value=100,
        max_value=100000,
        value=1500,
        step=100,
        help="Tamanho total do terreno em metros quadrados"
    )

with col2:
    frontage = st.number_input(
        "📏 Testada (m)",
        min_value=5,
        max_value=500,
        value=30,
        step=5,
        help="Metragem da frente do terreno para a rua"
    )

city = st.sidebar.text_input(
    "🏙️ Cidade, Estado",
    value="São Paulo, SP",
    help="Ex: São Paulo, SP ou Rio de Janeiro, RJ"
)

zoning = st.sidebar.selectbox(
    "🗺️ Tipo de Zona",
    options=["residential", "commercial", "mixed", "industrial"],
    format_func=lambda x: {
        "residential": "🏘️ Residencial",
        "commercial": "🏪 Comercial",
        "mixed": "🏢 Misto",
        "industrial": "🏭 Industrial"
    }[x],
    help="Zoneamento urbano do terreno"
)

topography = st.sidebar.selectbox(
    "🏔️ Topografia",
    options=["plano", "suave", "inclinado", "muito_inclinado"],
    format_func=lambda x: {
        "plano": "Plano (ideal)",
        "suave": "Suavemente inclinado",
        "inclinado": "Inclinado",
        "muito_inclinado": "Muito inclinado"
    }[x],
    help="Características de inclinação do terreno"
)

infrastructure = st.sidebar.selectbox(
    "💧 Infraestrutura",
    options=["complete", "partial", "none"],
    format_func=lambda x: {
        "complete": "Completa (água, luz, esgoto)",
        "partial": "Parcial",
        "none": "Nenhuma"
    }[x],
    help="Disponibilidade de serviços básicos"
)

# Analyze button
st.sidebar.markdown("---")
analyze_button = st.sidebar.button(
    "🚀 ANALISAR AGORA",
    use_container_width=True,
    key="analyze_btn"
)

# Main content
if analyze_button:
    # Show loading state
    with st.spinner("⏳ Analisando possibilidades construtivas..."):
        try:
            # Enrich data
            characteristics = enricher.enrich_characteristics(
                area_sqm=area,
                city=city,
                frontage_meters=frontage,
                zoning=zoning,
                topography=topography,
                infrastructure=infrastructure,
            )

            # Analyze
            result = analyzer.analyze_land(characteristics)

            # Store result in session state
            st.session_state.result = result
            st.session_state.characteristics = characteristics

        except Exception as e:
            st.error(f"❌ Erro na análise: {str(e)}")

# Display results if available
if "result" in st.session_state:
    result = st.session_state.result
    chars = st.session_state.characteristics

    # Summary section
    st.success("✅ Análise Concluída!")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📍 Cidade", chars.city or "N/A")
    with col2:
        st.metric("📐 Área", f"{area:,} m²")
    with col3:
        st.metric("🎯 Melhor Opção", result.best_option.value.replace("_", " ").title())
    with col4:
        risk_emoji = "🟢" if result.risk_level == "low" else "🟡" if result.risk_level == "medium" else "🔴"
        st.metric("⚠️ Risco", f"{risk_emoji} {result.risk_level.upper()}")

    # Summary text
    st.info(f"💡 {result.summary}")

    st.markdown("---")

    # Detailed results
    st.header("📊 Análise Detalhada")

    # Tabs for each possibility
    if result.possibilities:
        tabs = st.tabs([
            poss.construction_type.value.replace("_", " ").upper()
            for poss in result.possibilities
        ])

        for tab, poss in zip(tabs, result.possibilities):
            with tab:
                col1, col2, col3 = st.columns(3)

                # Viability score with color
                score = poss.viability_score
                if score >= 70:
                    color = "🟢"
                    status = "Viável"
                elif score >= 50:
                    color = "🟡"
                    status = "Moderado"
                else:
                    color = "🔴"
                    status = "Desafiador"

                with col1:
                    st.metric(
                        f"{color} Viabilidade",
                        f"{score:.0f}%",
                        delta=status,
                        delta_color="off"
                    )

                with col2:
                    st.metric(
                        "📐 Área Construível",
                        f"{poss.estimated_area_sqm:,.0f} m²"
                    )

                with col3:
                    if poss.estimated_units > 0:
                        st.metric(
                            "🏠 Unidades",
                            f"{poss.estimated_units}"
                        )
                    else:
                        st.metric(
                            "💰 Tipo",
                            "Uso Único"
                        )

                # Revenue estimation
                st.subheader("💵 Estimativa de Receita")
                col1, col2 = st.columns(2)
                with col1:
                    st.metric(
                        "Cenário Baixo",
                        f"R$ {poss.expected_revenue_low/1e6:.1f}M"
                    )
                with col2:
                    st.metric(
                        "Cenário Alto",
                        f"R$ {poss.expected_revenue_high/1e6:.1f}M"
                    )

                # Constraints
                if poss.main_constraints:
                    st.subheader("⚠️ Restrições e Desafios")
                    for constraint in poss.main_constraints:
                        st.warning(f"• {constraint}")
                else:
                    st.success("✅ Sem restrições identificadas!")

                # Recommendations
                if poss.recommendations:
                    st.subheader("✅ Recomendações")
                    for rec in poss.recommendations:
                        if rec.startswith("✓"):
                            st.success(rec)
                        elif rec.startswith("→"):
                            st.info(rec)
                        else:
                            st.write(rec)

    st.markdown("---")

    # Comparison table
    st.header("📋 Comparação de Opções")

    data = []
    for poss in result.possibilities:
        data.append({
            "Tipo": poss.construction_type.value.replace("_", " ").title(),
            "Viabilidade": f"{poss.viability_score:.0f}%",
            "Área (m²)": f"{poss.estimated_area_sqm:,.0f}",
            "Unidades": poss.estimated_units if poss.estimated_units > 0 else "-",
            "Receita Min": f"R$ {poss.expected_revenue_low/1e6:.1f}M",
            "Receita Max": f"R$ {poss.expected_revenue_high/1e6:.1f}M",
        })

    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True, hide_index=True)

    # Export data
    st.markdown("---")
    st.subheader("📥 Exportar Resultados")

    # JSON export
    import json
    json_data = {
        "data_analise": datetime.now().isoformat(),
        "terreno": {
            "area_sqm": area,
            "cidade": city,
            "testada": frontage,
            "zona": zoning,
            "topografia": topography,
            "infraestrutura": infrastructure,
        },
        "melhor_opcao": result.best_option.value,
        "nivel_risco": result.risk_level,
        "resumo": result.summary,
        "possibilidades": [
            {
                "tipo": poss.construction_type.value,
                "viabilidade": poss.viability_score,
                "area_construivel": poss.estimated_area_sqm,
                "unidades": poss.estimated_units,
                "receita_minima": poss.expected_revenue_low,
                "receita_maxima": poss.expected_revenue_high,
                "restricoes": poss.main_constraints,
                "recomendacoes": poss.recommendations,
            }
            for poss in result.possibilities
        ]
    }

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            label="📊 Download JSON",
            data=json.dumps(json_data, indent=2, ensure_ascii=False),
            file_name=f"analise_construtiva_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )

    with col2:
        csv_data = df.to_csv(index=False)
        st.download_button(
            label="📄 Download CSV",
            data=csv_data,
            file_name=f"analise_construtiva_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )

else:
    # Initial screen
    st.info("👈 Preencha os dados do terreno na barra lateral e clique em 'ANALISAR AGORA'")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📋 Como Usar")
        st.markdown("""
        1. **Preencha os dados** do seu terreno na barra lateral
        2. **Clique em** "🚀 ANALISAR AGORA"
        3. **Veja os resultados** com possibilidades de construção
        4. **Baixe o relatório** em JSON ou CSV

        Os dados mínimos necessários são:
        - Área do terreno (m²)
        - Localização (cidade, estado)
        - Testada/frente (metros)
        - Tipo de zona
        """)

    with col2:
        st.subheader("🎯 O que Você Recebe")
        st.markdown("""
        A análise identifica:
        - ✅ Tipo de construção mais viável
        - 📊 Score de viabilidade (0-100%)
        - 💰 Estimativas de receita
        - ⚠️ Restrições e desafios
        - ✅ Recomendações práticas

        Todas as análises são baseadas em:
        - Regulações urbanas por cidade
        - Características do terreno
        - Mercado imobiliário local
        """)

    st.markdown("---")
    st.markdown("### 📚 Cidades com Dados Pré-configurados")

    cities_info = {
        "São Paulo, SP": "Maior índice de aproveitamento (IA: 4.0)",
        "Rio de Janeiro, RJ": "Mercado dinâmico (IA: 3.5)",
        "Belo Horizonte, MG": "Mercado em crescimento (IA: 3.0)",
        "Outras": "Utilizam regras padrão regionais"
    }

    for city, info in cities_info.items():
        st.caption(f"• {city}: {info}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #888; font-size: 0.9em;'>
    <p>🏗️ Analisador de Possibilidades Construtivas v1.0 | LDDPSE</p>
    <p>Ferramenta para análise estratégica inicial de terrenos</p>
    <p>⚠️ Não substitui análise profissional de viabilidade</p>
</div>
""", unsafe_allow_html=True)
