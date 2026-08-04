"""Models for constructive analysis."""
from enum import Enum
from datetime import datetime
from typing import Optional, List
from uuid import UUID

from pydantic import BaseModel, Field


class ConstructionType(str, Enum):
    """Types of possible construction."""
    RESIDENTIAL_SINGLE = "residential_single"
    RESIDENTIAL_MULTI = "residential_multi"
    COMMERCIAL = "commercial"
    MIXED = "mixed_use"
    INDUSTRIAL = "industrial"
    NONE = "not_viable"


class TopographyType(str, Enum):
    """Land topography types."""
    PLANO = "plano"
    SUAVE = "suave"
    INCLINADO = "inclinado"
    MUITO_INCLINADO = "muito_inclinado"


class InfrastructureLevel(str, Enum):
    """Infrastructure availability levels."""
    COMPLETE = "complete"
    PARTIAL = "partial"
    NONE = "none"


class ZoningType(str, Enum):
    """Land zoning types."""
    RESIDENTIAL = "residential"
    COMMERCIAL = "commercial"
    INDUSTRIAL = "industrial"
    MIXED = "mixed"
    RURAL = "rural"


class LandCharacteristics(BaseModel):
    """Land characteristics for analysis."""
    area_sqm: float = Field(..., gt=0, description="Area in square meters")
    frontage_meters: float = Field(..., gt=0, description="Frontage in meters")
    depth_meters: Optional[float] = Field(None, description="Depth in meters")
    topography: TopographyType = Field(default=TopographyType.PLANO)
    zoning: ZoningType = Field(...)
    has_water: bool = Field(default=False)
    has_electricity: bool = Field(default=False)
    has_sewer: bool = Field(default=False)
    soil_type: str = Field(default="typical")
    construction_index: float = Field(default=2.0, description="Construction index (IA)")
    occupation_coefficient: float = Field(default=0.5, description="Occupation coefficient (COS)")
    max_height_meters: float = Field(default=30)
    setbacks: dict = Field(default_factory=lambda: {"front": 5, "side": 3, "back": 5})
    average_price_sqm: Optional[float] = Field(None, description="Average price per m² in region")
    city: Optional[str] = Field(None)
    state: Optional[str] = Field(None)


class ConstructivePossibility(BaseModel):
    """A possible construction scenario."""
    construction_type: ConstructionType
    estimated_area_sqm: float = Field(..., description="Buildable area")
    estimated_units: int = Field(default=0, description="Number of units")
    viability_score: float = Field(..., ge=0, le=100, description="Viability score 0-100")
    expected_revenue_low: float = Field(default=0, description="Low revenue estimate")
    expected_revenue_high: float = Field(default=0, description="High revenue estimate")
    main_constraints: List[str] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)
    detailed_analysis: dict = Field(default_factory=dict)


class ConstructiveAnalysisResult(BaseModel):
    """Result of constructive analysis."""
    land_id: Optional[str] = None
    city: Optional[str] = None
    analysis_date: datetime = Field(default_factory=datetime.utcnow)
    possibilities: List[ConstructivePossibility]
    best_option: ConstructionType
    risk_level: str = Field(default="medium")  # low, medium, high
    summary: Optional[str] = None


class QuickAnalysisRequest(BaseModel):
    """Quick analysis request with minimal data."""
    area_sqm: float = Field(..., gt=0)
    city: str = Field(..., description="City and state (e.g., 'São Paulo, SP')")
    frontage_meters: float = Field(..., gt=0)
    zoning: str
    topography: str = Field(default="plano")
    infrastructure: str = Field(default="complete")
