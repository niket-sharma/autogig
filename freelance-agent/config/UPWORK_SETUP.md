# Upwork API Setup Guide

## Step 1: Create Upwork Developer Account

1. **Go to**: https://www.upwork.com/developer/
2. **Sign in** with your Upwork freelancer account
3. **Navigate to**: My Apps → Create New App

## Step 2: Register Your Application

**Required Information**:
- **App Name**: "OpenClaw Job Scout" (or any name)
- **App Type**: Desktop or Web Application
- **Redirect URI**: `http://localhost:8080/callback` (for OAuth)
- **Permissions Required**:
  - Job Feed (read)
  - Profile (read)
  - Marketplace (read)

## Step 3: Get API Credentials

After creating the app, you'll receive:
- **API Key** (Consumer Key)
- **API Secret** (Consumer Secret)

## Step 4: OAuth Authentication Flow

Upwork uses OAuth 1.0a for authentication. You need to:

1. **Get Request Token**
2. **Authorize via browser** (one-time)
3. **Exchange for Access Token**
4. **Use Access Token** for all API calls

## Step 5: Save Credentials Securely

Create `.env` file in `freelance-agent/` directory:

```bash
# Upwork API Credentials
UPWORK_API_KEY="your_consumer_key_here"
UPWORK_API_SECRET="your_consumer_secret_here"
UPWORK_ACCESS_TOKEN="obtained_after_oauth"
UPWORK_ACCESS_TOKEN_SECRET="obtained_after_oauth"
```

**IMPORTANT**: Add `.env` to `.gitignore`!

## API Endpoints We'll Use

### 1. Job Feed (RSS-style)
```
GET /api/profiles/v2/search/jobs.json
```
**Parameters**:
- `q`: Search query
- `category2`: Category filter
- `budget`: Minimum budget
- `paging`: Pagination

### 2. Job Details
```
GET /api/profiles/v1/jobs/{job_key}.json
```

### 3. Profile (for portfolio matching)
```
GET /api/profiles/v1/me.json
```

## Rate Limits

- **Hourly limit**: 1000 requests
- **Daily limit**: 10,000 requests
- **Recommendation**: Cache results, poll every 30 minutes

## Testing API Access

```bash
# Run test script after setup
python scout/upwork.py --auth
```

## Fallback: RSS Feed (No Auth Required)

Upwork provides an RSS feed for public job search:
```
https://www.upwork.com/ab/feed/jobs/rss?q=python&sort=recency
```

**Limitations**:
- Fewer details than API
- No access to private jobs
- No proposal submission via RSS

We'll use RSS initially, then upgrade to full API access.

## Resources

- [Upwork API Documentation](https://developers.upwork.com/)
- [OAuth 1.0a Guide](https://oauth.net/core/1.0a/)
- [Python Upwork Client](https://github.com/upwork/python-upwork)

---

**Next Steps**:
1. Create app on Upwork Developer portal
2. Add credentials to `.env`
3. Run `python scout/upwork.py --setup` to complete OAuth
4. Test with `python scout/upwork.py --test`
