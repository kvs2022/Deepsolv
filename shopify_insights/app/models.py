from pydantic import BaseModel, HttpUrl, EmailStr
from typing import List, Optional, Dict

class InsightsRequest(BaseModel):
    website_url: HttpUrl

class Product(BaseModel):
    title: str
    url: Optional[str] = None
    price: Optional[str] = None
    image: Optional[str] = None
    description: Optional[str] = None

class Policy(BaseModel):
    type: str
    url: Optional[HttpUrl]
    content: Optional[str]

class FAQ(BaseModel):
    question: str
    answer: str

class SocialHandle(BaseModel):
    platform: str
    url: HttpUrl

class ContactInfo(BaseModel):
    emails: List[EmailStr] = []
    phones: List[str] = []

class BrandContext(BaseModel):
    brand_name: Optional[str] = None
    about: Optional[str] = None
    product_catalog: List[Product] = []
    hero_products: List[Product] = []
    policies: List[Policy] = []
    faqs: List[FAQ] = []
    social_handles: List[SocialHandle] = []
    contact_info: Optional[ContactInfo] = ContactInfo()
    important_links: Dict[str, str] = {}

class ErrorResponse(BaseModel):
    detail: str
