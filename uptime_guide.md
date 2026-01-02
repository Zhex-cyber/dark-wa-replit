# 🚀 24/7 UPTIME SETUP FOR REPLIT

## Step 1: Setup UptimeRobot (Free)
1. Go to https://uptimerobot.com
2. Sign up for free account
3. Click "Add New Monitor"
4. Configure:
   - Monitor Type: HTTP(s)
   - Friendly Name: Dark-WA Replit
   - URL: [Your Replit URL] (ends with .repl.co)
   - Monitoring Interval: 5 minutes
5. Click "Create Monitor"

## Step 2: Enable Always-On (Optional)
Replit sometimes sleeps. To prevent this:
1. Keep this browser tab open
2. Use the keep-alive endpoint: /keep-alive
3. UptimeRobot will ping every 5 minutes

## Step 3: Monitor Status
Check service status at: /status

## TROUBLESHOOTING
If Replit goes to sleep:
1. Open your Replit URL in browser
2. Wait 1-2 minutes for services to restart
3. Check status endpoint

## ALTERNATIVE KEEP-ALIVE
Use https://cron-job.org (free) to ping every 5 minutes:
- Create account
- Add new cron job
- URL: [Your Replit URL]/keep-alive
- Schedule: Every 5 minutes