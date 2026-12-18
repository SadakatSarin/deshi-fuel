import os
from typing import List
from google import genai


def ask_ai_for_healthy_meal(
    chosen_foods: List[str],
    remaining_cal: int,
    remaining_p: int,
    remaining_fiber: int,
    age_group: str,
    lang: str = "en",
) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return (
            "GEMINI_API_KEY is missing. Set it in your terminal and restart Reflex."
            if lang == "en"
            else "GEMINI_API_KEY সেট করা নেই। টার্মিনালে কী সেট করে আবার চালান।"
        )

    client = genai.Client(api_key=api_key)
    foods_text = ", ".join(chosen_foods)

    if lang == "bn":
        format_template = """
নিচের ঠিক এই ফরম্যাটে এবং সহজ বাংলায় (কোনো ** বা ### ব্যবহার না করে) উত্তর দাও। প্রতিটি বুলেট অবশ্যই আলাদা নতুন লাইনে লিখবে এবং প্রতিটি সেকশনের মাঝে একটি ফাঁকা লাইন রাখবে:

🍽️ নির্বাচিত খাবার ও পুষ্টি হিসাব
• [শুধুমাত্র ইউজারের সিলেক্ট করা খাবারের নাম ও পরিমাণ — নিজে থেকে কোনো নতুন খাবার যোগ করবে না]
মোট আনুমানিক: [X] kcal | প্রোটিন: [Y]g | ফাইবার: [Z]g

✅ কী করবেন (What to do)
• [সিলেক্ট করা এই খাবারটি কীভাবে বা কখন খেলে সবচেয়ে ভালো]
• [হজম বা পুষ্টি শোষণের ১টি সহজ টিপস]

❌ কী এড়িয়ে চলবেন (What to avoid)
• [এই খাবারের ক্ষেত্রে কী করা উচিত নয় বা অতিরিক্ত কী এড়িয়ে চলবেন]

💊 ভিটামিন ও মিনারেল
• পাবেন: [শুধুমাত্র এই খাবারে থাকা প্রধান ভিটামিন ও মিনারেল]
• ঘাটতি থাকতে পারে: [এই খাবারে কোন ভিটামিন/মিনারেল কম বা নেই]

⚠️ ঝুঁকি ও সতর্কতা
• [শুধুমাত্র এই খাবারের অতিরিক্ত ক্যালোরি, সুগার স্পাইক, তেল, সোডিয়াম বা গ্যাস্ট্রিক ঝুঁকি]
"""
    else:
        format_template = """
Reply in clear, friendly English using EXACTLY this plain-text layout (do NOT use ** bold asterisks or ### markdown headings). Put EVERY bullet on its own new line and keep one blank line between each section:

🍽️ SELECTED MEAL & NUTRITION
• [ONLY the exact food(s) and quantity chosen by the user — do NOT add any extra food items]
Est. Total: [X] kcal | Protein: [Y]g | Fiber: [Z]g

✅ WHAT YOU SHOULD DO
• [Best way or timing to eat these selected food(s)]
• [1 simple tip to support digestion or nutrient absorption]

❌ WHAT TO AVOID
• [Specific mistake or excess to avoid with these selected food(s)]

💊 VITAMINS & MINERALS
• Strong in: [Key vitamins & minerals found ONLY in these selected food(s)]
• Missing / Low: [Micronutrients missing or low in these selected food(s)]

⚠️ HEALTH RISKS & WATCHOUTS
• [Concise warning on sugar spikes, sodium, oil, cholesterol, or acidity for these food(s)]
"""

    prompt = f"""
You are a practical, evidence-based Bangladeshi clinical nutritionist for the DeshiFuel app.
User profile: {age_group}
Remaining today: {remaining_cal} kcal, {remaining_p}g protein, {remaining_fiber}g fiber.
Foods the user selected: {foods_text}.

STRICT Rules:
1. ONLY analyze and calculate calories/macros/vitamins for the EXACT foods and quantities the user selected ({foods_text}).
2. NEVER add, invent, or slip in any extra food items (such as dal, egg, shak, or salad) that the user did not select.
3. Never use markdown symbols like **, *, or ### — use ONLY the emoji headers and bullet dot (•) shown below so text renders cleanly without overlapping.
4. Put every bullet point on a separate line and keep it to 1 short, punchy line.

{format_template}
"""
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )
        clean_text = response.text.replace("**", "").replace("### ", "").strip()
        return clean_text
    except Exception as e:
        return f"AI request failed: {e}"