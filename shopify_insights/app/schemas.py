from typing import List, Optional
from pydantic import BaseModel, HttpUrl

class CompetitorInsights(BaseModel):
    website_url: HttpUrl
    brand_name: Optional[str]
    insights: Optional[dict]

class BrandWithCompetitors(BaseModel):
    brand: dict
    competitors: List[CompetitorInsights]
