from datetime import date
import hashlib
import hmac
import json
from pathlib import Path
import secrets
from typing import Dict, List, Optional

FOODS_PATH = Path("data/bd_foods.json")
BD_FOODS: List[Dict] = json.loads(FOODS_PATH.read_text(encoding="utf-8"))
FOOD_NAMES: List[str] = [f["name"] for f in BD_FOODS]
OIL_MULTIPLIERS = {"Low (0.9x)": 0.9, "Regular (1.0x)": 1.0, "Extra (1.25x)": 1.25}

ACTIVITY_MULTIPLIERS = {
    "Sedentary (little/no exercise)": 1.2,
    "Lightly Active (1–3 days/wk)": 1.375,
    "Moderately Active (3–5 days/wk)": 1.55,
    "Very Active (6–7 days/wk)": 1.725,
    "Extra Active (physical job/athlete)": 1.9,
}

DEFAULT_GRAMS = {
    "Sada Bhat (Plain Rice)": 200, "Atta Ruti": 45, "Paratha": 80,
    "Boiled Egg (Sheddho Dim)": 50, "Dim Bhaji (Fried Egg)": 60,
    "Dim Khichuri": 300, "Masoor Dal (Patla)": 150, "Rui Macher Jhol": 120,
    "Shorshe Ilish": 130, "Deshi Murgir Jhol": 150, "Gorur Mangsho (Beef Curry)": 100,
    "Alu Bhorta": 60, "Lal Shak Bhaji": 100, "Kacchi Biryani": 350,
    "Morog Polao": 300, "Singara": 85, "Fuchka": 150,
    "Dudh-Chini Cha (Milk Tea)": 150, "Lal Cha (No Sugar)": 150,
}

FOOD_NAMES_BN = {
    "Sada Bhat (Plain Rice)": "সাদা ভাত",
    "Atta Ruti": "আটার রুটি",
    "Paratha": "পরোটা",
    "Boiled Egg (Sheddho Dim)": "সেদ্ধ ডিম",
    "Dim Bhaji (Fried Egg)": "ডিম ভাজি",
    "Dim Khichuri": "ডিম খিচুড়ি",
    "Masoor Dal (Patla)": "মসুর ডাল (পাতলা)",
    "Rui Macher Jhol": "রুই মাছের ঝোল",
    "Shorshe Ilish": "সরিষা ইলিশ",
    "Deshi Murgir Jhol": "দেশি মুরগির ঝোল",
    "Gorur Mangsho (Beef Curry)": "গরুর মাংস",
    "Alu Bhorta": "আলু ভর্তা",
    "Lal Shak Bhaji": "লাল শাক ভাজি",
    "Kacchi Biryani": "কাচ্চি বিরিয়ানি",
    "Morog Polao": "মোরগ পোলাও",
    "Singara": "সিঙ্গারা",
    "Fuchka": "ফুচকা",
    "Dudh-Chini Cha (Milk Tea)": "দুধ-চিনি চা",
    "Lal Cha (No Sugar)": "লাল চা (চিনি ছাড়া)",
}

I18N = {
    "en": {
        "remaining": "REMAINING",
        "eaten": "Eaten",
        "target": "Target",
        "nutrition_progress": "Daily Nutrition Progress",
        "protein": "Protein",
        "carbs": "Carbohydrates",
        "fat": "Fat",
        "fiber": "Fiber",
        "hydration": "Hydration",
        "todays_meals": "Meals",
        "log_meal_btn": "+ Log Meal",
        "no_meals": "No meals logged for this date.",
        "log_heading": "Log Bangladeshi Meal",
        "estimate": "Estimate",
        "add_to_plate": "+ Add to Plate",
        "your_plate": "Your Plate",
        "save_all": "Save All to Log",
        "calc_heading": "Personalized Calculator",
        "calc_sub": "Supports infants, children, teens & adults.",
        "age": "Age (years)",
        "sex": "Sex",
        "weight": "Weight (kg)",
        "height": "Height (cm)",
        "activity": "Activity Level",
        "save_targets": "Calculate & Save Targets",
        "account_heading": "Account & Guest ID",
        "nav_home": "Home",
        "nav_add": "Log Meal",
        "nav_profile": "Profile",
        "guest_mode": "Guest Mode",
        "synced": "Synced",
        "yesterday": "Yesterday",
        "today": "Today",
        "tomorrow": "Tomorrow",
        "ai_title": "AI Healthy Meal Picker",
        "ai_sub": "Pick foods you have — AI builds the healthiest combo",
        "ai_btn": "Ask AI for Healthy Selection",
        "ai_thinking": "Thinking...",
    },
    "bn": {
        "remaining": "বাকি ক্যালরি",
        "eaten": "খাওয়া হয়েছে",
        "target": "লক্ষ্য",
        "nutrition_progress": "দৈনিক পুষ্টি অগ্রগতি",
        "protein": "প্রোটিন",
        "carbs": "শর্করা (কার্বস)",
        "fat": "চর্বি (ফ্যাট)",
        "fiber": "আঁশ (ফাইবার)",
        "hydration": "পানি পান",
        "todays_meals": "খাবার তালিকা",
        "log_meal_btn": "+ খাবার যোগ",
        "no_meals": "এই তারিখে কোনো খাবার যোগ করা হয়নি।",
        "log_heading": "বাংলাদেশি খাবার যোগ করুন",
        "estimate": "আনুমানিক",
        "add_to_plate": "+ প্লেটে যোগ করুন",
        "your_plate": "আপনার প্লেট",
        "save_all": "সবগুলো সেভ করুন",
        "calc_heading": "ব্যক্তিগত পুষ্টি ক্যালকুলেটর",
        "calc_sub": "শিশু, কিশোর ও প্রাপ্তবয়স্ক সবার জন্য।",
        "age": "বয়স (বছর)",
        "sex": "লিঙ্গ",
        "weight": "ওজন (কেজি)",
        "height": "উচ্চতা (সেমি)",
        "activity": "কর্মতৎপরতা",
        "save_targets": "হিসাব করে সেভ করুন",
        "account_heading": "অ্যাকাউন্ট ও গেস্ট আইডি",
        "nav_home": "হোম",
        "nav_add": "খাবার যোগ",
        "nav_profile": "প্রোফাইল",
        "guest_mode": "গেস্ট মোড",
        "synced": "সিঙ্ক করা",
        "yesterday": "গতকাল",
        "today": "আজ",
        "tomorrow": "আগামীকাল",
        "ai_title": "এআই স্বাস্থ্যকর মিল পিকার",
        "ai_sub": "কী খেতে চান সিলেক্ট করুন, এআই সেরা কম্বো সাজাবে",
        "ai_btn": "এআই থেকে সেরা পরামর্শ নিন",
        "ai_thinking": "হিসাব করছে...",
    },
}


def today_str() -> str:
    return date.today().isoformat()


def get_base_grams(food: Dict) -> float:
    return float(food.get("grams", DEFAULT_GRAMS.get(food["name"], 100)))


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    if "$" not in stored:
        return False
    salt, expected = stored.split("$", 1)
    candidate = hash_password(password, salt).split("$", 1)[1]
    return hmac.compare_digest(candidate, expected)


def calculate_nutrition_targets(
    age_years: float, sex: str, weight_kg: float, height_cm: float, activity: str
) -> Dict:
    is_male = sex == "Male"
    pa = ACTIVITY_MULTIPLIERS.get(activity, 1.375)

    if age_years < 1:
        age_group = "Infant"
        calories = round(89 * weight_kg + 100) if age_years < 0.5 else round(89 * weight_kg + 22)
        protein_g = round(weight_kg * (1.52 if age_years < 0.5 else 1.2))
        fat_g = round((calories * 0.45) / 9)
        carbs_g = round((calories - protein_g * 4 - fat_g * 9) / 4)
        fiber_g = 0 if age_years < 0.5 else 5
    elif age_years <= 12:
        age_group = "Child"
        bmr = (22.7 * weight_kg + 495) if is_male else (22.5 * weight_kg + 499)
        if age_years >= 10:
            bmr = (17.5 * weight_kg + 651) if is_male else (12.2 * weight_kg + 746)
        calories = round(bmr * min(pa, 1.65))
        protein_g = round(weight_kg * (1.05 if age_years <= 3 else 0.95))
        fat_g = round((calories * 0.30) / 9)
        carbs_g = round((calories - protein_g * 4 - fat_g * 9) / 4)
        fiber_g = 19 if age_years <= 3 else (25 if age_years <= 8 else (31 if is_male else 26))
    elif age_years <= 18:
        age_group = "Teenager"
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age_years + (5 if is_male else -161)
        calories = round(bmr * pa + 120)
        protein_g = round(weight_kg * 1.1)
        fat_g = round((calories * 0.28) / 9)
        carbs_g = round((calories - protein_g * 4 - fat_g * 9) / 4)
        fiber_g = 38 if is_male else 26
    else:
        age_group = "Adult Man" if is_male else "Adult Woman"
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age_years + (5 if is_male else -161)
        calories = round(bmr * pa)
        protein_g = round(max(weight_kg * 0.8, (calories * 0.20) / 4))
        fat_g = round((calories * 0.25) / 9)
        carbs_g = round((calories - protein_g * 4 - fat_g * 9) / 4)
        fiber_g = (38 if is_male else 25) if age_years <= 50 else (30 if is_male else 21)

    calories = max(500, calories)
    carbs_g = max(20, carbs_g)
    water_ml = round(weight_kg * 35) if age_years >= 13 else round(weight_kg * 50)

    return {
        "age_group": age_group,
        "calorie_goal": calories,
        "protein_goal_g": max(5, protein_g),
        "carbs_goal_g": carbs_g,
        "fat_goal_g": max(10, fat_g),
        "fiber_goal_g": fiber_g,
        "water_goal_ml": max(500, min(4000, water_ml)),
    }