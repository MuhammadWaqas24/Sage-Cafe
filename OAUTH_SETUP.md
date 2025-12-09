# Google OAuth Setup Guide

## Prerequisites

- Google Account
- Access to Google Cloud Console

## Step-by-Step Instructions

### 1. Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a Project" → "New Project"
3. Name your project: "Sage Cafe Website"
4. Click "Create"

### 2. Enable Google OAuth

1. In the sidebar, go to **APIs & Services** → **OAuth consent screen**
2. Select **External** user type
3. Click **Create**
4. Fill in the required fields:
   - App name: `Sage Cafe`
   - User support email: Your email
   - Developer contact: Your email
5. Click **Save and Continue**
6. Skip the Scopes page (click Save and Continue)
7. Add test users:
   - Click **Add Users**
   - Add your Gmail address and any test emails
   - Click **Save and Continue**

### 3. Create OAuth 2.0 Credentials

1. Go to **APIs & Services** → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Select **Web application**
4. Name it: `Sage Cafe Web Client`
5. Under **Authorized redirect URIs**, add:

   ```
   http://localhost:5000/auth/google/callback
   ```

6. Click **Create**
7. **IMPORTANT**: Copy the **Client ID** and **Client Secret**

### 4. Update config.py

1. Open `config.py` in your Sage Cafe project
2. Replace the placeholder values:

   ```python
   GOOGLE_CLIENT_ID = 'your-actual-client-id-here.apps.googleusercontent.com'
   GOOGLE_CLIENT_SECRET = 'your-actual-client-secret-here'
   ```

3. Save the file

### 5. For Production Deployment

When deploying to a live server (e.g., <https://sagecafe.com>):

1. Go back to Google Cloud Console → Credentials
2. Edit your OAuth client
3. Add your production redirect URI:

   ```
   https://your-domain.com/auth/google/callback
   ```

4. Use environment variables instead of hardcoding:

   ```bash
   export GOOGLE_CLIENT_ID='your-client-id'
   export GOOGLE_CLIENT_SECRET='your-client-secret'
   export SECRET_KEY='your-random-secret-key'
   ```

## Testing the Setup

1. Run the Flask app: `python app.py`
2. Go to <http://localhost:5000/login>
3. Click "Sign in with Google"
4. You should see the Google sign-in page
5. Sign in with your Gmail account
6. You'll be redirected to the phone verification page

## Troubleshooting

**Error: "redirect_uri_mismatch"**

- Make sure the redirect URI in Google Cloud Console exactly matches:
  `http://localhost:5000/auth/google/callback`

**Error: "Access blocked: This app's request is invalid"**

- Make sure you've added your email to the test users list in OAuth consent screen

**Error: "invalid_client"**

- Double-check that your Client ID and Client Secret are correctly copied

## OTP System

Currently, the OTP system is in **development mode**:

- OTPs are displayed in the browser and console (no actual SMS)
- Perfect for testing

**To enable real SMS in production:**

1. Sign up for a service like:
   - [Twilio](https://www.twilio.com/) (~$0.0079/SMS)
   - [AWS SNS](https://aws.amazon.com/sns/)
   - [MessageBird](https://messagebird.com/)

2. Update `app.py` in the `generate_otp` section:

   ```python
   # Replace the print statement with actual SMS sending
   # Example with Twilio:
   # from twilio.rest import Client
   # client = Client(account_sid, auth_token)
   # message = client.messages.create(
   #     body=f"Your Sage Cafe OTP is: {otp}",
   #     from_='+1234567890',
   #     to=phone
   # )
   ```

## Security Notes

- Never commit `config.py` with real credentials to Git
- Use environment variables for production
- The `.gitignore` file is already configured to exclude sensitive files
- Consider rotating your secret keys periodically
