import reflex as rx


class UserAccount(rx.Model, table=True):
    owner_id: str
    email: str
    password_hash: str
    is_guest: bool = True
    created_at: str


class UserProfile(rx.Model, table=True):
    owner_id: str
    age_years: float = 25.0
    sex: str = "Male"
    weight_kg: float = 70.0
    height_cm: float = 172.0
    activity_level: str = "Lightly Active (1–3 days/wk)"
    age_group: str = "Adult Man"
    calorie_goal: int = 2200
    protein_goal_g: int = 110
    carbs_goal_g: int = 280
    fat_goal_g: int = 61
    fiber_goal_g: int = 38
    water_goal_ml: int = 2500


class MealLog(rx.Model, table=True):
    owner_id: str
    log_date: str
    name: str
    category: str
    servings: float
    unit: str
    oil: str
    cal: int
    p: int
    c: int
    f: int
    fiber: int = 0


class WaterLog(rx.Model, table=True):
    owner_id: str
    log_date: str
    amount_ml: int