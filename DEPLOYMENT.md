# Math Quiz - Deployment Guide for Render

## Project Overview
A Django-based math quiz application with 10 questions covering addition, subtraction, multiplication, and division. Features a wizard-style interface with timer tracking and detailed results.

## Local Development

### Prerequisites
- Python 3.8+ with uv installed
- Git

### Setup
```bash
# Clone the repository
cd /path/to/maths_calc

# Install dependencies (already done with uv)
uv sync

# Run migrations
uv run python manage.py migrate

# Collect static files
uv run python manage.py collectstatic --no-input

# Run development server
uv run python manage.py runserver
```

Visit `http://127.0.0.1:8000` to test the app locally.

## Deployment on Render

### Step 1: Prepare Your Repository
1. Initialize git (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit - Math Quiz App"
   ```

2. Create a GitHub repository and push:
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/maths-quiz.git
   git branch -M main
   git push -u origin main
   ```

### Step 2: Create a Render Account
1. Go to https://render.com
2. Sign up with your GitHub account
3. Authorize Render to access your repositories

### Step 3: Create a New Web Service
1. Click **"New +"** → **"Web Service"**
2. Connect your GitHub repository `maths-quiz`
3. Configure the service:

   **Basic Settings:**
   - **Name:** `maths-quiz` (or your preferred name)
   - **Region:** Choose closest to your location
   - **Branch:** `main`
   - **Root Directory:** Leave empty
   - **Runtime:** `Python 3`
   - **Build Command:** `./build.sh`
   - **Start Command:** `gunicorn config.wsgi:application`

   **Instance Type:**
   - Select **Free** tier (or paid if you prefer)

### Step 4: Set Environment Variables
In the Render dashboard, add these environment variables:

| Key | Value |
|-----|-------|
| `SECRET_KEY` | Generate a secure key (see below) |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `your-app-name.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://your-app-name.onrender.com` |
| `PYTHON_VERSION` | `3.13.7` |

**To generate a SECRET_KEY:**
```bash
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Step 5: Deploy
1. Click **"Create Web Service"**
2. Render will automatically:
   - Clone your repository
   - Run `build.sh` (install dependencies, collect static files, run migrations)
   - Start the Gunicorn server
3. Wait for deployment to complete (usually 3-5 minutes)
4. Your app will be live at `https://your-app-name.onrender.com`

### Step 6: Make build.sh Executable (If needed)
If the build fails with permission errors, run locally:
```bash
chmod +x build.sh
git add build.sh
git commit -m "Make build.sh executable"
git push
```
Render will automatically redeploy.

## Post-Deployment

### Testing
1. Visit your Render URL
2. Click "Start Quiz"
3. Answer all 10 questions
4. Verify results display correctly with timing

### Monitoring
- **Logs:** Check Render dashboard → Your Service → Logs
- **Metrics:** Monitor in Render dashboard
- **Free Tier:** Service spins down after 15 minutes of inactivity (first request after may be slow)

### Updating the App
```bash
# Make changes locally
git add .
git commit -m "Description of changes"
git push

# Render auto-deploys on push
```

## Troubleshooting

### Static Files Not Loading
- Ensure `STATIC_ROOT` is set correctly in `settings.py`
- Check that `collectstatic` ran successfully in build logs
- Verify WhiteNoise middleware is in `MIDDLEWARE` list

### CSRF Token Errors
- Add your Render URL to `CSRF_TRUSTED_ORIGINS`
- Ensure cookies are enabled in browser
- Check that `ALLOWED_HOSTS` includes your domain

### 500 Server Error
- Check Render logs for detailed error messages
- Verify all environment variables are set
- Ensure `DEBUG=False` in production

### Database Errors
- This app uses SQLite (sufficient for demo)
- For production with multiple dynos, consider PostgreSQL
- Add database URL to environment variables if needed

## Project Structure
```
maths_calc/
├── config/              # Django project settings
│   ├── settings.py     # Configuration with env vars
│   ├── urls.py         # Main URL routing
│   └── wsgi.py         # WSGI application
├── quiz/               # Quiz application
│   ├── views.py        # Question generation & API endpoints
│   └── urls.py         # Quiz URL routing
├── templates/          # HTML templates
│   └── index.html      # Main quiz interface
├── requirements.txt    # Python dependencies
├── Procfile           # Render process configuration
├── build.sh           # Build script for Render
└── manage.py          # Django management script
```

## Features
- Server-side question generation
- 10 random math questions (addition, subtraction, multiplication, division)
- 3-4 digit numbers for addition/subtraction
- 2-3 digit numbers for multiplication
- Division with decimal results
- Real-time timer for each question
- Wizard-style one-question-at-a-time interface
- Detailed results table with:
  - Question number
  - Problem
  - Correct answer
  - User's answer
  - Correct/incorrect indicator
  - Time taken per question
- Overall statistics (score, total time, average time)

## Cost
- **Render Free Tier:** $0/month
  - 750 hours/month compute time
  - Service spins down after 15 min inactivity
  - Auto-wakes on request (cold start ~30s)
  
- **Render Paid Tier:** Starting at $7/month
  - Always-on service
  - No cold starts
  - Better performance

## Support
For issues:
1. Check Render logs
2. Verify environment variables
3. Test locally with `uv run python manage.py runserver`
4. Review Django error messages

## License
MIT (or your preferred license)
