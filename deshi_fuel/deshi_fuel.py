from typing import Dict
import reflex as rx

from .data import ACTIVITY_MULTIPLIERS, FOOD_NAMES, OIL_MULTIPLIERS
from .state import AppState

CARD_STYLE = {
    "bg": "#FFFFFF", "border_radius": "24px", "padding": "20px",
    "width": "100%", "box_shadow": "0 8px 24px rgba(15, 23, 42, 0.05)",
    "border": "1px solid #F1F5F9",
}


def macro_progress_bar(label: rx.Var, current: rx.Var, goal: rx.Var, pct: rx.Var, color: str) -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.text(label, font_size="12px", font_weight="700", color="#334155"),
            rx.spacer(),
            rx.text(f"{current} / {goal}g", font_size="12px", color="#64748B", font_weight="600"),
            width="100%",
        ),
        rx.box(
            rx.box(width=f"{pct}%", height="7px", bg=color, border_radius="999px", transition="width 0.3s ease"),
            width="100%", height="7px", bg="#F1F5F9", border_radius="999px", overflow="hidden",
        ),
        width="100%", spacing="1",
    )


def date_picker_bar() -> rx.Component:
    return rx.hstack(
        rx.icon_button(rx.icon("chevron-left", size=18), on_click=lambda: AppState.shift_date(-1), variant="ghost", size="2", radius="full", cursor="pointer"),
        rx.spacer(),
        rx.button(AppState.date_display, on_click=AppState.go_to_today, variant="ghost", color="#0F172A", font_weight="700", font_size="13px", radius="full", cursor="pointer"),
        rx.spacer(),
        rx.icon_button(rx.icon("chevron-right", size=18), on_click=lambda: AppState.shift_date(1), variant="ghost", size="2", radius="full", cursor="pointer"),
        width="100%", align="center", bg="#FFFFFF", border="1px solid #E2E8F0", border_radius="18px", padding_x="6px", padding_y="4px",
    )


def meal_row(meal: Dict) -> rx.Component:
    return rx.hstack(
        rx.center(rx.icon("utensils", size=15, color="#059669"), bg="#ECFDF5", border_radius="12px", width="36px", height="36px"),
        rx.vstack(
            rx.text(rx.cond(AppState.lang == "bn", meal["name_bn"], meal["name"]), font_weight="600", font_size="13px", color="#0F172A"),
            rx.text(f"{meal['category']} • {meal['servings']} {meal['unit']}", font_size="11px", color="#64748B"),
            spacing="0", align="start",
        ),
        rx.spacer(),
        rx.hstack(
            rx.text(f"{meal['cal']} kcal", font_weight="700", font_size="13px", color="#0F172A"),
            rx.icon_button(rx.icon("trash-2", size=13), size="1", variant="ghost", color_scheme="red", on_click=lambda: AppState.delete_meal(meal["id"])),
            spacing="1", align="center",
        ),
        width="100%", align="center", padding_y="9px", border_bottom="1px solid #F1F5F9",
    )


def draft_row(item: Dict) -> rx.Component:
    return rx.hstack(
        rx.vstack(
            rx.text(rx.cond(AppState.lang == "bn", item["name_bn"], item["name"]), font_weight="600", font_size="13px"),
            rx.text(f"{item['servings']} {item['unit']} • {item['category']}", font_size="11px", color="#64748B"),
            spacing="0", align="start",
        ),
        rx.spacer(),
        rx.badge(f"{item['cal']} kcal", color_scheme="green", variant="soft"),
        rx.icon_button(rx.icon("x", size=13), size="1", variant="ghost", color_scheme="red", on_click=lambda: AppState.remove_from_plate(item["id"])),
        width="100%", align="center", padding_y="6px", border_bottom="1px solid #F1F5F9",
    )

def home_view() -> rx.Component:
    return rx.vstack(
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.vstack(rx.text(AppState.t["remaining"], font_size="11px", font_weight="700", color="#D1FAE5"), rx.heading(f"{AppState.remaining_cal} kcal", size="7", color="#FFFFFF", font_weight="800"), spacing="0", align="start"),
                    rx.spacer(),
                    rx.badge(AppState.age_group, bg="rgba(255,255,255,0.22)", color="#FFFFFF", radius="full"),
                    width="100%", align="center",
                ),
                rx.box(rx.box(width=f"{AppState.cal_pct}%", height="8px", bg="#FFFFFF", border_radius="999px"), width="100%", height="8px", bg="rgba(255,255,255,0.25)", border_radius="999px", overflow="hidden"),
                rx.hstack(rx.text(f"{AppState.t['eaten']}: {AppState.total_cal} kcal", font_size="12px", color="#ECFDF5"), rx.spacer(), rx.text(f"{AppState.t['target']}: {AppState.calorie_goal} kcal", font_size="12px", color="#ECFDF5"), width="100%"),
                spacing="3", width="100%",
            ),
            bg="linear-gradient(135deg, #059669 0%, #10B981 100%)", border_radius="26px", padding="22px", width="100%", box_shadow="0 14px 28px rgba(16, 185, 129, 0.25)",
        ),
        rx.box(
            rx.vstack(
                rx.text(AppState.t["nutrition_progress"], font_weight="700", font_size="15px", color="#0F172A"),
                macro_progress_bar(AppState.t["protein"], AppState.total_p, AppState.protein_goal_g, AppState.p_pct, "#6366F1"),
                macro_progress_bar(AppState.t["carbs"], AppState.total_c, AppState.carbs_goal_g, AppState.c_pct, "#F59E0B"),
                macro_progress_bar(AppState.t["fat"], AppState.total_f, AppState.fat_goal_g, AppState.f_pct, "#F43F5E"),
                macro_progress_bar(AppState.t["fiber"], AppState.total_fiber, AppState.fiber_goal_g, AppState.fiber_pct, "#10B981"),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.center(rx.icon("sparkles", size=17, color="#7C3AED"), bg="#F3E8FF", border_radius="12px", width="36px", height="36px"),
                    rx.vstack(rx.text(AppState.t["ai_title"], font_weight="700", font_size="15px", color="#0F172A"), rx.text(AppState.t["ai_sub"], font_size="11px", color="#64748B"), spacing="0", align="start"),
                    width="100%", align="center",
                ),
                rx.hstack(
                    rx.input(
                        placeholder=rx.cond(AppState.lang == "bn", "অন্য খাবার লিখুন (যেমন: ঝালমুড়ি)", "Type any food (e.g., Jhalmuri)"),
                        value=AppState.ai_custom_food,
                        on_change=AppState.set_ai_custom_food,
                        flex="1",
                        size="2",
                    ),
                    rx.button("+", on_click=AppState.add_ai_custom_food, size="2", bg="#0F172A", color="#FFFFFF", radius="full", cursor="pointer"),
                    width="100%",
                    spacing="2",
                ),
                rx.flex(
                    rx.foreach(
                        FOOD_NAMES,
                        lambda fname: rx.button(
                            fname.split(" (")[0],
                            on_click=lambda: AppState.toggle_ai_food(fname),
                            size="1",
                            radius="full",
                            variant=rx.cond(AppState.ai_selected_items.to_string().contains(fname), "solid", "outline"),
                            color_scheme=rx.cond(AppState.ai_selected_items.to_string().contains(fname), "purple", "gray"),
                            cursor="pointer",
                        ),
                    ),
                    wrap="wrap",
                    spacing="2",
                    width="100%",
                ),
                rx.cond(
                    AppState.ai_selected_items.length() > 0,
                    rx.vstack(
                        rx.foreach(
                            AppState.ai_selected_items,
                            lambda item: rx.hstack(
                                rx.text(item["name"], font_size="12px", font_weight="600", color="#1E293B", flex="1"),
                                rx.hstack(
                                    rx.button("-", on_click=lambda: AppState.update_ai_qty(item["name"], -0.5), size="1", variant="soft", color_scheme="gray", radius="full"),
                                    rx.text(f"{item['qty']}x", font_size="12px", font_weight="700", min_width="32px", text_align="center"),
                                    rx.button("+", on_click=lambda: AppState.update_ai_qty(item["name"], 0.5), size="1", variant="soft", color_scheme="purple", radius="full"),
                                    rx.icon_button(rx.icon("x", size=12), on_click=lambda: AppState.toggle_ai_food(item["name"]), size="1", variant="ghost", color_scheme="red"),
                                    spacing="1",
                                    align="center",
                                ),
                                width="100%",
                                align="center",
                                padding_y="4px",
                                border_bottom="1px solid #E2E8F0",
                            ),
                        ),
                        width="100%",
                        padding="10px",
                        bg="#F8FAFC",
                        border_radius="12px",
                        spacing="1",
                    ),
                ),
                rx.button(rx.cond(AppState.ai_loading, AppState.t["ai_thinking"], AppState.t["ai_btn"]), on_click=AppState.run_ai_healthy_picker, loading=AppState.ai_loading, bg="#7C3AED", color="#FFFFFF", width="100%", size="2", radius="full", cursor="pointer"),
                rx.cond(
                    AppState.ai_response_text != "",
                    rx.box(
                        rx.text(
                            AppState.ai_response_text,
                            font_size="13px",
                            line_height="1.6",
                            color="#1E293B",
                            white_space="pre-wrap",
                            word_break="break-word",
                            width="100%",
                        ),
                        width="100%",
                        padding="14px",
                        bg="#F5F3FF",
                        border="1px solid #DDD6FE",
                        border_radius="14px",
                        overflow_x="hidden",
                    ),
                ),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        rx.box(
            rx.vstack(
                rx.hstack(rx.text(AppState.t["hydration"], font_weight="700", font_size="15px"), rx.spacer(), rx.text(f"{AppState.water_ml} / {AppState.water_goal_ml} ml", font_size="12px", color="#0284C7", font_weight="600"), width="100%"),
                rx.box(rx.box(width=f"{AppState.water_pct}%", height="8px", bg="#0EA5E9", border_radius="999px"), width="100%", height="8px", bg="#F1F5F9", border_radius="999px", overflow="hidden"),
                rx.hstack(
                    rx.button("+250 ml", on_click=lambda: AppState.add_water(250), size="2", radius="full", bg="#0EA5E9", color="#FFFFFF", flex="1"),
                    rx.button("+500 ml", on_click=lambda: AppState.add_water(500), size="2", radius="full", bg="#E0F2FE", color="#0369A1", flex="1"),
                    rx.icon_button(rx.icon("rotate-ccw", size=14), on_click=AppState.undo_water, size="2", radius="full", variant="soft", color_scheme="gray"),
                    width="100%", spacing="2",
                ),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        rx.box(
            rx.vstack(
                rx.hstack(rx.text(AppState.t["todays_meals"], font_weight="700", font_size="15px"), rx.spacer(), rx.button(AppState.t["log_meal_btn"], size="1", radius="full", bg="#0F172A", color="#FFFFFF", on_click=lambda: AppState.set_tab("add")), width="100%", align="center"),
                rx.cond(AppState.meals.length() > 0, rx.vstack(rx.foreach(AppState.meals, meal_row), width="100%", spacing="0"), rx.text(AppState.t["no_meals"], font_size="13px", color="#94A3B8")),
                spacing="2", width="100%",
            ),
            **CARD_STYLE,
        ),
        spacing="4", width="100%",
    )



def add_meal_view() -> rx.Component:
    return rx.vstack(
        rx.box(
            rx.vstack(
                rx.heading(AppState.t["log_heading"], size="5"),
                rx.select(FOOD_NAMES, value=AppState.selected_food_name, on_change=AppState.set_selected_food_name, width="100%", size="3"),
                rx.cond(AppState.lang == "bn", rx.text(AppState.selected_food_display, font_size="13px", color="#059669", font_weight="600")),
                rx.hstack(
                    rx.select(["Breakfast", "Lunch", "Dinner", "Snacks"], value=AppState.selected_category, on_change=AppState.set_selected_category, flex="1", size="3"),
                    rx.select(["Servings", "Grams"], value=AppState.amount_mode, on_change=AppState.set_amount_mode, flex="1", size="3"),
                    width="100%", spacing="2",
                ),
                rx.hstack(
                    rx.input(placeholder=AppState.amount_label, value=AppState.amount_str, on_change=AppState.set_amount_str, type="number", flex="1", size="3"),
                    rx.select(list(OIL_MULTIPLIERS.keys()), value=AppState.selected_oil, on_change=AppState.set_selected_oil, flex="1", size="3"),
                    width="100%", spacing="2",
                ),
                rx.vstack(rx.text(f"{AppState.t['estimate']}: {AppState.preview_cal} kcal", font_weight="800", color="#059669"), rx.text(AppState.preview_macros, font_size="12px", color="#047857"), width="100%", padding="12px", bg="#ECFDF5", border_radius="14px", spacing="0", align="start"),
                rx.button(AppState.t["add_to_plate"], on_click=AppState.add_to_plate, bg="#0F172A", color="#FFFFFF", width="100%", size="3", radius="full"),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        rx.cond(
            AppState.draft_items.length() > 0,
            rx.box(
                rx.vstack(
                    rx.text(f"{AppState.t['your_plate']} ({AppState.plate_total_cal} kcal)", font_weight="700", font_size="15px"),
                    rx.vstack(rx.foreach(AppState.draft_items, draft_row), width="100%", spacing="0"),
                    rx.button(AppState.t["save_all"], on_click=AppState.save_plate, bg="#059669", color="#FFFFFF", width="100%", size="3", radius="full"),
                    spacing="3", width="100%",
                ),
                **CARD_STYLE,
            ),
        ),
        spacing="4", width="100%",
    )


def profile_view() -> rx.Component:
    return rx.vstack(
        rx.box(
            rx.vstack(
                rx.heading(AppState.t["calc_heading"], size="5"),
                rx.text(AppState.t["calc_sub"], font_size="12px", color="#64748B"),
                rx.hstack(
                    rx.vstack(rx.text(AppState.t["age"], font_size="11px", font_weight="700"), rx.input(value=AppState.age_str, on_change=AppState.set_age_str, type="number", width="100%"), flex="1", spacing="1", align="start"),
                    rx.vstack(rx.text(AppState.t["sex"], font_size="11px", font_weight="700"), rx.select(["Male", "Female"], value=AppState.sex, on_change=AppState.set_sex, width="100%"), flex="1", spacing="1", align="start"),
                    width="100%", spacing="2",
                ),
                rx.hstack(
                    rx.vstack(rx.text(AppState.t["weight"], font_size="11px", font_weight="700"), rx.input(value=AppState.weight_str, on_change=AppState.set_weight_str, type="number", width="100%"), flex="1", spacing="1", align="start"),
                    rx.vstack(rx.text(AppState.t["height"], font_size="11px", font_weight="700"), rx.input(value=AppState.height_str, on_change=AppState.set_height_str, type="number", width="100%"), flex="1", spacing="1", align="start"),
                    width="100%", spacing="2",
                ),
                rx.vstack(rx.text(AppState.t["activity"], font_size="11px", font_weight="700"), rx.select(list(ACTIVITY_MULTIPLIERS.keys()), value=AppState.activity_level, on_change=AppState.set_activity_level, width="100%"), width="100%", spacing="1", align="start"),
                rx.button(AppState.t["save_targets"], on_click=AppState.save_profile_and_recalculate, bg="#059669", color="#FFFFFF", width="100%", size="3", radius="full"),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        rx.box(
            rx.vstack(
                rx.hstack(rx.text(AppState.t["account_heading"], font_weight="700", font_size="15px"), rx.spacer(), rx.badge(rx.cond(AppState.is_guest, "Guest", "Registered"), color_scheme=rx.cond(AppState.is_guest, "amber", "green"), radius="full"), width="100%", align="center"),
                rx.text(f"ID: {AppState.owner_id}", font_size="11px", color="#64748B", font_family="monospace"),
                rx.cond(
                    AppState.is_guest,
                    rx.vstack(
                        rx.text("Upgrade to save & transfer your guest data to a permanent account:", font_size="12px", color="#475569"),
                        rx.input(placeholder="Email", value=AppState.auth_email, on_change=AppState.set_auth_email, width="100%"),
                        rx.input(placeholder="Password (6+ chars)", value=AppState.auth_password, on_change=AppState.set_auth_password, type="password", width="100%"),
                        rx.hstack(
                            rx.button("Create Account", on_click=AppState.upgrade_guest_to_account, bg="#0F172A", color="#FFFFFF", flex="1", radius="full"),
                            rx.button("Sign In", on_click=AppState.sign_in_account, variant="outline", flex="1", radius="full"),
                            width="100%", spacing="2",
                        ),
                        width="100%", spacing="2",
                    ),
                    rx.text(f"Signed in as {AppState.user_email}", font_size="13px", color="#059669", font_weight="600"),
                ),
                rx.cond(AppState.status_msg != "", rx.text(AppState.status_msg, font_size="12px", color="#059669", font_weight="600")),
                spacing="3", width="100%",
            ),
            **CARD_STYLE,
        ),
        spacing="4", width="100%",
    )


def bottom_nav() -> rx.Component:
    def nav_btn(label: rx.Var, icon_name: str, tab: str) -> rx.Component:
        active = AppState.active_tab == tab
        return rx.button(
            rx.vstack(rx.icon(icon_name, size=20), rx.text(label, font_size="11px", font_weight="600"), spacing="1", align="center"),
            on_click=lambda: AppState.set_tab(tab), variant="ghost",
            bg=rx.cond(active, "#ECFDF5", "transparent"), color=rx.cond(active, "#059669", "#64748B"),
            border_radius="18px", flex="1", height="52px", cursor="pointer",
        )

    return rx.box(
        rx.hstack(nav_btn(AppState.t["nav_home"], "home", "home"), nav_btn(AppState.t["nav_add"], "plus-circle", "add"), nav_btn(AppState.t["nav_profile"], "user", "profile"), width="100%", spacing="2"),
        position="fixed", bottom="12px", left="50%", transform="translateX(-50%)",
        width="calc(100% - 32px)", max_width="448px", padding="6px",
        bg="rgba(255, 255, 255, 0.92)", backdrop_filter="blur(12px)",
        border="1px solid #E2E8F0", border_radius="24px", box_shadow="0 12px 30px rgba(15, 23, 42, 0.10)", z_index="50",
    )


def index() -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.heading("DeshiFuel", size="6", color="#0F172A", font_weight="800"),
                rx.spacer(),
                rx.hstack(
                    rx.button(rx.cond(AppState.lang == "en", "EN | বাংলা", "বাংলা | EN"), on_click=AppState.toggle_lang, size="1", variant="outline", color_scheme="green", radius="full", cursor="pointer"),
                    rx.badge(rx.cond(AppState.is_guest, AppState.t["guest_mode"], AppState.t["synced"]), variant="soft", color_scheme=rx.cond(AppState.is_guest, "amber", "green"), radius="full"),
                    spacing="2", align="center",
                ),
                width="100%", align="center",
            ),
            date_picker_bar(),
            rx.match(AppState.active_tab, ("home", home_view()), ("add", add_meal_view()), ("profile", profile_view()), home_view()),
            max_width="480px", width="100%", margin="0 auto", padding="18px", padding_bottom="96px", spacing="4",
        ),
        bottom_nav(),
        bg="#F4F6F9", min_height="100vh", width="100%",
        on_mount=AppState.init_session,
    )


app = rx.App(theme=rx.theme(appearance="light", accent_color="green", radius="large"))
app.add_page(index, route="/", title="DeshiFuel — Personalized Nutrition & AI Meal Picker")