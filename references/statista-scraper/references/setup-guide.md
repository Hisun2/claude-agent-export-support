# Statista Scraper Setup Guide

## Prerequisites

1. Google Chrome installed
2. Statista account with active subscription
3. Python 3.8+ with required packages

## Chrome Debug Mode Setup

### Windows

Open PowerShell and run:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\chrome_debug_profile"
```

### macOS

```bash
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --user-data-dir="/tmp/chrome_debug_profile"
```

### Linux

```bash
google-chrome --remote-debugging-port=9222 --user-data-dir="/tmp/chrome_debug_profile"
```

## Login to Statista

1. Chrome debug browser will open automatically
2. Navigate to https://www.statista.com
3. Log in with your Statista credentials
4. Keep the browser window open

## Verify Connection

The scraper will connect to `localhost:9222` automatically. Ensure:
- Chrome is running in debug mode
- You are logged into Statista
- No firewall blocks port 9222

## Troubleshooting

### Connection Refused
- Ensure Chrome is running with `--remote-debugging-port=9222`
- Check if another process is using port 9222

### Login Expired
- Re-login to Statista in the debug browser
- Keep the session active

### Data Not Found
- Verify market and region names are correct
- Check if the market/region combination exists on Statista
