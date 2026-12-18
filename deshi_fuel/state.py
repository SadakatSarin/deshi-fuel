from datetime import date, timedelta
from typing import Dict, List
import uuid
import reflex as rx
import sqlmodel

from .ai import ask_ai_for_healthy_meal
from .data import (
    BD_FOODS,
    FOOD_NAMES,
    FOOD_NAMES_BN,
    I18N,
    OIL_MULTIPLIERS,
    calculate_nutrition_targets,
    get_base_grams,
    hash_password,
    today_str,
    verify_password,
)
from .models import MealLog, UserAccount, UserProfile, WaterLog


class AppState(rx.State):
    stored_guest_id: str = rx.LocalStorage("", name="deshifuel_guest_id")
    lang: str = rx.LocalStorage("en", name="deshifuel_lang")
    owner_id: str = ""
    user_email: str = ""
    is_guest: bool = True

    active_tab: str = "home"
    selected_date: str = date.today().isoformat()
    status_msg: str = ""

    # Profile
    age_str: str = "25"
    sex: str = "Male"
    weight_str: str = "70"
    height_str: str = "172"
    activity_level: str = "Lightly Active (1–3 days/wk)"
    age_group: str = "Adult Man"

    # Targets
    calorie_goal: int = 2200
    protein_goal_g: int = 110
    carbs_goal_g: int = 280
    fat_goal_g: int = 61
    fiber_goal_g: int = 38
    water_goal_ml: int = 2500

    # Logs
    water_ml: int = 0
    meals: List[Dict] = []

    # Meal Builder
    selected_food_name: str = FOOD_NAMES[0]
    selected_category: str = "Breakfast"
    selected_oil: str = "Regular (1.0x)"
    amount_mode: str = "Servings"
    amount_str: str = "1"
    draft_items: List[Dict] = []
    draft_next_id: int = 1

   # AI Picker
    ai_selected_items: List[Dict] = []  # [{"name": "Sada Bhat", "qty": 1.0}]
    ai_custom_food: str = ""
    ai_response_text: str = ""
    ai_loading: bool = False

    # Auth
    auth_email: str = ""
    auth_password: str = ""

    def toggle_lang(self):
        self.lang = "bn" if self.lang == "en" else "en"

    def shift_date(self, days: int):
        current = date.fromisoformat(self.selected_date)
        self.selected_date = (current + timedelta(days=days)).isoformat()
        self.load_logs_for_date()

    def go_to_today(self):
        self.selected_date = today_str()
        self.load_logs_for_date()

    def set_tab(self, tab: str):
        self.active_tab = tab
        self.status_msg = ""

    def set_age_str(self, val: str): self.age_str = val
    def set_sex(self, val: str): self.sex = val
    def set_weight_str(self, val: str): self.weight_str = val
    def set_height_str(self, val: str): self.height_str = val
    def set_activity_level(self, val: str): self.activity_level = val
    def set_selected_food_name(self, val: str): self.selected_food_name = val
    def set_selected_category(self, val: str): self.selected_category = val
    def set_selected_oil(self, val: str): self.selected_oil = val
    def set_amount_str(self, val: str): self.amount_str = val
    def set_auth_email(self, val: str): self.auth_email = val
    def set_auth_password(self, val: str): self.auth_password = val

    def set_amount_mode(self, mode: str):
        self.amount_mode = mode
        self.amount_str = (
            str(int(get_base_grams(self._get_selected_food()))) if mode == "Grams" else "1"
        )

    def set_ai_custom_food(self, val: str):
        self.ai_custom_food = val

    def toggle_ai_food(self, food_name: str):
        existing = [i for i in self.ai_selected_items if i["name"] == food_name]
        if existing:
            self.ai_selected_items = [i for i in self.ai_selected_items if i["name"] != food_name]
        else:
            self.ai_selected_items = self.ai_selected_items + [{"name": food_name, "qty": 1.0}]

    def update_ai_qty(self, food_name: str, delta: float):
        updated = []
        for item in self.ai_selected_items:
            if item["name"] == food_name:
                new_qty = round(max(0.5, item["qty"] + delta), 1)
                updated.append({"name": food_name, "qty": new_qty})
            else:
                updated.append(item)
        self.ai_selected_items = updated

    def add_ai_custom_food(self):
        name = self.ai_custom_food.strip()
        if not name:
            return
        if not any(i["name"].lower() == name.lower() for i in self.ai_selected_items):
            self.ai_selected_items = self.ai_selected_items + [{"name": name, "qty": 1.0}]
        self.ai_custom_food = ""

    def run_ai_healthy_picker(self):
        if not self.ai_selected_items:
            self.ai_response_text = (
                "Please select or add at least 1 food above first."
                if self.lang == "en"
                else "অনুগ্রহ করে উপরে কমপক্ষে ১টি খাবার সিলেক্ট বা যোগ করুন।"
            )
            return

        self.ai_loading = True
        yield
        formatted_foods = [f"{i['name']} (Qty: {i['qty']})" for i in self.ai_selected_items]
        rem_cal = max(100, self.calorie_goal - sum(m["cal"] for m in self.meals))
        rem_p = max(0, self.protein_goal_g - sum(m["p"] for m in self.meals))
        rem_fiber = max(0, self.fiber_goal_g - sum(m["fiber"] for m in self.meals))
        self.ai_response_text = ask_ai_for_healthy_meal(
            formatted_foods, rem_cal, rem_p, rem_fiber, self.age_group, self.lang
        )
        self.ai_loading = False

    def init_session(self):
        if not self.stored_guest_id:
            self.stored_guest_id = f"guest_{uuid.uuid4().hex[:12]}"
        self.owner_id = self.stored_guest_id
        self.selected_date = today_str()

        with rx.session() as session:
            acct = session.exec(
                sqlmodel.select(UserAccount).where(UserAccount.owner_id == self.owner_id)
            ).first()
            if not acct:
                acct = UserAccount(
                    owner_id=self.owner_id, email="", password_hash="",
                    is_guest=True, created_at=today_str(),
                )
                session.add(acct)
                session.commit()
                session.refresh(acct)
            self.is_guest = acct.is_guest
            self.user_email = acct.email

            prof = session.exec(
                sqlmodel.select(UserProfile).where(UserProfile.owner_id == self.owner_id)
            ).first()
            if not prof:
                targets = calculate_nutrition_targets(25.0, "Male", 70.0, 172.0, self.activity_level)
                prof = UserProfile(
                    owner_id=self.owner_id, age_years=25.0, sex="Male",
                    weight_kg=70.0, height_cm=172.0, activity_level=self.activity_level, **targets
                )
                session.add(prof)
                session.commit()
                session.refresh(prof)

            self.age_str = str(prof.age_years).rstrip("0").rstrip(".") if "." in str(prof.age_years) else str(prof.age_years)
            self.sex = prof.sex
            self.weight_str = str(prof.weight_kg)
            self.height_str = str(prof.height_cm)
            self.activity_level = prof.activity_level
            self.age_group = prof.age_group
            self.calorie_goal = prof.calorie_goal
            self.protein_goal_g = prof.protein_goal_g
            self.carbs_goal_g = prof.carbs_goal_g
            self.fat_goal_g = prof.fat_goal_g
            self.fiber_goal_g = prof.fiber_goal_g
            self.water_goal_ml = prof.water_goal_ml

        self.load_logs_for_date()

    def load_logs_for_date(self):
        with rx.session() as session:
            rows = session.exec(
                sqlmodel.select(MealLog).where(
                    MealLog.owner_id == self.owner_id, MealLog.log_date == self.selected_date
                )
            ).all()
            self.meals = [
                {
                    "id": r.id, "name": r.name, "name_bn": FOOD_NAMES_BN.get(r.name, r.name),
                    "category": r.category, "servings": r.servings, "unit": r.unit,
                    "oil": r.oil, "cal": r.cal, "p": r.p, "c": r.c, "f": r.f, "fiber": r.fiber,
                }
                for r in rows
            ]
            water_rows = session.exec(
                sqlmodel.select(WaterLog).where(
                    WaterLog.owner_id == self.owner_id, WaterLog.log_date == self.selected_date
                )
            ).all()
            self.water_ml = sum(w.amount_ml for w in water_rows)

    def save_profile_and_recalculate(self):
        try:
            age = max(0.1, min(110.0, float(self.age_str)))
            weight = max(2.0, min(300.0, float(self.weight_str)))
            height = max(40.0, min(240.0, float(self.height_str)))
        except ValueError:
            self.status_msg = "Please enter valid numbers for Age, Weight, and Height."
            return

        targets = calculate_nutrition_targets(age, self.sex, weight, height, self.activity_level)
        with rx.session() as session:
            prof = session.exec(
                sqlmodel.select(UserProfile).where(UserProfile.owner_id == self.owner_id)
            ).first()
            if prof:
                prof.age_years, prof.sex = age, self.sex
                prof.weight_kg, prof.height_cm = weight, height
                prof.activity_level = self.activity_level
                for k, v in targets.items():
                    setattr(prof, k, v)
                session.add(prof)
                session.commit()

        for k, v in targets.items():
            setattr(self, k, v)
        self.status_msg = f"Updated targets for {self.age_group} ({self.calorie_goal} kcal/day)."

    def upgrade_guest_to_account(self):
        email = self.auth_email.strip().lower()
        pw = self.auth_password.strip()
        if "@" not in email or len(pw) < 6:
            self.status_msg = "Enter a valid email and password (min 6 characters)."
            return
        with rx.session() as session:
            if session.exec(sqlmodel.select(UserAccount).where(UserAccount.email == email)).first():
                self.status_msg = "That email is already registered. Use Sign In instead."
                return
            acct = session.exec(sqlmodel.select(UserAccount).where(UserAccount.owner_id == self.owner_id)).first()
            if acct:
                acct.email, acct.password_hash, acct.is_guest = email, hash_password(pw), False
                session.add(acct)
                session.commit()
        self.is_guest, self.user_email, self.auth_password = False, email, ""
        self.status_msg = "Account created! All your Guest data has been transferred."

    def sign_in_account(self):
        email = self.auth_email.strip().lower()
        pw = self.auth_password.strip()
        with rx.session() as session:
            acct = session.exec(sqlmodel.select(UserAccount).where(UserAccount.email == email)).first()
            if not acct or not verify_password(pw, acct.password_hash):
                self.status_msg = "Invalid email or password."
                return
            self.stored_guest_id = acct.owner_id
            self.owner_id, self.user_email, self.is_guest, self.auth_password = acct.owner_id, acct.email, False, ""
        self.init_session()
        self.status_msg = f"Signed in as {email}."

    def add_water(self, amount: int):
        with rx.session() as session:
            session.add(WaterLog(owner_id=self.owner_id, log_date=self.selected_date, amount_ml=amount))
            session.commit()
        self.load_logs_for_date()

    def undo_water(self):
        with rx.session() as session:
            last = session.exec(
                sqlmodel.select(WaterLog)
                .where(WaterLog.owner_id == self.owner_id, WaterLog.log_date == self.selected_date)
                .order_by(WaterLog.id.desc())
            ).first()
            if last:
                session.delete(last)
                session.commit()
        self.load_logs_for_date()

    def delete_meal(self, meal_id: int):
        with rx.session() as session:
            meal = session.exec(
                sqlmodel.select(MealLog).where(MealLog.id == meal_id, MealLog.owner_id == self.owner_id)
            ).first()
            if meal:
                session.delete(meal)
                session.commit()
        self.load_logs_for_date()

    def _get_selected_food(self) -> Dict:
        return next(f for f in BD_FOODS if f["name"] == self.selected_food_name)

    def _calc_preview(self) -> Dict:
        food = self._get_selected_food()
        base_g = get_base_grams(food)
        try:
            raw_val = max(0.1, float(self.amount_str))
        except ValueError:
            raw_val = base_g if self.amount_mode == "Grams" else 1.0

        if self.amount_mode == "Grams":
            ratio, disp_qty, disp_unit = raw_val / base_g, round(raw_val), "g"
        else:
            ratio, disp_qty, disp_unit = raw_val, round(raw_val, 1), food["unit"]

        mult = OIL_MULTIPLIERS.get(self.selected_oil, 1.0)
        base_fiber = food.get("fiber", round(food["c"] * 0.08))
        return {
            "servings": disp_qty, "unit": disp_unit,
            "cal": round(food["cal"] * ratio * mult), "p": round(food["p"] * ratio * mult),
            "c": round(food["c"] * ratio * mult), "f": round(food["f"] * ratio * mult),
            "fiber": round(base_fiber * ratio),
        }

    def add_to_plate(self):
        food = self._get_selected_food()
        self.draft_items.append({
            "id": self.draft_next_id, "name": food["name"],
            "name_bn": FOOD_NAMES_BN.get(food["name"], food["name"]),
            "category": self.selected_category, "oil": self.selected_oil, **self._calc_preview(),
        })
        self.draft_next_id += 1

    def remove_from_plate(self, item_id: int):
        self.draft_items = [i for i in self.draft_items if i["id"] != item_id]

    def save_plate(self):
        if not self.draft_items:
            self.add_to_plate()
        with rx.session() as session:
            for item in self.draft_items:
                session.add(MealLog(
                    owner_id=self.owner_id, log_date=self.selected_date, name=item["name"],
                    category=item["category"], servings=item["servings"], unit=item["unit"],
                    oil=item["oil"], cal=item["cal"], p=item["p"], c=item["c"],
                    f=item["f"], fiber=item["fiber"],
                ))
            session.commit()
        self.draft_items = []
        self.load_logs_for_date()
        self.active_tab = "home"

    # Computed Vars
    @rx.var
    def t(self) -> Dict[str, str]: return I18N.get(self.lang, I18N["en"])
    @rx.var
    def date_display(self) -> str:
        sel, tod, tr = date.fromisoformat(self.selected_date), date.today(), I18N.get(self.lang, I18N["en"])
        if sel == tod: return f"{tr['today']} • {sel.strftime('%b %d')}"
        if sel == tod - timedelta(days=1): return f"{tr['yesterday']} • {sel.strftime('%b %d')}"
        if sel == tod + timedelta(days=1): return f"{tr['tomorrow']} • {sel.strftime('%b %d')}"
        return sel.strftime("%a, %b %d")
    @rx.var
    def selected_food_display(self) -> str:
        return FOOD_NAMES_BN.get(self.selected_food_name, self.selected_food_name) if self.lang == "bn" else self.selected_food_name
    @rx.var
    def total_cal(self) -> int: return sum(m["cal"] for m in self.meals)
    @rx.var
    def remaining_cal(self) -> int: return max(0, self.calorie_goal - self.total_cal)
    @rx.var
    def cal_pct(self) -> int: return 0 if self.calorie_goal <= 0 else min(100, int((self.total_cal / self.calorie_goal) * 100))
    @rx.var
    def total_p(self) -> int: return sum(m["p"] for m in self.meals)
    @rx.var
    def total_c(self) -> int: return sum(m["c"] for m in self.meals)
    @rx.var
    def total_f(self) -> int: return sum(m["f"] for m in self.meals)
    @rx.var
    def total_fiber(self) -> int: return sum(m["fiber"] for m in self.meals)
    @rx.var
    def p_pct(self) -> int: return 0 if self.protein_goal_g <= 0 else min(100, int((self.total_p / self.protein_goal_g) * 100))
    @rx.var
    def c_pct(self) -> int: return 0 if self.carbs_goal_g <= 0 else min(100, int((self.total_c / self.carbs_goal_g) * 100))
    @rx.var
    def f_pct(self) -> int: return 0 if self.fat_goal_g <= 0 else min(100, int((self.total_f / self.fat_goal_g) * 100))
    @rx.var
    def fiber_pct(self) -> int: return 0 if self.fiber_goal_g <= 0 else min(100, int((self.total_fiber / self.fiber_goal_g) * 100))
    @rx.var
    def water_pct(self) -> int: return 0 if self.water_goal_ml <= 0 else min(100, int((self.water_ml / self.water_goal_ml) * 100))
    @rx.var
    def preview_cal(self) -> int: return self._calc_preview()["cal"]
    @rx.var
    def preview_macros(self) -> str:
        e = self._calc_preview()
        return f"P {e['p']}g • C {e['c']}g • F {e['f']}g • Fiber {e['fiber']}g"
    @rx.var
    def plate_total_cal(self) -> int: return sum(i["cal"] for i in self.draft_items)
    @rx.var
    def amount_label(self) -> str: return "Grams (g)" if self.amount_mode == "Grams" else "Servings (qty)"