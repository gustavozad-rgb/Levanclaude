"""API endpoints for constructive analysis."""
from fastapi import APIRouter, HTTPException

from src.models.constructive import (
    QuickAnalysisRequest,
    ConstructiveAnalysisResult,
    LandCharacteristics,
)
from src.services.constructive_analysis import (
    ConstructiveAnalysisService,
    AutoEnricherService,
)

router = APIRouter(prefix="/constructive", tags=["Constructive Analysis"])

analysis_service = ConstructiveAnalysisService()
enricher_service = AutoEnricherService()


@router.post("/quick-analyze", response_model=ConstructiveAnalysisResult)
async def quick_analyze(request: QuickAnalysisRequest) -> ConstructiveAnalysisResult:
    """
    Quick constructive analysis with minimal input.

    The system automatically:
    - Enriches data with city-specific rules
    - Calculates buildable areas
    - Analyzes all construction types
    - Returns ranked possibilities

    Args:
        request: Land characteristics (only essential data required)

    Returns:
        ConstructiveAnalysisResult with all possibilities and recommendations
    """
    try:
        # Enrich data with city rules
        characteristics = enricher_service.enrich_characteristics(
            area_sqm=request.area_sqm,
            city=request.city,
            frontage_meters=request.frontage_meters,
            zoning=request.zoning,
            topography=request.topography,
            infrastructure=request.infrastructure,
        )

        # Analyze land
        result = analysis_service.analyze_land(characteristics)
        return result

    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid input: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@router.post("/analyze", response_model=ConstructiveAnalysisResult)
async def analyze_detailed(characteristics: LandCharacteristics) -> ConstructiveAnalysisResult:
    """
    Detailed constructive analysis with all land characteristics.

    Use this endpoint if you have all data already, or for fine-tuning quick results.

    Args:
        characteristics: Complete land characteristics

    Returns:
        ConstructiveAnalysisResult with detailed analysis
    """
    try:
        result = analysis_service.analyze_land(characteristics)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@router.get("/examples/cities")
async def get_example_cities():
    """Get list of cities with predefined zoning rules."""
    cities = {
        "available_cities": [
            {"name": "São Paulo", "state": "SP", "regions": ["Centro", "Vila Mariana", "Pinheiros"]},
            {"name": "Rio de Janeiro", "state": "RJ", "regions": ["Copacabana", "Leblon", "Barra da Tijuca"]},
            {"name": "Belo Horizonte", "state": "MG", "regions": ["Savassi", "Lourdes", "Funcionários"]},
        ],
        "message": "Other cities use default regional rules",
    }
    return cities


@router.get("/examples/request")
async def get_example_request():
    """Get example quick analysis request."""
    return {
        "example": {
            "area_sqm": 1500,
            "city": "São Paulo, SP",
            "frontage_meters": 30,
            "zoning": "residential",
            "topography": "plano",
            "infrastructure": "complete",
        }
    }
