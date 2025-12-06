# Quick Start Guide

Get up and running with the Smart Document Summarizer in 5 minutes!

## Prerequisites Check

Make sure you have:
- Python 3.8+ installed (`python3 --version`)
- Node.js 14+ installed (`node --version`)
- npm installed (`npm --version`)

## Installation (Choose One)

### Option 1: Automated Setup (Recommended)

**macOS/Linux:**
```bash
./setup.sh
```

**Windows:**
```bash
setup.bat
```

### Option 2: Manual Setup

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

## Running the Application

### Step 1: Start the Backend

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python app.py
```

You should see:
```
 * Running on http://0.0.0.0:5000
```

**Note:** The first time you run this, it will download the BART model (~1.6GB). This is a one-time download and may take a few minutes.

### Step 2: Start the Frontend (New Terminal)

```bash
cd frontend
npm start
```

The browser should automatically open to `http://localhost:3000`

## First Test

1. Copy this sample text into the application:

```
Project Overview: Q4 Product Launch Initiative

We are launching a new product feature that will revolutionize how our customers interact with our platform. This initiative has been in planning for the past 6 months and involves multiple teams across engineering, design, marketing, and customer success.

Key Objectives:
- Launch the new dashboard interface by December 15, 2024
- Achieve 80% user adoption within 30 days of launch
- Reduce customer support tickets by 40% through improved UX
- Increase user engagement metrics by 25%

Technical Requirements:
The engineering team needs to:
1. Implement the new React-based dashboard components
2. Integrate with the existing API backend
3. Set up analytics tracking for the new features
4. Conduct thorough testing including unit tests, integration tests, and user acceptance testing

Design Requirements:
- The design team has finalized the mockups and prototypes
- We decided to use a modern, minimalist design approach
- Color scheme will follow our brand guidelines
- Accessibility compliance (WCAG 2.1 AA) is mandatory

Marketing Plan:
- Launch announcement blog post scheduled for December 10, 2024
- Email campaign to existing users starting December 12, 2024
- Social media campaign across all platforms
- Webinar scheduled for December 20, 2024 to demonstrate new features

Timeline:
- Week 1-2: Development and initial testing
- Week 3: Beta testing with select users
- Week 4: Final bug fixes and preparation
- December 15: Official launch date

Risks and Mitigation:
- Risk: Potential performance issues with new dashboard
  Mitigation: Load testing and optimization before launch
- Risk: User resistance to change
  Mitigation: Comprehensive onboarding materials and training sessions

Success Metrics:
- User adoption rate
- Customer satisfaction scores
- Support ticket volume
- Engagement metrics (time on platform, feature usage)

Next Steps:
1. Engineering team to begin development immediately
2. Design team to prepare final assets
3. Marketing to draft launch communications
4. Customer success to prepare training materials
```

2. Click "Generate Summary"
3. View the condensed summary and extracted information!

## Troubleshooting

### Backend won't start
- Check if port 5000 is already in use: `lsof -i :5000` (macOS/Linux) or `netstat -ano | findstr :5000` (Windows)
- Make sure virtual environment is activated
- Verify all dependencies are installed: `pip list`

### Frontend won't start
- Check if port 3000 is already in use
- Try deleting `node_modules` and running `npm install` again
- Check Node.js version: `node --version` (should be 14+)

### Model download issues
- Check your internet connection
- The model is ~1.6GB, so ensure you have enough disk space
- If download fails, try running the backend again - it will resume

### CORS errors
- Make sure the backend is running on port 5000
- Check that `flask-cors` is installed: `pip show flask-cors`

## Next Steps

- Try summarizing your own Jira tickets or Confluence pages
- Experiment with different document lengths
- Toggle the extraction options (tasks, decisions, deadlines) to see what works best for your documents

## Need Help?

Check the main [README.md](README.md) for detailed documentation and API reference.

