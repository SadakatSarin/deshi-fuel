# DeshiFuel 🇧🇩

**DeshiFuel** is a 100% Python health and nutrition web app built specifically for Bangladeshi meals and everyday dietary habits. It combines a simple daily meal & hydration tracker with an AI-powered **Healthy Meal Picker** using Google's Gemini API.

> **Live Demo:** https://deshi-fuel.onrender.com *(replace with your exact Render URL if different)*

---

## Features

- **AI Healthy Meal Picker (Gemini):** Analyzes *only* the exact foods and quantities you select—without auto-adding unselected items—and returns structured insights covering:
  - Estimated calories, protein, and fiber
  - What you should do & what to avoid
  - Vitamins & minerals (strong in / missing)
  - Potential health risks & watchouts
- **Hydration Tracker:** Quick-add water intake logging (`+250 ml`, `+500 ml`, reset) against a daily goal.
- **Meal Logging:** Log daily meals and track your intake directly in the app.
- **Clean Mobile-First UI:** Built with Reflex and Radix Themes, designed for quick daily use.

---

## Tech Stack

- **Framework:** [Reflex](https://reflex.dev/) (100% Python frontend + backend)
- **Database & ORM:** SQLModel / SQLite with Alembic migrations
- **AI Integration:** Google GenAI SDK (`google-genai` using `gemini-3.5-flash-lite`)
- **Deployment:** Render (Free Tier Web Service with GitHub Auto-Deploy)

---

## Project Structure

```text
deshi-fuel/
├── deshi_fuel/
│   ├── ai.py           # Gemini AI meal analysis prompt & logic
│   └── ...             # Reflex app pages, state, and models
├── requirements.txt    # Production Python dependencies
├── rxconfig.py         # Reflex configuration
└── README.md
