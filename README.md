# Advoxa Meta MCP Server

MCP server for Meta Ads — Facebook, Instagram, WhatsApp.
Part of the Advoxa ad automation platform.

## Tools available

### Campaigns
- `meta_get_ad_accounts` — list all ad accounts
- `meta_get_campaigns` — list campaigns with insights
- `meta_create_campaign` — create new campaign
- `meta_update_campaign` — update status/budget/name
- `meta_duplicate_campaign` — copy a campaign
- `meta_delete_campaign` — delete a campaign

### Ad Sets
- `meta_get_adsets` — list ad sets
- `meta_create_adset` — create with full targeting
- `meta_update_adset` — update status/budget

### Ads + Creatives
- `meta_get_ads` — list ads
- `meta_upload_image` — upload image from URL
- `meta_create_ad_creative` — create FB/IG creative
- `meta_create_whatsapp_ad` — create click-to-WA creative
- `meta_create_ad` — create final ad

### Insights
- `meta_get_insights` — performance data with breakdowns
- `meta_get_account_summary` — account overview

### Audiences
- `meta_get_audiences` — list custom audiences
- `meta_create_custom_audience` — create audience
- `meta_create_lookalike` — create LAL audience
- `meta_search_interests` — find interest targeting IDs

### WhatsApp
- `meta_get_whatsapp_numbers` — list WA numbers
- `meta_create_full_whatsapp_campaign` — full campaign in one call

## Setup

### 1. Get Meta API credentials

1. Go to business.facebook.com
2. Settings → Users → System Users
3. Create a System User with ADMIN role
4. Click "Generate New Token"
5. Select your app
6. Required permissions:
   - ads_management
   - ads_read
   - business_management
   - pages_read_engagement
   - whatsapp_business_management (for WA ads)
7. Copy the token

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Set environment variables

```bash
cp .env.example .env
# Edit .env and add your META_ACCESS_TOKEN
```

### 4. Run locally

```bash
python server.py
```

### 5. Deploy to Railway

1. Push this folder to a GitHub repo
2. Go to railway.app → New Project → Deploy from GitHub
3. Select the repo
4. Add environment variable: META_ACCESS_TOKEN = your_token
5. Railway auto-detects Dockerfile and deploys
6. Copy the Railway URL e.g. https://advoxa-mcp.railway.app

### 6. Connect to Advoxa (Replit)

Add to Replit Secrets:
```
MCP_SERVER_URL = https://advoxa-mcp.railway.app
```

Then in your Advoxa backend:
```javascript
// All campaign publishing goes through the MCP server
const mcpRes = await fetch(`${process.env.MCP_SERVER_URL}/tools/meta_create_campaign`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    ad_account_id: "your_account_id",
    name: campaign.name,
    objective: campaign.objective,
    daily_budget: campaign.budget.daily_inr * 100
  })
});
```

### 7. Connect to Claude Desktop (optional)

Add to claude_desktop_config.json:
```json
{
  "mcpServers": {
    "advoxa-meta": {
      "url": "https://advoxa-mcp.railway.app/sse"
    }
  }
}
```

## Full campaign flow

```
User: "Create a WhatsApp lead gen campaign for my gym in Mumbai"
         ↓
GPT-4o → campaign JSON
         ↓
Pollinations → ad image URL
         ↓
MCP: meta_create_campaign → campaign_id
MCP: meta_create_adset → adset_id (Mumbai targeting)
MCP: meta_upload_image → image_hash
MCP: meta_create_whatsapp_ad → creative_id
MCP: meta_create_ad → ad_id
         ↓
Campaign live on Facebook + Instagram → clicks go to WhatsApp
```
