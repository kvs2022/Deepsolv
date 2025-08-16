
from fastapi import FastAPI, HTTPException
from app.models import InsightsRequest, BrandContext, ErrorResponse
from app.schemas import BrandWithCompetitors, CompetitorInsights
from app.services.fetcher import fetch_shopify_insights
from app.services.competitor import get_competitor_websites
from app.services.db import init_db, get_db
import json


app = FastAPI(title="Shopify Store Insights-Fetcher")
init_db()


@app.post("/fetch-insights", response_model=BrandContext, responses={401: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
def fetch_insights(request: InsightsRequest):
    try:
        insights = fetch_shopify_insights(request.website_url)
        if not insights:
            raise HTTPException(status_code=401, detail="Website not found or not a Shopify store.")
        # Persist brand insights
        # Convert all URLs in important_links to strings
        insights_dict = insights.dict()
        if 'important_links' in insights_dict:
            insights_dict['important_links'] = {k: str(v) for k, v in insights_dict['important_links'].items()}
        with get_db() as conn:
            c = conn.cursor()
            c.execute("INSERT INTO brand_insights (website_url, brand_name, insights_json) VALUES (?, ?, ?)",
                      (str(request.website_url), insights.brand_name, json.dumps(insights_dict)))
        return insights
    except HTTPException as e:
        raise e
    except Exception as e:
        import traceback
        print(''.join(traceback.format_exception(type(e), e, e.__traceback__)))
        raise HTTPException(status_code=500, detail=str(e))


# Bonus: Competitor analysis endpoint
@app.post("/fetch-insights-with-competitors", response_model=BrandWithCompetitors)
def fetch_insights_with_competitors(request: InsightsRequest):
    try:
        # 1. Get brand insights
        brand_insights = fetch_shopify_insights(request.website_url)
        if not brand_insights:
            raise HTTPException(status_code=401, detail="Website not found or not a Shopify store.")
        # 2. Find competitors
        competitors_urls = get_competitor_websites(brand_insights.brand_name or '', request.website_url)
        competitors = []
        brand_dict = brand_insights.dict()
        if 'important_links' in brand_dict:
            brand_dict['important_links'] = {k: str(v) for k, v in brand_dict['important_links'].items()}
        with get_db() as conn:
            c = conn.cursor()
            # Persist brand
            c.execute("INSERT INTO brand_insights (website_url, brand_name, insights_json) VALUES (?, ?, ?)",
                      (str(request.website_url), brand_insights.brand_name, json.dumps(brand_dict)))
            brand_id = c.lastrowid
            # For each competitor, fetch and persist
            for url in competitors_urls:
                try:
                    comp_insights = fetch_shopify_insights(url)
                    comp_dict = comp_insights.dict() if comp_insights else None
                    if comp_dict and 'important_links' in comp_dict:
                        comp_dict['important_links'] = {k: str(v) for k, v in comp_dict['important_links'].items()}
                    competitors.append(CompetitorInsights(
                        website_url=str(url),
                        brand_name=comp_insights.brand_name if comp_insights else None,
                        insights=comp_dict
                    ))
                    c.execute("INSERT INTO competitor_insights (brand_id, website_url, brand_name, insights_json) VALUES (?, ?, ?, ?)",
                              (brand_id, str(url), comp_insights.brand_name if comp_insights else None, json.dumps(comp_dict) if comp_dict else None))
                except Exception as ce:
                    competitors.append(CompetitorInsights(
                        website_url=str(url),
                        brand_name=None,
                        insights=None
                    ))
        return BrandWithCompetitors(brand=brand_dict, competitors=competitors)
    except HTTPException as e:
        raise e
    except Exception as e:
        import traceback
        print(''.join(traceback.format_exception(type(e), e, e.__traceback__)))
        raise HTTPException(status_code=500, detail=str(e))
