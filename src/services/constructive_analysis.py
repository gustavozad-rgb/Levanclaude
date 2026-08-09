"""Service for constructive analysis of land."""
from typing import Dict, Optional
from datetime import datetime

from src.models.constructive import (
    ConstructionType,
    LandCharacteristics,
    ConstructivePossibility,
    ConstructiveAnalysisResult,
    TopographyType,
)


class AutoEnricherService:
    """Automatically enriches land data with city-specific information."""

    def __init__(self):
        self.city_zoning_rules = self._load_city_rules()

    def _load_city_rules(self) -> Dict[tuple, dict]:
        """Load zoning rules for major cities."""
        return {
            ("são paulo", "sp"): {
                "residential": {
                    "max_height": 60,
                    "construction_index": 4.0,
                    "occupation_coefficient": 0.6,
                    "average_price_sqm": 12000,
                },
                "commercial": {
                    "max_height": 80,
                    "construction_index": 6.0,
                    "occupation_coefficient": 0.8,
                    "average_price_sqm": 15000,
                },
                "mixed": {
                    "max_height": 70,
                    "construction_index": 5.0,
                    "occupation_coefficient": 0.7,
                    "average_price_sqm": 13000,
                },
            },
            ("rio de janeiro", "rj"): {
                "residential": {
                    "max_height": 50,
                    "construction_index": 3.5,
                    "occupation_coefficient": 0.55,
                    "average_price_sqm": 10000,
                },
                "commercial": {
                    "max_height": 70,
                    "construction_index": 5.0,
                    "occupation_coefficient": 0.75,
                    "average_price_sqm": 12000,
                },
            },
            ("belo horizonte", "mg"): {
                "residential": {
                    "max_height": 45,
                    "construction_index": 3.0,
                    "occupation_coefficient": 0.5,
                    "average_price_sqm": 8000,
                },
                "commercial": {
                    "max_height": 60,
                    "construction_index": 4.0,
                    "occupation_coefficient": 0.65,
                    "average_price_sqm": 9500,
                },
            },
        }

    def get_city_rules(self, city: str, state: str) -> dict:
        """Get zoning rules for a city."""
        key = (city.lower().strip(), state.lower().strip())
        if key in self.city_zoning_rules:
            return self.city_zoning_rules[key]
        return self._get_default_rules()

    def _get_default_rules(self) -> dict:
        """Return default rules for unmapped cities."""
        return {
            "residential": {
                "max_height": 30,
                "construction_index": 2.0,
                "occupation_coefficient": 0.5,
                "average_price_sqm": 8000,
            },
            "commercial": {
                "max_height": 40,
                "construction_index": 3.0,
                "occupation_coefficient": 0.6,
                "average_price_sqm": 10000,
            },
            "mixed": {
                "max_height": 35,
                "construction_index": 2.5,
                "occupation_coefficient": 0.55,
                "average_price_sqm": 9000,
            },
        }

    def enrich_characteristics(
        self,
        area_sqm: float,
        city: str,
        frontage_meters: float,
        zoning: str,
        topography: str,
        infrastructure: str,
    ) -> LandCharacteristics:
        """Enrich minimal land data with city-specific information."""

        # Parse city and state
        city_parts = city.split(",")
        city_name = city_parts[0].strip()
        state = city_parts[1].strip() if len(city_parts) > 1 else "SP"

        # Get city rules
        city_rules = self.get_city_rules(city_name, state)
        zoning_rules = city_rules.get(zoning, city_rules.get("residential"))

        # Calculate estimated depth
        estimated_depth = area_sqm / frontage_meters if frontage_meters > 0 else 0

        # Map infrastructure
        has_water = infrastructure in ["complete", "partial"]
        has_electricity = infrastructure in ["complete", "partial"]
        has_sewer = infrastructure == "complete"

        # Map topography
        try:
            topography_enum = TopographyType(topography)
        except ValueError:
            topography_enum = TopographyType.PLANO

        return LandCharacteristics(
            area_sqm=area_sqm,
            frontage_meters=frontage_meters,
            depth_meters=estimated_depth,
            topography=topography_enum,
            zoning=zoning,
            has_water=has_water,
            has_electricity=has_electricity,
            has_sewer=has_sewer,
            soil_type="typical",
            construction_index=zoning_rules.get("construction_index", 2.0),
            occupation_coefficient=zoning_rules.get("occupation_coefficient", 0.5),
            max_height_meters=zoning_rules.get("max_height", 30),
            setbacks={"front": 5, "side": 3, "back": 5},
            average_price_sqm=zoning_rules.get("average_price_sqm", 8000),
            city=city_name,
            state=state,
        )


class ConstructiveAnalysisService:
    """Analyzes constructive possibilities for land."""

    MIN_VIABILITY_SCORE = 40
    MIN_AREA_SQM = 100
    MIN_FRONTAGE_M = 5

    def analyze_land(self, characteristics: LandCharacteristics) -> ConstructiveAnalysisResult:
        """Analyze all constructive possibilities for land."""

        # Check if land is buildable
        if not self._is_buildable(characteristics):
            not_viable = ConstructivePossibility(
                construction_type=ConstructionType.NONE,
                estimated_area_sqm=0,
                estimated_units=0,
                viability_score=0,
                main_constraints=["Terreno não atende aos requisitos mínimos de construtibilidade"],
                recommendations=["Considere outro terreno ou desenvolva o atual para outros usos"],
            )
            return ConstructiveAnalysisResult(
                city=characteristics.city,
                possibilities=[not_viable],
                best_option=ConstructionType.NONE,
                risk_level="high",
                summary="Terreno não viável para construção.",
            )

        # Calculate buildable area
        buildable_area = self._calculate_buildable_area(characteristics)

        # Analyze each construction type
        possibilities = [
            self._analyze_single_family(characteristics, buildable_area),
            self._analyze_multi_family(characteristics, buildable_area),
            self._analyze_commercial(characteristics, buildable_area),
            self._analyze_mixed_use(characteristics, buildable_area),
        ]

        # Filter viable possibilities
        viable = [p for p in possibilities if p.viability_score >= self.MIN_VIABILITY_SCORE]
        if not viable:
            viable = [sorted(possibilities, key=lambda x: x.viability_score, reverse=True)[0]]

        # Sort by viability
        viable.sort(key=lambda x: x.viability_score, reverse=True)

        # Determine risk level
        best_score = viable[0].viability_score
        if best_score >= 70:
            risk_level = "low"
        elif best_score >= 50:
            risk_level = "medium"
        else:
            risk_level = "high"

        return ConstructiveAnalysisResult(
            city=characteristics.city,
            possibilities=viable,
            best_option=viable[0].construction_type,
            risk_level=risk_level,
            summary=self._generate_summary(characteristics, viable[0]),
        )

    def _is_buildable(self, chars: LandCharacteristics) -> bool:
        """Check if land meets minimum buildability requirements."""
        if chars.area_sqm < self.MIN_AREA_SQM:
            return False
        if chars.frontage_meters < self.MIN_FRONTAGE_M:
            return False
        if not chars.has_electricity:
            return False
        return True

    def _calculate_buildable_area(self, chars: LandCharacteristics) -> float:
        """Calculate maximum buildable area."""
        max_by_index = chars.area_sqm * chars.construction_index
        max_by_cos = chars.area_sqm * chars.occupation_coefficient
        return min(max_by_index, max_by_cos * 5)

    def _analyze_single_family(
        self, chars: LandCharacteristics, buildable_area: float
    ) -> ConstructivePossibility:
        """Analyze single-family residence viability."""
        typical_size = 180
        score = 100
        constraints = []

        if chars.area_sqm < 250:
            score -= 20
            constraints.append("Terreno pequeno para residência unifamiliar")

        if chars.frontage_meters < 8:
            score -= 15
            constraints.append("Testada pequena (menos de 8m)")

        if chars.topography in [TopographyType.MUITO_INCLINADO, TopographyType.INCLINADO]:
            score -= 30
            constraints.append("Topografia desafiadora (inclinado)")

        if not (chars.has_water and chars.has_sewer):
            score -= 25
            constraints.append("Faltam serviços essenciais (água ou esgoto)")

        if chars.zoning not in ["residential", "mixed"]:
            score -= 35
            constraints.append("Zoneamento não residencial")

        expected_revenue = typical_size * (chars.average_price_sqm or 8000)

        return ConstructivePossibility(
            construction_type=ConstructionType.RESIDENTIAL_SINGLE,
            estimated_area_sqm=typical_size,
            estimated_units=1,
            viability_score=max(0, score),
            expected_revenue_low=expected_revenue * 0.8,
            expected_revenue_high=expected_revenue * 1.2,
            main_constraints=constraints,
            recommendations=[
                "✓ Ideal para morador próprio",
                "✓ Menor complexidade e tempo de execução",
                "✓ Retorno financeiro em 5-10 anos",
                "→ Busque construtor experiente em obra unifamiliar",
            ],
        )

    def _analyze_multi_family(
        self, chars: LandCharacteristics, buildable_area: float
    ) -> ConstructivePossibility:
        """Analyze multi-family residence viability."""
        score = 100
        constraints = []

        if chars.area_sqm < 1000:
            score -= 40
            constraints.append("Terreno muito pequeno para edifício residencial")

        max_floors = int(chars.max_height_meters / 3.5)
        if max_floors < 4:
            score -= 20
            constraints.append(f"Limite de apenas {max_floors} andares")

        if chars.zoning not in ["residential", "mixed"]:
            score -= 30
            constraints.append("Zoneamento não residencial")

        estimated_units = max(0, int(buildable_area / 90))

        if estimated_units < 4:
            score -= 25
            constraints.append("Número de unidades insuficiente para viabilidade")

        expected_revenue = buildable_area * (chars.average_price_sqm or 8000)

        return ConstructivePossibility(
            construction_type=ConstructionType.RESIDENTIAL_MULTI,
            estimated_area_sqm=buildable_area,
            estimated_units=estimated_units,
            viability_score=max(0, score),
            expected_revenue_low=expected_revenue * 0.85,
            expected_revenue_high=expected_revenue * 1.15,
            main_constraints=constraints,
            recommendations=[
                "✓ Melhor retorno financeiro (40-60% maior)",
                "✓ Diversificação: múltiplas unidades",
                "→ Exige capital inicial maior",
                "→ Busque incorporadora com experiência",
                "→ Considere financiamento do BNDES",
            ],
        )

    def _analyze_commercial(
        self, chars: LandCharacteristics, buildable_area: float
    ) -> ConstructivePossibility:
        """Analyze commercial use viability."""
        score = 100
        constraints = []

        if chars.zoning not in ["commercial", "mixed"]:
            score -= 50
            constraints.append("Zoneamento não comercial")

        if chars.frontage_meters < 15:
            score -= 25
            constraints.append("Testada insuficiente para comercial (menos de 15m)")

        if chars.construction_index < 3:
            score -= 20
            constraints.append("Índice de aproveitamento baixo")

        expected_revenue = buildable_area * (chars.average_price_sqm or 10000)

        return ConstructivePossibility(
            construction_type=ConstructionType.COMMERCIAL,
            estimated_area_sqm=buildable_area,
            estimated_units=0,
            viability_score=max(0, score),
            expected_revenue_low=expected_revenue * 0.8,
            expected_revenue_high=expected_revenue * 1.25,
            main_constraints=constraints,
            recommendations=[
                "✓ Locação contínua para lojistas/prestadores",
                "✓ Fluxo de caixa estável e previsível",
                "→ Localização é crítica para sucesso",
                "→ Considere incorporador especializado em comercial",
                "→ Pesquise demanda local antes de investir",
            ],
        )

    def _analyze_mixed_use(
        self, chars: LandCharacteristics, buildable_area: float
    ) -> ConstructivePossibility:
        """Analyze mixed-use development viability."""
        score = 90
        constraints = []

        if chars.zoning not in ["mixed", "commercial"]:
            score -= 25
            constraints.append("Zoneamento não misto")

        if chars.area_sqm < 800:
            score -= 20
            constraints.append("Área pequena para desenvolvimento misto")

        estimated_units = max(0, int(buildable_area / 120))

        expected_revenue = buildable_area * (chars.average_price_sqm or 9000)

        return ConstructivePossibility(
            construction_type=ConstructionType.MIXED,
            estimated_area_sqm=buildable_area,
            estimated_units=estimated_units,
            viability_score=max(0, score),
            expected_revenue_low=expected_revenue * 0.85,
            expected_revenue_high=expected_revenue * 1.2,
            main_constraints=constraints,
            recommendations=[
                "✓ Flexibilidade: comercial + residencial",
                "✓ Reduz risco de mercado com diversificação",
                "✓ Sincretismo urbano (comércio térreo, residências acima)",
                "→ Complexidade média de execução",
                "→ Requer planejamento integrado",
            ],
        )

    def _generate_summary(
        self, chars: LandCharacteristics, best: ConstructivePossibility
    ) -> str:
        """Generate a summary of the analysis."""
        type_str = best.construction_type.value.replace("_", " ").title()
        score = best.viability_score

        summary = f"{type_str} é a melhor opção ({score:.0f}% viável). "

        if chars.area_sqm < 500:
            summary += "Terreno compacto, ideal para projeto focado. "
        elif chars.area_sqm < 2000:
            summary += "Terreno de tamanho médio com bom potencial. "
        else:
            summary += "Terreno amplo com várias possibilidades. "

        if best.viability_score >= 70:
            summary += "Recomenda-se prosseguir com projeto preliminar."
        elif best.viability_score >= 50:
            summary += "Estude mais detalhes antes de investir."
        else:
            summary += "Considere alternativas ou melhorias no terreno."

        return summary
