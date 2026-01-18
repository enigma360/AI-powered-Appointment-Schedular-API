# Deployment Guide

This guide covers various deployment options for the AI-Powered Appointment Scheduler.

## Table of Contents

1. [Local Deployment with ngrok](#local-deployment-with-ngrok)
2. [Docker Deployment](#docker-deployment)
3. [Railway.app (Recommended - Free)](#railwayapp)
4. [Render.com (Free)](#rendercom)
5. [Heroku](#heroku)
6. [AWS EC2](#aws-ec2)

---

## Local Deployment with ngrok

Best for: Quick demos, testing, sharing with teammates

### Steps:

1. **Install ngrok**
   - Visit https://ngrok.com/download
   - Download and install for your OS
   - Sign up for free account

2. **Start your FastAPI server**
   ```bash
   python run_server.py
   ```

3. **In a new terminal, start ngrok**
   ```bash
   ngrok http 8000
   ```

4. **Copy the HTTPS URL**
   ```
   Forwarding  https://abc123.ngrok.io -> http://localhost:8000
   ```

5. **Test your public endpoint**
   ```bash
   curl -X POST "https://abc123.ngrok.io/api/step4/appointment" \
     -F "text=Book dentist next Friday at 3pm"
   ```

**Pros:**
- ✅ Instant public URL
- ✅ Free tier available
- ✅ HTTPS included

**Cons:**
- ❌ URL changes on restart (unless paid plan)
- ❌ Not for production

---

## Docker Deployment

Best for: Consistent environments, easy scaling

### Prerequisites:
- Docker installed
- Docker Compose installed

### Steps:

1. **Build the image**
   ```bash
   docker build -t appointment-scheduler .
   ```

2. **Run with docker-compose**
   ```bash
   docker-compose up -d
   ```

3. **Check logs**
   ```bash
   docker-compose logs -f
   ```

4. **Stop**
   ```bash
   docker-compose down
   ```

**Environment Variables:**
Make sure `.env` file is present with `GROQ_API_KEY`.

---

## Railway.app

Best for: Quick deployment, free tier, automatic HTTPS

### Steps:

1. **Install Railway CLI**
   ```bash
   npm i -g @railway/cli
   ```

2. **Login**
   ```bash
   railway login
   ```

3. **Initialize project**
   ```bash
   railway init
   ```

4. **Add environment variable**
   ```bash
   railway variables set GROQ_API_KEY=your_api_key_here
   ```

5. **Deploy**
   ```bash
   railway up
   ```

6. **Get URL**
   ```bash
   railway domain
   ```

### Alternative: Using Web Interface

1. Go to https://railway.app
2. Click "New Project" → "Deploy from GitHub"
3. Connect your repository
4. Add environment variable: `GROQ_API_KEY`
5. Railway auto-detects Python and deploys!

**Free Tier:**
- $5 credit per month
- Automatic HTTPS
- Custom domains

---

## Render.com

Best for: Free static deployments, automatic deploys from Git

### Steps:

1. **Push code to GitHub**

2. **Go to Render.com**
   - Visit https://render.com
   - Sign up/Login

3. **Create Web Service**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Select the repository

4. **Configure**
   - Name: `appointment-scheduler`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `python -m app.main`

5. **Add Environment Variables**
   - Click "Environment"
   - Add: `GROQ_API_KEY` = `your_key`
   - Add: `PORT` = `8000`

6. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment (5-10 minutes first time)

7. **Access**
   - Your app will be at: `https://your-app-name.onrender.com`

**Free Tier:**
- 750 hours/month
- Automatic SSL
- Auto-deploys from Git

**Note:** Free tier spins down after 15 minutes of inactivity (takes 30s to spin up on request).

---

## Heroku

Best for: Traditional PaaS deployment

### Prerequisites:
- Heroku account
- Heroku CLI installed

### Steps:

1. **Create `Procfile`**
   ```bash
   echo "web: python -m app.main" > Procfile
   ```

2. **Login to Heroku**
   ```bash
   heroku login
   ```

3. **Create app**
   ```bash
   heroku create appointment-scheduler-api
   ```

4. **Set environment variables**
   ```bash
   heroku config:set GROQ_API_KEY=your_api_key_here
   ```

5. **Deploy**
   ```bash
   git push heroku main
   ```

6. **Open app**
   ```bash
   heroku open
   ```

**Free Tier:**
- 550-1000 dyno hours/month
- Custom domains
- Automatic SSL

---

## AWS EC2

Best for: Full control, production deployments

### Steps:

1. **Launch EC2 Instance**
   - AMI: Ubuntu 22.04 LTS
   - Instance Type: t2.micro (free tier)
   - Security Group: Allow ports 22, 80, 8000

2. **Connect to instance**
   ```bash
   ssh -i your-key.pem ubuntu@your-instance-ip
   ```

3. **Install dependencies**
   ```bash
   sudo apt update
   sudo apt install python3-pip python3-venv nginx -y
   ```

4. **Clone repository**
   ```bash
   git clone <your-repo>
   cd app_schedular
   ```

5. **Set up virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

6. **Create .env file**
   ```bash
   nano .env
   # Add GROQ_API_KEY=your_key
   ```

7. **Run with systemd (production)**

   Create service file:
   ```bash
   sudo nano /etc/systemd/system/appointment-scheduler.service
   ```

   Add:
   ```ini
   [Unit]
   Description=Appointment Scheduler API
   After=network.target

   [Service]
   User=ubuntu
   WorkingDirectory=/home/ubuntu/app_schedular
   Environment="PATH=/home/ubuntu/app_schedular/venv/bin"
   ExecStart=/home/ubuntu/app_schedular/venv/bin/python -m app.main

   [Install]
   WantedBy=multi-user.target
   ```

   Start service:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl start appointment-scheduler
   sudo systemctl enable appointment-scheduler
   ```

8. **Configure Nginx (optional)**
   ```bash
   sudo nano /etc/nginx/sites-available/appointment-scheduler
   ```

   Add:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

   Enable:
   ```bash
   sudo ln -s /etc/nginx/sites-available/appointment-scheduler /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

---

## Comparison Table

| Platform | Free Tier | Setup Difficulty | Best For |
|----------|-----------|------------------|----------|
| **ngrok** | ✅ Yes | ⭐ Easy | Quick demos |
| **Railway** | ✅ $5/month | ⭐⭐ Easy | Quick deployment |
| **Render** | ✅ 750hrs | ⭐⭐ Easy | Git-based deploys |
| **Heroku** | ✅ 550hrs | ⭐⭐ Moderate | Traditional PaaS |
| **AWS EC2** | ✅ t2.micro | ⭐⭐⭐ Hard | Full control |

---

## Environment Variables Checklist

Make sure these are set in your deployment:

- ✅ `GROQ_API_KEY` - Your Groq API key (required)
- ✅ `PORT` - Port number (default: 8000)
- ⚠️ `DEBUG` - Set to False in production
- ⚠️ `TIMEZONE` - Default: Asia/Kolkata

---

## Testing Your Deployment

After deployment, test with:

```bash
# Replace YOUR_DEPLOYMENT_URL with actual URL
export API_URL="https://your-app.railway.app"

# Health check
curl $API_URL/

# Test appointment endpoint
curl -X POST "$API_URL/api/step4/appointment" \
  -F "text=Book dentist next Friday at 3pm"

# Check API docs
# Visit: $API_URL/docs
```

---

## Troubleshooting

### Issue: "Application Error" or 500 errors
**Solution:** Check logs for missing environment variables

### Issue: Deployment timing out
**Solution:** Some platforms have build timeouts. EasyOCR takes time to install.

### Issue: Memory errors
**Solution:** Upgrade to a larger instance or use lighter OCR models

### Issue: Port binding errors
**Solution:** Ensure your app binds to `0.0.0.0`, not `localhost`

---

## Security Best Practices

1. ✅ Never commit `.env` file
2. ✅ Use environment variables for secrets
3. ✅ Enable HTTPS (most platforms provide it free)
4. ✅ Set `DEBUG=False` in production
5. ✅ Implement rate limiting (use slowapi or similar)
6. ✅ Add CORS restrictions if needed

---

## Next Steps After Deployment

1. ✅ Test all endpoints thoroughly
2. ✅ Monitor logs for errors
3. ✅ Set up uptime monitoring (UptimeRobot, etc.)
4. ✅ Consider adding API authentication
5. ✅ Set up CI/CD for automatic deployments
6. ✅ Add monitoring (Sentry, LogRocket, etc.)

---

Need help? Check the main README.md or open an issue!
