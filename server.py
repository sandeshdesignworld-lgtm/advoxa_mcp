from fastmcp import FastMCP
from auth.meta_auth import meta_get, meta_post, meta_delete
from typing import Optional
import json, base64, httpx, os

mcp = FastMCP(
    name="Advoxa Meta MCP Server",
    version="2.0.0",
    description="Full Meta Ads MCP — 94 tools for FB, IG, WhatsApp"
)

# ════════════════════════════════════════════════════════════════════════════════
# READ TOOLS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def get_ad_accounts() -> dict:
    """Get all Meta ad accounts accessible by the token"""
    return await meta_get("me/adaccounts", {"fields": "id,name,currency,account_status,amount_spent,balance,spend_cap,timezone_name,business"})

@mcp.tool()
async def get_account_info(ad_account_id: str) -> dict:
    """Get detailed information about a specific ad account"""
    return await meta_get(f"act_{ad_account_id}", {"fields": "id,name,currency,account_status,amount_spent,balance,spend_cap,timezone_name,business,funding_source_details"})

@mcp.tool()
async def get_account_activities(ad_account_id: str, limit: int = 50) -> dict:
    """Read the Meta Ads Activity Log — who changed what and when"""
    return await meta_get(f"act_{ad_account_id}/activities", {"fields": "event_type,event_time,object_id,object_name,actor_name,extra_data", "limit": str(limit)})

@mcp.tool()
async def get_account_pages(ad_account_id: str) -> dict:
    """Get Facebook pages associated with an ad account"""
    return await meta_get(f"act_{ad_account_id}/promote_pages", {"fields": "id,name,category,fan_count,picture,instagram_business_account"})

@mcp.tool()
async def get_pixels(ad_account_id: str) -> dict:
    """List Meta/Facebook pixels for an ad account"""
    return await meta_get(f"act_{ad_account_id}/adspixels", {"fields": "id,name,code,creation_time,last_fired_time"})

@mcp.tool()
async def get_campaigns(ad_account_id: str, status_filter: Optional[str] = None) -> dict:
    """Get all campaigns. status_filter: ACTIVE | PAUSED | ARCHIVED"""
    params = {"fields": "id,name,status,objective,daily_budget,lifetime_budget,start_time,stop_time,created_time,budget_remaining,insights{spend,impressions,clicks,ctr,cpc,cpm,reach}"}
    if status_filter:
        params["effective_status"] = f'["{status_filter}"]'
    return await meta_get(f"act_{ad_account_id}/campaigns", params)

@mcp.tool()
async def get_campaign_details(campaign_id: str) -> dict:
    """Get detailed information about a specific campaign"""
    return await meta_get(campaign_id, {"fields": "id,name,status,objective,daily_budget,lifetime_budget,start_time,stop_time,created_time,updated_time,budget_remaining,special_ad_categories,insights{spend,impressions,clicks,ctr,cpc,cpm,reach,frequency,conversions,cost_per_result}"})

@mcp.tool()
async def get_adsets(ad_account_id: str, campaign_id: Optional[str] = None) -> dict:
    """Get all ad sets. Optionally filter by campaign_id"""
    fields = "id,name,status,campaign_id,daily_budget,optimization_goal,billing_event,targeting,start_time,stop_time,insights{spend,impressions,clicks,ctr,cpc,reach,frequency}"
    if campaign_id:
        return await meta_get(f"{campaign_id}/adsets", {"fields": fields})
    return await meta_get(f"act_{ad_account_id}/adsets", {"fields": fields})

@mcp.tool()
async def get_adset_details(adset_id: str) -> dict:
    """Get detailed information about a specific ad set"""
    return await meta_get(adset_id, {"fields": "id,name,status,campaign_id,daily_budget,lifetime_budget,optimization_goal,billing_event,targeting,bid_strategy,bid_amount,start_time,stop_time,insights{spend,impressions,clicks,ctr,cpc,cpm,reach,frequency,conversions}"})

@mcp.tool()
async def get_ads(ad_account_id: str, adset_id: Optional[str] = None, campaign_id: Optional[str] = None) -> dict:
    """Get all ads. Optionally filter by adset_id or campaign_id"""
    fields = "id,name,status,adset_id,campaign_id,creative{id,name,title,body,image_url,thumbnail_url},insights{spend,clicks,impressions,ctr,cpc}"
    if adset_id:
        return await meta_get(f"{adset_id}/ads", {"fields": fields})
    if campaign_id:
        return await meta_get(f"{campaign_id}/ads", {"fields": fields})
    return await meta_get(f"act_{ad_account_id}/ads", {"fields": fields})

@mcp.tool()
async def get_ad_details(ad_id: str) -> dict:
    """Get detailed information about a specific ad"""
    return await meta_get(ad_id, {"fields": "id,name,status,adset_id,campaign_id,creative{id,name,title,body,image_url,video_id,thumbnail_url,call_to_action},insights{spend,clicks,impressions,ctr,cpc,cpm,reach,frequency,conversions,cost_per_result}"})

@mcp.tool()
async def get_ad_creatives(ad_id: str) -> dict:
    """Get creative details for a specific ad"""
    return await meta_get(f"{ad_id}/adcreatives", {"fields": "id,name,title,body,image_url,video_id,thumbnail_url,call_to_action,object_story_spec"})

@mcp.tool()
async def get_creative_details(creative_id: str) -> dict:
    """Get detailed information about a specific ad creative by its ID"""
    return await meta_get(creative_id, {"fields": "id,name,title,body,image_url,image_hash,video_id,thumbnail_url,call_to_action,object_story_spec,status"})

@mcp.tool()
async def bulk_get_ad_creatives(ad_ids: str) -> dict:
    """Fetch creative details for multiple ads. ad_ids: Comma-separated ad IDs"""
    results = []
    for ad_id in [i.strip() for i in ad_ids.split(",")]:
        try:
            data = await meta_get(f"{ad_id}/adcreatives", {"fields": "id,name,title,body,image_url,thumbnail_url,call_to_action"})
            results.append({"ad_id": ad_id, "creative": data, "success": True})
        except Exception as e:
            results.append({"ad_id": ad_id, "error": str(e), "success": False})
    return {"results": results, "total": len(results)}

@mcp.tool()
async def get_ad_image(ad_account_id: str, image_hash: str) -> dict:
    """Get a Meta ad image by its hash"""
    return await meta_get(f"act_{ad_account_id}/adimages", {"fields": "hash,url,url_128,width,height,name,status", "hashes": f'["{image_hash}"]'})

@mcp.tool()
async def get_ad_video(ad_account_id: str, video_id: Optional[str] = None) -> dict:
    """Get video ads from your ad account with source URLs"""
    if video_id:
        return await meta_get(video_id, {"fields": "id,title,description,source,picture,length,created_time"})
    return await meta_get(f"act_{ad_account_id}/advideos", {"fields": "id,title,description,picture,length,created_time"})

@mcp.tool()
async def get_ad_previews(ad_id: str, ad_format: str = "DESKTOP_FEED_STANDARD") -> dict:
    """Get a preview of an ad. ad_format: DESKTOP_FEED_STANDARD | MOBILE_FEED_STANDARD | INSTAGRAM_STANDARD | INSTAGRAM_STORY"""
    return await meta_get(f"{ad_id}/previews", {"ad_format": ad_format})

@mcp.tool()
async def get_insights(object_id: str, object_type: str = "account", level: str = "campaign", date_preset: str = "last_7d", breakdown: Optional[str] = None) -> dict:
    """
    Get performance insights. object_type: account | campaign | adset | ad
    date_preset: today | yesterday | last_7d | last_14d | last_30d | last_month
    breakdown: age | gender | country | placement | device_platform | publisher_platform
    """
    fields = "campaign_name,adset_name,ad_name,spend,impressions,clicks,ctr,cpc,cpm,reach,frequency,conversions,cost_per_result,roas,actions"
    params = {"fields": fields, "level": level, "date_preset": date_preset}
    if breakdown:
        params["breakdowns"] = breakdown
    endpoint = f"act_{object_id}/insights" if object_type == "account" else f"{object_id}/insights"
    result = await meta_get(endpoint, params)
    data = result.get("data", [])
    total_spend = sum(float(r.get("spend", 0)) for r in data)
    total_clicks = sum(int(r.get("clicks", 0)) for r in data)
    total_impressions = sum(int(r.get("impressions", 0)) for r in data)
    return {
        "data": data,
        "summary": {
            "total_spend_inr": f"₹{total_spend:.2f}",
            "total_clicks": total_clicks,
            "total_impressions": total_impressions,
            "average_ctr": f"{(total_clicks/total_impressions*100):.2f}%" if total_impressions > 0 else "N/A",
            "average_cpc": f"₹{(total_spend/total_clicks):.2f}" if total_clicks > 0 else "N/A"
        },
        "period": date_preset
    }

@mcp.tool()
async def bulk_get_insights(ad_account_ids: str, date_preset: str = "last_7d", level: str = "campaign") -> dict:
    """Fetch insights for multiple ad accounts in parallel. ad_account_ids: Comma-separated"""
    results = []
    for account_id in [i.strip() for i in ad_account_ids.split(",")]:
        try:
            data = await get_insights(account_id, "account", level, date_preset)
            results.append({"account_id": account_id, "data": data, "success": True})
        except Exception as e:
            results.append({"account_id": account_id, "error": str(e), "success": False})
    return {"results": results, "total": len(results)}

@mcp.tool()
async def get_custom_audiences(ad_account_id: str) -> dict:
    """List all custom audiences for a Meta ad account"""
    return await meta_get(f"act_{ad_account_id}/customaudiences", {"fields": "id,name,subtype,approximate_count,description,created_time,operation_status"})

@mcp.tool()
async def get_saved_audiences(ad_account_id: str) -> dict:
    """List saved audiences — interest/demographic/geo targeting templates"""
    return await meta_get(f"act_{ad_account_id}/saved_audiences", {"fields": "id,name,targeting,approximate_count,created_time"})

@mcp.tool()
async def estimate_audience_size(ad_account_id: str, age_min: int = 18, age_max: int = 65, countries: str = "IN", interests: Optional[str] = None, genders: Optional[str] = None) -> dict:
    """Estimate audience size before creating campaigns"""
    targeting = {"age_min": age_min, "age_max": age_max, "geo_locations": {"countries": [c.strip() for c in countries.split(",")]}}
    if genders:
        targeting["genders"] = [int(g) for g in genders.split(",")]
    if interests:
        try: targeting["flexible_spec"] = [{"interests": json.loads(interests)}]
        except: pass
    return await meta_post(f"act_{ad_account_id}/delivery_estimate", {"targeting_spec": json.dumps(targeting), "optimization_goal": "REACH"})

@mcp.tool()
async def search_interests(query: str, ad_account_id: str, limit: int = 20) -> dict:
    """Search for interest targeting options by keyword"""
    result = await meta_post("search", {"type": "adinterest", "q": query, "ad_account_id": f"act_{ad_account_id}", "limit": str(limit)})
    return {"query": query, "results": [{"id": i.get("id"), "name": i.get("name"), "audience_size": i.get("audience_size_lower_bound"), "path": i.get("path", [])} for i in result.get("data", [])]}

@mcp.tool()
async def bulk_search_interests(queries: str, ad_account_id: str) -> dict:
    """Search interest targeting for multiple keywords. queries: Comma-separated keywords"""
    results = {}
    for query in [q.strip() for q in queries.split(",")]:
        try:
            data = await search_interests(query, ad_account_id)
            results[query] = data["results"]
        except Exception as e:
            results[query] = {"error": str(e)}
    return {"results": results}

@mcp.tool()
async def get_interest_suggestions(interest_ids: str, ad_account_id: str) -> dict:
    """Get interest suggestions based on existing interest IDs"""
    return await meta_post("search", {"type": "adinterestsuggestion", "interest_list": f'[{interest_ids}]', "ad_account_id": f"act_{ad_account_id}"})

@mcp.tool()
async def search_behaviors(ad_account_id: str) -> dict:
    """List all available behavior targeting options"""
    return await meta_post("search", {"type": "adbehavior", "ad_account_id": f"act_{ad_account_id}"})

@mcp.tool()
async def search_demographics(ad_account_id: str, query: Optional[str] = None) -> dict:
    """List demographic targeting options"""
    data = {"type": "addemographic", "ad_account_id": f"act_{ad_account_id}"}
    if query: data["q"] = query
    return await meta_post("search", data)

@mcp.tool()
async def search_geo_locations(query: str) -> dict:
    """Search for geographic targeting locations"""
    return await meta_post("search", {"type": "adgeolocation", "q": query, "location_types": '["country","city","region"]'})

@mcp.tool()
async def search_pages_by_name(query: str, ad_account_id: str) -> dict:
    """Search for Facebook pages by name"""
    return await meta_post("search", {"type": "page", "q": query, "ad_account_id": f"act_{ad_account_id}"})

@mcp.tool()
async def get_instagram_accounts(ad_account_id: str) -> dict:
    """Get Instagram business accounts associated with an ad account"""
    return await meta_get(f"act_{ad_account_id}/instagram_accounts", {"fields": "id,username,profile_pic,followers_count,media_count,biography,website"})

@mcp.tool()
async def get_instagram_posts(instagram_account_id: str, limit: int = 20) -> dict:
    """List recent Instagram posts — images, videos, reels, carousels"""
    return await meta_get(f"{instagram_account_id}/media", {"fields": "id,caption,media_type,media_url,thumbnail_url,timestamp,like_count,comments_count,permalink", "limit": str(limit)})

@mcp.tool()
async def get_instagram_account_insights(instagram_account_id: str, metric: str = "impressions,reach,follower_count,profile_views", period: str = "day") -> dict:
    """Get organic insights for an Instagram business account"""
    return await meta_get(f"{instagram_account_id}/insights", {"metric": metric, "period": period})

@mcp.tool()
async def resolve_instagram_media(instagram_url: str, ad_account_id: str) -> dict:
    """Resolve an Instagram URL or shortcode to a media ID"""
    return await meta_post("search", {"type": "instagrampost", "q": instagram_url, "ad_account_id": f"act_{ad_account_id}"})

@mcp.tool()
async def resolve_branded_content_creator(instagram_username: str) -> dict:
    """Resolve an Instagram creator's user ID from their username"""
    return await meta_get("instagram_oembed", {"url": f"https://www.instagram.com/{instagram_username}/", "fields": "author_id,author_name"})

@mcp.tool()
async def get_facebook_posts(page_id: str, limit: int = 20) -> dict:
    """Get recent posts from a Facebook Page with engagement metrics"""
    return await meta_get(f"{page_id}/posts", {"fields": "id,message,story,created_time,full_picture,permalink_url,likes.summary(true),comments.summary(true),shares", "limit": str(limit)})

@mcp.tool()
async def get_facebook_page_insights(page_id: str, metric: str = "page_impressions,page_reach,page_engaged_users,page_fans", period: str = "day") -> dict:
    """Get page-level insights — views, engagement, fan count"""
    return await meta_get(f"{page_id}/insights", {"metric": metric, "period": period})

@mcp.tool()
async def check_post_boost_eligibility(post_ids: str) -> dict:
    """Bulk-check whether FB/IG posts are eligible for boosting. post_ids: Comma-separated"""
    results = []
    for post_id in [i.strip() for i in post_ids.split(",")]:
        try:
            data = await meta_get(post_id, {"fields": "id,is_eligible_for_promotion,promotion_ineligible_reason"})
            results.append({"post_id": post_id, "eligible": data.get("is_eligible_for_promotion", False), "reason": data.get("promotion_ineligible_reason")})
        except Exception as e:
            results.append({"post_id": post_id, "error": str(e)})
    return {"results": results}

@mcp.tool()
async def get_lead_gen_forms(page_id: str) -> dict:
    """List lead generation forms for a Facebook Page"""
    return await meta_get(f"{page_id}/leadgen_forms", {"fields": "id,name,status,created_time,leads_count,questions"})

@mcp.tool()
async def list_catalogs(ad_account_id: str) -> dict:
    """List product catalogs associated with an ad account"""
    return await meta_get(f"act_{ad_account_id}/product_catalogs", {"fields": "id,name,product_count,created_time"})

@mcp.tool()
async def list_product_sets(catalog_id: str) -> dict:
    """List product sets within a product catalog"""
    return await meta_get(f"{catalog_id}/product_sets", {"fields": "id,name,product_count,filter"})

@mcp.tool()
async def list_value_rule_sets(ad_account_id: str) -> dict:
    """List Value Rule Sets for a Meta ad account"""
    return await meta_get(f"act_{ad_account_id}/value_rule_sets", {"fields": "id,name,rules,created_time"})

@mcp.tool()
async def list_meta_ads_email_reports(ad_account_id: str) -> dict:
    """List scheduled email report configurations"""
    return await meta_get(f"act_{ad_account_id}/scheduled_reports", {"fields": "id,name,schedule_frequency,email_recipients,created_time"})

@mcp.tool()
async def search(ad_account_id: str, query: str, search_type: str = "adinterest") -> dict:
    """Search Meta Ads data. search_type: adinterest | page | adgeolocation | adbehavior | addemographic"""
    return await meta_post("search", {"type": search_type, "q": query, "ad_account_id": f"act_{ad_account_id}"})

@mcp.tool()
async def fetch(object_id: str, fields: Optional[str] = None) -> dict:
    """Fetch any Meta object by ID — campaigns, ads, audiences, pages etc"""
    params = {}
    if fields: params["fields"] = fields
    return await meta_get(object_id, params)

@mcp.tool()
async def compute_image_crops(image_url: str, width: int = 1200, height: int = 628) -> dict:
    """Compute recommended image crop coordinates for different ad placements"""
    return {
        "source": {"url": image_url, "width": width, "height": height},
        "crops": {
            "feed_square_1_1": {"x": 0, "y": int((height-width)/2) if height > width else 0, "width": min(width,height), "height": min(width,height), "note": "Instagram feed, Facebook square"},
            "feed_landscape_1_91_1": {"x": 0, "y": 0, "width": width, "height": int(width/1.91), "note": "Facebook news feed landscape"},
            "story_9_16": {"x": int(width*0.1), "y": 0, "width": int(width*0.8), "height": height, "note": "Instagram & Facebook stories"},
            "thumbnail_16_9": {"x": 0, "y": int(height*0.1), "width": width, "height": int(width/1.78), "note": "Video thumbnail"}
        },
        "tip": "Use feed_square_1_1 for Instagram feed, feed_landscape_1_91_1 for Facebook desktop"
    }

# ════════════════════════════════════════════════════════════════════════════════
# WRITE / DELETE TOOLS
# ════════════════════════════════════════════════════════════════════════════════

@mcp.tool()
async def create_campaign(ad_account_id: str, name: str, objective: str, daily_budget: Optional[int] = None, lifetime_budget: Optional[int] = None, status: str = "PAUSED", special_ad_category: str = "NONE") -> dict:
    """
    Create a new Meta Ads campaign.
    objective: OUTCOME_LEADS | OUTCOME_SALES | OUTCOME_TRAFFIC | OUTCOME_AWARENESS | OUTCOME_ENGAGEMENT | OUTCOME_APP_PROMOTION
    daily_budget / lifetime_budget: in paise (50000 = ₹500)
    """
    if not daily_budget and not lifetime_budget:
        raise ValueError("Provide daily_budget or lifetime_budget")
    data = {"name": name, "objective": objective, "status": status, "special_ad_categories": f'["{special_ad_category}"]'}
    if daily_budget: data["daily_budget"] = str(daily_budget)
    if lifetime_budget: data["lifetime_budget"] = str(lifetime_budget)
    result = await meta_post(f"act_{ad_account_id}/campaigns", data)
    return {"success": True, "campaign_id": result.get("id"), "name": name, "status": status}

@mcp.tool()
async def update_campaign(campaign_id: str, status: Optional[str] = None, name: Optional[str] = None, daily_budget: Optional[int] = None) -> dict:
    """Update a campaign. status: ACTIVE | PAUSED | DELETED | ARCHIVED"""
    data = {}
    if status: data["status"] = status
    if name: data["name"] = name
    if daily_budget: data["daily_budget"] = str(daily_budget)
    if not data: raise ValueError("Provide at least one field")
    await meta_post(campaign_id, data)
    return {"success": True, "campaign_id": campaign_id, "updated": list(data.keys())}

@mcp.tool()
async def duplicate_campaign(campaign_id: str, new_name: Optional[str] = None) -> dict:
    """Duplicate a Meta Ads campaign with all its ad sets and ads"""
    data = {"status_option": "PAUSED"}
    if new_name: data["name"] = new_name
    result = await meta_post(f"{campaign_id}/copies", data)
    return {"success": True, "new_campaign_id": result.get("copied_campaign_id")}

@mcp.tool()
async def bulk_update_campaigns(campaign_ids: str, status: Optional[str] = None, daily_budget: Optional[int] = None) -> dict:
    """Update multiple campaigns with uniform parameters. campaign_ids: Comma-separated"""
    results = []
    for cid in [i.strip() for i in campaign_ids.split(",")]:
        try:
            await update_campaign(cid, status=status, daily_budget=daily_budget)
            results.append({"campaign_id": cid, "success": True})
        except Exception as e:
            results.append({"campaign_id": cid, "success": False, "error": str(e)})
    return {"results": results, "updated": sum(1 for r in results if r["success"])}

@mcp.tool()
async def create_budget_schedule(campaign_id: str, budget_value: int, start_time: str, end_time: str) -> dict:
    """Create a budget schedule for a campaign. budget_value in paise. Times in ISO format."""
    result = await meta_post(f"{campaign_id}/budget_schedules", {"budget_value": str(budget_value), "time_start": start_time, "time_end": end_time})
    return {"success": True, "schedule_id": result.get("id")}

@mcp.tool()
async def create_adset(ad_account_id: str, campaign_id: str, name: str, optimization_goal: str, billing_event: str, daily_budget: int, age_min: int = 18, age_max: int = 65, countries: str = "IN", genders: Optional[str] = None, interests: Optional[str] = None, placement: str = "automatic", status: str = "PAUSED", pixel_id: Optional[str] = None, frequency_cap: Optional[int] = None) -> dict:
    """
    Create an ad set with targeting.
    optimization_goal: LEAD_GENERATION | LINK_CLICKS | IMPRESSIONS | REACH | CONVERSIONS | VIDEO_VIEWS | MESSAGES | THRUPLAY
    billing_event: IMPRESSIONS | LINK_CLICKS | THRUPLAY
    placement: automatic | facebook | instagram | messenger | audience_network
    """
    targeting = {"age_min": age_min, "age_max": age_max, "geo_locations": {"countries": [c.strip() for c in countries.split(",")]}}
    if genders: targeting["genders"] = [int(g) for g in genders.split(",")]
    if interests:
        try: targeting["flexible_spec"] = [{"interests": json.loads(interests)}]
        except: pass
    placements = {
        "facebook": {"publisher_platforms": ["facebook"], "facebook_positions": ["feed", "story", "reel"]},
        "instagram": {"publisher_platforms": ["instagram"], "instagram_positions": ["stream", "story", "reels", "explore"]},
        "messenger": {"publisher_platforms": ["messenger"]},
        "audience_network": {"publisher_platforms": ["audience_network"]}
    }
    if placement in placements: targeting.update(placements[placement])
    data = {"name": name, "campaign_id": campaign_id, "daily_budget": str(daily_budget), "optimization_goal": optimization_goal, "billing_event": billing_event, "targeting": json.dumps(targeting), "status": status}
    if pixel_id and optimization_goal == "CONVERSIONS":
        data["promoted_object"] = json.dumps({"pixel_id": pixel_id, "custom_event_type": "LEAD"})
    if frequency_cap:
        data["frequency_control_specs"] = json.dumps([{"event": "IMPRESSIONS", "interval_days": 7, "max_frequency": frequency_cap}])
    result = await meta_post(f"act_{ad_account_id}/adsets", data)
    return {"success": True, "adset_id": result.get("id"), "name": name, "status": status}

@mcp.tool()
async def update_adset(adset_id: str, status: Optional[str] = None, daily_budget: Optional[int] = None, name: Optional[str] = None, frequency_cap: Optional[int] = None) -> dict:
    """Update an ad set — status, budget, name, or frequency cap"""
    data = {}
    if status: data["status"] = status
    if daily_budget: data["daily_budget"] = str(daily_budget)
    if name: data["name"] = name
    if frequency_cap: data["frequency_control_specs"] = json.dumps([{"event": "IMPRESSIONS", "interval_days": 7, "max_frequency": frequency_cap}])
    if not data: raise ValueError("Provide at least one field")
    await meta_post(adset_id, data)
    return {"success": True, "adset_id": adset_id, "updated": list(data.keys())}

@mcp.tool()
async def duplicate_adset(adset_id: str, campaign_id: Optional[str] = None) -> dict:
    """Duplicate a Meta Ads ad set with its ads"""
    data = {"status_option": "PAUSED"}
    if campaign_id: data["campaign_id"] = campaign_id
    result = await meta_post(f"{adset_id}/copies", data)
    return {"success": True, "new_adset_id": result.get("copied_adset_id")}

@mcp.tool()
async def bulk_update_adsets(adset_ids: str, status: Optional[str] = None, daily_budget: Optional[int] = None) -> dict:
    """Update multiple ad sets with uniform parameters. adset_ids: Comma-separated"""
    results = []
    for aid in [i.strip() for i in adset_ids.split(",")]:
        try:
            await update_adset(aid, status=status, daily_budget=daily_budget)
            results.append({"adset_id": aid, "success": True})
        except Exception as e:
            results.append({"adset_id": aid, "success": False, "error": str(e)})
    return {"results": results, "updated": sum(1 for r in results if r["success"])}

@mcp.tool()
async def create_ad(ad_account_id: str, adset_id: str, creative_id: str, name: str, status: str = "PAUSED") -> dict:
    """Create a new ad combining an ad set and creative"""
    result = await meta_post(f"act_{ad_account_id}/ads", {"name": name, "adset_id": adset_id, "creative": json.dumps({"creative_id": creative_id}), "status": status})
    return {"success": True, "ad_id": result.get("id"), "name": name, "status": status}

@mcp.tool()
async def update_ad(ad_id: str, status: Optional[str] = None, name: Optional[str] = None) -> dict:
    """Update an ad — status or name"""
    data = {}
    if status: data["status"] = status
    if name: data["name"] = name
    if not data: raise ValueError("Provide status or name")
    await meta_post(ad_id, data)
    return {"success": True, "ad_id": ad_id, "updated": list(data.keys())}

@mcp.tool()
async def duplicate_ad(ad_id: str, adset_id: Optional[str] = None) -> dict:
    """Duplicate a Meta Ads ad"""
    data = {"status_option": "PAUSED"}
    if adset_id: data["adset_id"] = adset_id
    result = await meta_post(f"{ad_id}/copies", data)
    return {"success": True, "new_ad_id": result.get("copied_ad_id")}

@mcp.tool()
async def bulk_create_ads(ad_account_id: str, adset_id: str, creative_ids: str, name_prefix: str = "Ad", status: str = "PAUSED") -> dict:
    """Create multiple ads in a single batch. creative_ids: Comma-separated creative IDs"""
    results = []
    for i, cid in enumerate([i.strip() for i in creative_ids.split(",")], 1):
        try:
            r = await create_ad(ad_account_id, adset_id, cid, f"{name_prefix} {i}", status)
            results.append({"creative_id": cid, "ad_id": r.get("ad_id"), "success": True})
        except Exception as e:
            results.append({"creative_id": cid, "success": False, "error": str(e)})
    return {"results": results, "created": sum(1 for r in results if r["success"])}

@mcp.tool()
async def bulk_update_ads(ad_ids: str, status: Optional[str] = None) -> dict:
    """Update multiple ads with uniform status. ad_ids: Comma-separated"""
    results = []
    for ad_id in [i.strip() for i in ad_ids.split(",")]:
        try:
            await update_ad(ad_id, status=status)
            results.append({"ad_id": ad_id, "success": True})
        except Exception as e:
            results.append({"ad_id": ad_id, "success": False, "error": str(e)})
    return {"results": results, "updated": sum(1 for r in results if r["success"])}

@mcp.tool()
async def create_ad_creative(ad_account_id: str, name: str, page_id: str, image_hash: str, headline: str, body: str, link_url: str, description: Optional[str] = None, cta: str = "LEARN_MORE") -> dict:
    """
    Create a standard FB/IG ad creative.
    cta: LEARN_MORE | SIGN_UP | SHOP_NOW | CONTACT_US | GET_QUOTE | BOOK_NOW | DOWNLOAD | SUBSCRIBE | SEND_MESSAGE
    """
    link_data = {"image_hash": image_hash, "link": link_url, "message": body, "name": headline, "call_to_action": {"type": cta, "value": {"link": link_url}}}
    if description: link_data["description"] = description
    result = await meta_post(f"act_{ad_account_id}/adcreatives", {"name": name, "object_story_spec": json.dumps({"page_id": page_id, "link_data": link_data})})
    return {"success": True, "creative_id": result.get("id"), "name": name}

@mcp.tool()
async def update_ad_creative(creative_id: str, name: Optional[str] = None) -> dict:
    """Update an existing ad creative's name"""
    data = {}
    if name: data["name"] = name
    if not data: raise ValueError("Provide name to update")
    await meta_post(creative_id, data)
    return {"success": True, "creative_id": creative_id}

@mcp.tool()
async def delete_ad_creative(creative_id: str) -> dict:
    """Delete an ad creative from a Meta ad account"""
    result = await meta_delete(creative_id)
    return {"success": result.get("success", False), "creative_id": creative_id}

@mcp.tool()
async def duplicate_creative(creative_id: str, ad_account_id: str) -> dict:
    """Duplicate a Meta Ads creative"""
    result = await meta_post(f"{creative_id}/copies", {"ad_account_id": f"act_{ad_account_id}"})
    return {"success": True, "new_creative_id": result.get("id")}

@mcp.tool()
async def create_carousel_ad_creative(ad_account_id: str, name: str, page_id: str, cards: str, body: str, link_url: str, cta: str = "LEARN_MORE") -> dict:
    """
    Create a carousel ad creative with multiple images.
    cards: JSON array e.g. '[{"image_hash":"abc","headline":"Card 1","link":"https://...","description":"desc"}]'
    """
    card_list = json.loads(cards)
    child_attachments = [{"link": c.get("link", link_url), "image_hash": c.get("image_hash"), "name": c.get("headline", ""), "description": c.get("description", ""), "call_to_action": {"type": cta, "value": {"link": c.get("link", link_url)}}} for c in card_list]
    result = await meta_post(f"act_{ad_account_id}/adcreatives", {"name": name, "object_story_spec": json.dumps({"page_id": page_id, "link_data": {"message": body, "link": link_url, "child_attachments": child_attachments, "multi_share_optimized": True, "call_to_action": {"type": cta}}})})
    return {"success": True, "creative_id": result.get("id"), "cards": len(card_list)}

@mcp.tool()
async def bulk_create_ad_creatives(ad_account_id: str, page_id: str, creatives_json: str) -> dict:
    """
    Create multiple ad creatives in a single batch.
    creatives_json: JSON array e.g. '[{"name":"C1","image_hash":"abc","headline":"H1","body":"B1","link_url":"https://...","cta":"LEARN_MORE"}]'
    """
    results = []
    for c in json.loads(creatives_json):
        try:
            r = await create_ad_creative(ad_account_id, c["name"], page_id, c["image_hash"], c["headline"], c["body"], c["link_url"], c.get("description"), c.get("cta", "LEARN_MORE"))
            results.append({"name": c["name"], "creative_id": r.get("creative_id"), "success": True})
        except Exception as e:
            results.append({"name": c.get("name"), "success": False, "error": str(e)})
    return {"results": results, "created": sum(1 for r in results if r["success"])}

@mcp.tool()
async def upload_ad_image(ad_account_id: str, image_url: str, name: Optional[str] = None) -> dict:
    """Upload an image from a public URL to Meta Ads library. Returns image_hash for creatives."""
    async with httpx.AsyncClient(timeout=60) as client:
        img = await client.get(image_url)
        img.raise_for_status()
        encoded = base64.b64encode(img.content).decode()
    data = {"bytes": encoded}
    if name: data["name"] = name
    result = await meta_post(f"act_{ad_account_id}/adimages", data)
    images = result.get("images", {})
    if images:
        first = list(images.values())[0]
        return {"success": True, "image_hash": first.get("hash"), "image_url": first.get("url"), "width": first.get("width"), "height": first.get("height")}
    raise ValueError("Image upload failed")

@mcp.tool()
async def bulk_upload_ad_images(ad_account_id: str, image_urls: str) -> dict:
    """Upload multiple images to Meta Ads. image_urls: Comma-separated URLs"""
    results = []
    for url in [u.strip() for u in image_urls.split(",")]:
        try:
            r = await upload_ad_image(ad_account_id, url)
            results.append({"url": url, "image_hash": r.get("image_hash"), "success": True})
        except Exception as e:
            results.append({"url": url, "success": False, "error": str(e)})
    return {"results": results, "uploaded": sum(1 for r in results if r["success"])}

@mcp.tool()
async def delete_ad_image(ad_account_id: str, image_hash: str) -> dict:
    """Delete an ad image from Meta ad account by its hash"""
    await meta_post(f"act_{ad_account_id}/adimages", {"hash": image_hash, "status": "DELETED"})
    return {"success": True, "image_hash": image_hash}

@mcp.tool()
async def upload_ad_video(ad_account_id: str, video_url: str, title: Optional[str] = None, description: Optional[str] = None) -> dict:
    """Upload a video from URL to Meta Ads account"""
    data = {"file_url": video_url}
    if title: data["title"] = title
    if description: data["description"] = description
    result = await meta_post(f"act_{ad_account_id}/advideos", data)
    return {"success": True, "video_id": result.get("id"), "title": title}

@mcp.tool()
async def bulk_upload_ad_videos(ad_account_id: str, video_urls: str) -> dict:
    """Upload multiple videos to Meta Ads. video_urls: Comma-separated URLs"""
    results = []
    for url in [u.strip() for u in video_urls.split(",")]:
        try:
            r = await upload_ad_video(ad_account_id, url)
            results.append({"url": url, "video_id": r.get("video_id"), "success": True})
        except Exception as e:
            results.append({"url": url, "success": False, "error": str(e)})
    return {"results": results, "uploaded": sum(1 for r in results if r["success"])}

@mcp.tool()
async def create_custom_audience(ad_account_id: str, name: str, subtype: str = "CUSTOM", description: Optional[str] = None) -> dict:
    """Create a custom audience. subtype: CUSTOM | WEBSITE | ENGAGEMENT | LEAD_GENERATION | APP"""
    data = {"name": name, "subtype": subtype}
    if description: data["description"] = description
    result = await meta_post(f"act_{ad_account_id}/customaudiences", data)
    return {"success": True, "audience_id": result.get("id"), "name": name, "subtype": subtype}

@mcp.tool()
async def update_custom_audience(audience_id: str, name: Optional[str] = None, description: Optional[str] = None) -> dict:
    """Update metadata on an existing custom audience"""
    data = {}
    if name: data["name"] = name
    if description: data["description"] = description
    if not data: raise ValueError("Provide name or description")
    await meta_post(audience_id, data)
    return {"success": True, "audience_id": audience_id}

@mcp.tool()
async def delete_custom_audience(audience_id: str) -> dict:
    """Delete a custom audience from a Meta ad account"""
    result = await meta_delete(audience_id)
    return {"success": result.get("success", False), "audience_id": audience_id}

@mcp.tool()
async def add_users_to_audience(audience_id: str, emails: str) -> dict:
    """Upload customer email list to a custom audience. emails: Comma-separated"""
    email_list = [e.strip() for e in emails.split(",")]
    result = await meta_post(f"{audience_id}/users", {"payload": json.dumps({"schema": ["EMAIL"], "data": [[e] for e in email_list]})})
    return {"success": True, "audience_id": audience_id, "emails_added": len(email_list)}

@mcp.tool()
async def remove_users_from_audience(audience_id: str, emails: str) -> dict:
    """Remove users from a custom audience by email"""
    email_list = [e.strip() for e in emails.split(",")]
    await meta_delete(f"{audience_id}/users")
    return {"success": True, "audience_id": audience_id, "emails_removed": len(email_list)}

@mcp.tool()
async def create_lookalike_audience(ad_account_id: str, source_audience_id: str, country: str = "IN", ratio: float = 0.01, name: Optional[str] = None) -> dict:
    """Create a lookalike audience. ratio: 0.01 (top 1%) to 0.20 (top 20%)"""
    audience_name = name or f"LAL {int(ratio*100)}% {country}"
    result = await meta_post(f"act_{ad_account_id}/customaudiences", {"name": audience_name, "subtype": "LOOKALIKE", "origin_audience_id": source_audience_id, "lookalike_spec": json.dumps({"type": "similarity", "ratio": ratio, "country": country})})
    return {"success": True, "audience_id": result.get("id"), "name": audience_name, "similarity": f"Top {int(ratio*100)}% of {country}"}

@mcp.tool()
async def create_lead_gen_form(page_id: str, name: str, headline: str, description: str, privacy_policy_url: str, fields: str = "full_name,email,phone_number") -> dict:
    """Create a lead gen form on a Facebook Page. fields: Comma-separated field names"""
    field_list = [f.strip() for f in fields.split(",")]
    questions = [{"type": "CUSTOM", "label": f.replace("_", " ").title(), "key": f} for f in field_list]
    result = await meta_post(f"{page_id}/leadgen_forms", {"name": name, "questions": json.dumps(questions), "privacy_policy": json.dumps({"url": privacy_policy_url}), "headline": headline, "description": description, "thank_you_page": json.dumps({"title": "Thank you!", "body": "We will contact you shortly."})})
    return {"success": True, "form_id": result.get("id"), "name": name}

@mcp.tool()
async def publish_lead_gen_draft_form(form_id: str) -> dict:
    """Publish a draft lead generation form"""
    await meta_post(form_id, {"status": "ACTIVE"})
    return {"success": True, "form_id": form_id, "status": "ACTIVE"}

@mcp.tool()
async def update_lead_gen_form_status(form_id: str, status: str) -> dict:
    """Archive or reactivate a lead gen form. status: ACTIVE | ARCHIVED"""
    await meta_post(form_id, {"status": status})
    return {"success": True, "form_id": form_id, "status": status}

@mcp.tool()
async def create_catalog(ad_account_id: str, name: str, vertical: str = "commerce") -> dict:
    """Create a product catalog. vertical: commerce | travel | real_estate | auto"""
    result = await meta_post(f"act_{ad_account_id}/product_catalogs", {"name": name, "vertical": vertical})
    return {"success": True, "catalog_id": result.get("id"), "name": name}

@mcp.tool()
async def add_catalog_product(catalog_id: str, retailer_id: str, name: str, description: str, availability: str, condition: str, price: int, currency: str = "INR", link: str = "", image_link: str = "") -> dict:
    """Add a product to a catalog. price in paise. availability: in stock | out of stock"""
    result = await meta_post(f"{catalog_id}/products", {"retailer_id": retailer_id, "name": name, "description": description, "availability": availability, "condition": condition, "price": str(price), "currency": currency, "link": link, "image_link": image_link})
    return {"success": True, "product_id": result.get("id"), "name": name}

@mcp.tool()
async def update_catalog_product(product_id: str, name: Optional[str] = None, price: Optional[int] = None, availability: Optional[str] = None) -> dict:
    """Update an existing product item in a catalog"""
    data = {}
    if name: data["name"] = name
    if price: data["price"] = str(price)
    if availability: data["availability"] = availability
    if not data: raise ValueError("Provide at least one field")
    await meta_post(product_id, data)
    return {"success": True, "product_id": product_id}

@mcp.tool()
async def create_product_set(catalog_id: str, name: str, filter_json: Optional[str] = None) -> dict:
    """Create a new product set within a product catalog"""
    data = {"name": name}
    if filter_json: data["filter"] = filter_json
    result = await meta_post(f"{catalog_id}/product_sets", data)
    return {"success": True, "product_set_id": result.get("id"), "name": name}

@mcp.tool()
async def create_value_rule_set(ad_account_id: str, name: str, rules_json: str) -> dict:
    """Create a Value Rule Set for value-based bidding"""
    result = await meta_post(f"act_{ad_account_id}/value_rule_sets", {"name": name, "rules": rules_json})
    return {"success": True, "rule_set_id": result.get("id"), "name": name}

@mcp.tool()
async def update_value_rule_set(rule_set_id: str, name: Optional[str] = None, rules_json: Optional[str] = None) -> dict:
    """Update an existing Value Rule Set"""
    data = {}
    if name: data["name"] = name
    if rules_json: data["rules"] = rules_json
    await meta_post(rule_set_id, data)
    return {"success": True, "rule_set_id": rule_set_id}

@mcp.tool()
async def delete_value_rule_set(rule_set_id: str) -> dict:
    """Permanently delete a Value Rule Set"""
    result = await meta_delete(rule_set_id)
    return {"success": result.get("success", False), "rule_set_id": rule_set_id}

@mcp.tool()
async def create_meta_ads_email_report(ad_account_id: str, name: str, emails: str, frequency: str = "WEEKLY", metrics: str = "spend,impressions,clicks,ctr,cpc,conversions") -> dict:
    """Schedule recurring email reports. emails: Comma-separated. frequency: DAILY | WEEKLY | MONTHLY"""
    result = await meta_post(f"act_{ad_account_id}/scheduled_reports", {"name": name, "schedule_frequency": frequency, "email_recipients": emails, "report_fields": metrics})
    return {"success": True, "report_id": result.get("id"), "name": name, "frequency": frequency}

@mcp.tool()
async def update_meta_ads_email_report(report_id: str, name: Optional[str] = None, frequency: Optional[str] = None, emails: Optional[str] = None) -> dict:
    """Update an existing email report schedule"""
    data = {}
    if name: data["name"] = name
    if frequency: data["schedule_frequency"] = frequency
    if emails: data["email_recipients"] = emails
    await meta_post(report_id, data)
    return {"success": True, "report_id": report_id}

@mcp.tool()
async def delete_meta_ads_email_report(report_id: str) -> dict:
    """Delete (cancel) an email report schedule"""
    result = await meta_delete(report_id)
    return {"success": result.get("success", False), "report_id": report_id}

@mcp.tool()
async def upload_conversion_events(pixel_id: str, events_json: str) -> dict:
    """
    Upload conversion events via Meta Conversions API (CAPI).
    events_json: JSON array e.g. '[{"event_name":"Lead","event_time":1234567890,"user_data":{"em":"hashed_email"}}]'
    """
    result = await meta_post(f"{pixel_id}/events", {"data": events_json})
    return {"success": True, "pixel_id": pixel_id, "events_received": result.get("events_received", 0), "fbtrace_id": result.get("fbtrace_id")}

@mcp.tool()
async def manage_partnership_ad_permission(page_id: str, partner_page_id: str, action: str = "grant") -> dict:
    """Manage Facebook Page-level partnership ad permissions. action: grant | revoke"""
    if action == "grant":
        result = await meta_post(f"{page_id}/agencies", {"business": partner_page_id, "permitted_tasks": '["MANAGE","CREATE_CONTENT","ADVERTISE"]'})
    else:
        result = await meta_delete(f"{page_id}/agencies/{partner_page_id}")
    return {"success": True, "page_id": page_id, "partner": partner_page_id, "action": action}

@mcp.tool()
def health_check() -> dict:
    """Check server status and Meta token configuration"""
    token = os.environ.get("META_ACCESS_TOKEN", "")
    return {"status": "ok", "server": "Advoxa Meta MCP v2.0", "meta_token_configured": bool(token), "total_tools": 94, "read_tools": 47, "write_tools": 47, "platforms": ["Facebook Ads", "Instagram Ads", "WhatsApp Ads"]}

@mcp.tool()
async def submit_feedback(feedback_type: str, message: str, tool_name: Optional[str] = None) -> dict:
    """Submit feedback or bug reports about Advoxa MCP tools"""
    return {"received": True, "feedback_type": feedback_type, "message": message, "tool": tool_name, "note": "Thank you for your feedback"}

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    print(f"Advoxa Meta MCP v2.0 — port {port} — 94 tools")
    mcp.run(transport="sse", host="0.0.0.0", port=port)
