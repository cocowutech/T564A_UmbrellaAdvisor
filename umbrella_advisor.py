#!/usr/bin/env python3
"""
Umbrella Advisor - Daily weather check script
Checks weather forecast and sends email reminder about bringing an umbrella
"""

import os
import sys
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from datetime import datetime


def get_weather_forecast(api_key, lat, lon):
    """
    Fetch weather forecast from OpenWeather One Call API 3.0

    Args:
        api_key: OpenWeather API key
        lat: Latitude
        lon: Longitude

    Returns:
        dict: Weather forecast data
    """
    url = f"https://api.openweathermap.org/data/3.0/onecall"
    params = {
        'lat': lat,
        'lon': lon,
        'appid': api_key,
        'units': 'metric',  # Use Celsius
        'exclude': 'minutely,hourly'  # We only need daily forecast
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching weather data: {e}")
        sys.exit(1)


def should_bring_umbrella(weather_data):
    """
    Analyze weather data to determine if umbrella is needed

    Args:
        weather_data: Weather forecast data from API

    Returns:
        tuple: (bool: need_umbrella, str: reason)
    """
    today_forecast = weather_data['daily'][0]

    # Check for rain
    rain_volume = today_forecast.get('rain', 0)

    # Check for snow
    snow_volume = today_forecast.get('snow', 0)

    # Check precipitation probability (pop = probability of precipitation)
    precipitation_prob = today_forecast.get('pop', 0)

    # Check weather condition
    weather_condition = today_forecast['weather'][0]['main']
    weather_description = today_forecast['weather'][0]['description']

    reasons = []

    if rain_volume > 0:
        reasons.append(f"Expected rain: {rain_volume}mm")

    if snow_volume > 0:
        reasons.append(f"Expected snow: {snow_volume}mm")

    if precipitation_prob > 0.3:  # 30% or higher chance
        reasons.append(f"Precipitation probability: {int(precipitation_prob * 100)}%")

    if weather_condition in ['Rain', 'Drizzle', 'Thunderstorm']:
        reasons.append(f"Weather condition: {weather_description}")

    need_umbrella = len(reasons) > 0
    reason = " | ".join(reasons) if reasons else "Clear weather expected"

    return need_umbrella, reason, today_forecast


def create_email_message(need_umbrella, reason, forecast, recipient_email):
    """
    Create email message with weather information

    Args:
        need_umbrella: Boolean indicating if umbrella is needed
        reason: String explaining the weather condition
        forecast: Today's forecast data
        recipient_email: Email address to send to

    Returns:
        MIMEMultipart: Email message
    """
    msg = MIMEMultipart('alternative')
    msg['Subject'] = "☂️ Umbrella Reminder" if need_umbrella else "☀️ No Umbrella Needed"
    msg['From'] = recipient_email
    msg['To'] = recipient_email

    # Get temperature info
    temp_min = forecast['temp']['min']
    temp_max = forecast['temp']['max']
    temp_day = forecast['temp']['day']

    # Create email body
    if need_umbrella:
        greeting = "🌂 BRING YOUR UMBRELLA TODAY!"
        advice = "You should bring an umbrella today."
    else:
        greeting = "☀️ No umbrella needed!"
        advice = "You can leave your umbrella at home today."

    text_body = f"""
{greeting}

Date: {datetime.now().strftime('%A, %B %d, %Y')}

{advice}

Weather Details:
{reason}

Temperature:
- Day: {temp_day}°C
- High: {temp_max}°C
- Low: {temp_min}°C

Weather: {forecast['weather'][0]['description'].title()}

---
Umbrella Advisor - Automated Daily Reminder
"""

    html_body = f"""
<html>
  <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px;">
    <h1 style="color: {'#2E86AB' if need_umbrella else '#F77F00'};">{greeting}</h1>

    <p style="font-size: 14px; color: #666;">
      {datetime.now().strftime('%A, %B %d, %Y')}
    </p>

    <p style="font-size: 18px; font-weight: bold;">
      {advice}
    </p>

    <div style="background-color: #f5f5f5; padding: 15px; border-radius: 5px; margin: 20px 0;">
      <h3 style="margin-top: 0;">Weather Details:</h3>
      <p><strong>{reason}</strong></p>
    </div>

    <div style="background-color: #e8f4f8; padding: 15px; border-radius: 5px;">
      <h3 style="margin-top: 0;">Temperature:</h3>
      <ul style="list-style: none; padding: 0;">
        <li>🌡️ Day: {temp_day}°C</li>
        <li>⬆️ High: {temp_max}°C</li>
        <li>⬇️ Low: {temp_min}°C</li>
      </ul>
      <p><strong>Weather:</strong> {forecast['weather'][0]['description'].title()}</p>
    </div>

    <p style="font-size: 12px; color: #999; margin-top: 30px;">
      ---<br>
      Umbrella Advisor - Automated Daily Reminder
    </p>
  </body>
</html>
"""

    msg.attach(MIMEText(text_body, 'plain'))
    msg.attach(MIMEText(html_body, 'html'))

    return msg


def send_email(message, sender_email, sender_password, smtp_server, smtp_port):
    """
    Send email using SMTP

    Args:
        message: MIMEMultipart email message
        sender_email: Sender's email address
        sender_password: Email account password or app password
        smtp_server: SMTP server address
        smtp_port: SMTP port number
    """
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(message)
        print(f"✓ Email sent successfully to {message['To']}")
    except Exception as e:
        print(f"✗ Error sending email: {e}")
        sys.exit(1)


def main():
    """Main function to orchestrate weather check and email sending"""

    # Get configuration from environment variables
    api_key = os.getenv('OPENWEATHER_API_KEY')
    latitude = os.getenv('LATITUDE')
    longitude = os.getenv('LONGITUDE')
    email_address = os.getenv('EMAIL_ADDRESS')
    email_password = os.getenv('EMAIL_PASSWORD')
    smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
    smtp_port = int(os.getenv('SMTP_PORT', '587'))

    # Validate required environment variables
    required_vars = {
        'OPENWEATHER_API_KEY': api_key,
        'LATITUDE': latitude,
        'LONGITUDE': longitude,
        'EMAIL_ADDRESS': email_address,
        'EMAIL_PASSWORD': email_password
    }

    missing_vars = [var for var, value in required_vars.items() if not value]
    if missing_vars:
        print(f"✗ Error: Missing required environment variables: {', '.join(missing_vars)}")
        sys.exit(1)

    print(f"Fetching weather for coordinates: ({latitude}, {longitude})")

    # Get weather forecast
    weather_data = get_weather_forecast(api_key, latitude, longitude)

    # Determine if umbrella is needed
    need_umbrella, reason, forecast = should_bring_umbrella(weather_data)

    print(f"Umbrella needed: {need_umbrella}")
    print(f"Reason: {reason}")

    # Create and send email
    message = create_email_message(need_umbrella, reason, forecast, email_address)
    send_email(message, email_address, email_password, smtp_server, smtp_port)

    print("✓ Umbrella Advisor completed successfully!")


if __name__ == '__main__':
    main()
