# DeshiFuel — v1.0 Specification

## Goal
A mobile-first web app (max-width: 480px) for tracking daily calories, macros, and hydration using authentic Bangladeshi meals and local portion units (plate, bowl/bati, piece, cup).

## Core Requirements (MVP)
1. **Dashboard (Home Tab):**
   - Remaining daily calories + progress bar
   - Protein, Carbs, and Fat totals (g)
   - Quick-add hydration buttons (+250ml, +500ml, Undo)
   - Today's logged meals list with per-meal calorie badge & delete button
2. **Add Meal Flow (Log Tab):**
   - Filter by category (Breakfast, Lunch, Dinner, Snacks)
   - Select from pre-loaded Bangladeshi foods (`data/bd_foods.json`)
   - Adjust serving count (0.5x – 4x)
   - Select Oil/Sugar level (`Low` = 0.9x, `Regular` = 1.0x, `Extra` = 1.25x)
   - Live calorie & macro preview before saving
3. **Goals (Profile Tab):**
   - Edit daily calorie target (default: 2100 kcal)
   - Edit daily water target (default: 2500 ml)
4. **UI/UX:**
   - Fixed bottom navigation bar (`Home`, `Add Meal`, `Goals`)
   - Off-white background (`#F8FAFC`), crisp white cards (`#FFFFFF`), emerald green primary (`#10B981`), sky blue hydration (`#0EA5E9`).

   


## v1.1 — SQLite Database Persistence
- **Goal:** All logged meals, water intake, and daily goals persist across server restarts in a local SQLite database (`reflex.db`).
- **Tables:**
  1. `UserGoal`: `id`, `calorie_goal` (default 2100), `water_goal_ml` (default 2500)
  2. `MealLog`: `id`, `date` (YYYY-MM-DD), `name`, `category`, `servings`, `unit`, `oil`, `cal`, `p`, `c`, `f`
  3. `WaterLog`: `id`, `date` (YYYY-MM-DD), `amount_ml`
- **Behavior:** On app load (`on_mount`), load today's meals, water total, and saved goals from SQLite. Every add/delete/update writes straight to the DB.   