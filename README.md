# Umbrella Advisor

An automated daily weather checker that sends you an email reminder about whether to bring an umbrella. Runs automatically every day at 7 AM using GitHub Actions.

## Features

- Daily weather forecast analysis using OpenWeather One Call API 3.0
- Smart umbrella recommendation based on:
  - Precipitation probability
  - Expected rain/snow volume
  - Weather conditions
- Beautiful HTML email with weather details and temperature info
- Automated delivery via GitHub Actions
- Uses your personal email account (Gmail, Outlook, etc.)

## Setup Instructions

### 1. Get OpenWeather API Key

1. Sign up at [OpenWeatherMap](https://openweathermap.org/)
2. Navigate to API Keys section
3. Generate an API key (free tier includes 1,000 calls/day)
4. Subscribe to "One Call by Call 3.0" (free tier available)

### 2. Find Your Location Coordinates

Find your latitude and longitude:
- Use [LatLong.net](https://www.latlong.net/) or Google Maps
- Example: New York City is approximately `40.7128, -74.0060`

### 3. Prepare Email Account

#### For Gmail:
1. Enable 2-factor authentication on your Google account
2. Generate an App Password:
   - Go to Google Account Settings → Security → 2-Step Verification → App passwords
   - Create a new app password for "Mail"
   - Save this password (you'll add it as a GitHub secret)
3. SMTP Settings:
   - Server: `smtp.gmail.com`
   - Port: `587`

#### For Outlook/Hotmail:
1. SMTP Settings:
   - Server: `smtp-mail.outlook.com`
   - Port: `587`
2. Use your regular email password (or app password if 2FA is enabled)

#### For Other Email Providers:
Look up your provider's SMTP settings (server and port).

### 4. Configure GitHub Secrets

1. Go to your GitHub repository
2. Navigate to Settings → Secrets and variables → Actions
3. Click "New repository secret" and add each of the following:

| Secret Name | Description | Example |
|-------------|-------------|---------|
| `OPENWEATHER_API_KEY` | Your OpenWeather API key | `abc123def456...` |
| `LATITUDE` | Your location latitude | `40.7128` |
| `LONGITUDE` | Your location longitude | `-74.0060` |
| `EMAIL_ADDRESS` | Your email address (sender and recipient) | `youremail@gmail.com` |
| `EMAIL_PASSWORD` | Your email password or app password | `your-app-password` |
| `SMTP_SERVER` | Your email provider's SMTP server | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP port number | `587` |

### 5. Adjust Timezone (Optional)

The workflow is set to run at 7 AM UTC by default. To adjust for your timezone:

1. Edit [.github/workflows/daily-umbrella-reminder.yml](.github/workflows/daily-umbrella-reminder.yml)
2. Modify the cron schedule line:
   ```yaml
   - cron: '0 7 * * *'  # minute hour day month day-of-week
   ```
3. Calculate your timezone offset from UTC:
   - EST (UTC-5): Use `12` for 7 AM EST (12 UTC = 7 AM EST)
   - PST (UTC-8): Use `15` for 7 AM PST (15 UTC = 7 AM PST)
   - CET (UTC+1): Use `6` for 7 AM CET (6 UTC = 7 AM CET)

### 6. Test the Workflow

1. Push all files to your GitHub repository:
   ```bash
   git add .
   git commit -m "Add umbrella advisor automation"
   git push
   ```

2. Manually trigger the workflow to test:
   - Go to Actions tab in your GitHub repository
   - Select "Daily Umbrella Reminder" workflow
   - Click "Run workflow" → "Run workflow"
   - Check your email!

## Files

- [umbrella_advisor.py](umbrella_advisor.py) - Main Python script
- [.github/workflows/daily-umbrella-reminder.yml](.github/workflows/daily-umbrella-reminder.yml) - GitHub Actions workflow
- [requirements.txt](requirements.txt) - Python dependencies

## How It Works

1. **GitHub Actions** triggers the workflow daily at 7 AM (or your configured time)
2. **Python script** fetches weather forecast from OpenWeather API for your location
3. **Analysis** determines if umbrella is needed based on:
   - Precipitation probability > 30%
   - Expected rain or snow
   - Weather conditions (Rain, Drizzle, Thunderstorm)
4. **Email** is sent with recommendation and detailed weather info
5. **HTML formatting** provides a beautiful, easy-to-read email

## Troubleshooting

### Workflow not running
- Check that GitHub Actions is enabled for your repository
- Verify the cron schedule is correct
- Note: GitHub Actions may have slight delays (5-15 minutes)

### Email not received
- Check GitHub Actions logs for errors
- Verify all secrets are set correctly
- For Gmail: Ensure app password is used (not regular password)
- Check spam/junk folder

### API errors
- Verify OpenWeather API key is valid
- Check that you're subscribed to One Call API 3.0
- Ensure latitude/longitude are valid numbers

### Weather data inaccurate
- Double-check latitude and longitude coordinates
- Verify they match your actual location

## Customization

### Change umbrella criteria
Edit the `should_bring_umbrella()` function in [umbrella_advisor.py](umbrella_advisor.py):
```python
if precipitation_prob > 0.3:  # Change threshold (0.3 = 30%)
```

### Modify email template
Edit the `create_email_message()` function in [umbrella_advisor.py](umbrella_advisor.py) to customize the email content and styling.

### Add multiple recipients
Modify the script to send to multiple email addresses by updating the `send_email()` function.

## License

MIT License - Feel free to use and modify!

## Credits

- Weather data: [OpenWeatherMap](https://openweathermap.org/)
- Automation: GitHub Actions
