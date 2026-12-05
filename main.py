# Schedule Shift App Dec 4 2026

from datetime import datetime, timedelta
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.core.window import Window

# Optional: Set a dark background color for better readability on phones
Window.clearcolor = (0.12, 0.12, 0.14, 1)


def adjust_schedule(a_wake_up_str: str):
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M",
        "%Y-%m-%d %I:%M %p",
        "%H:%M:%S",
        "%H:%M",
        "%I:%M %p",
    ]

    a_wake_up = None
    for fmt in formats:
        try:
            a_wake_up = datetime.strptime(a_wake_up_str.strip(), fmt)
            break
        except ValueError:
            continue

    if a_wake_up is None:
        raise ValueError("Invalid format.\nTry '06:30 AM' or '14:30'.")

    base_date = a_wake_up.date()
    baseline = {
        "wake_up": datetime.combine(base_date, datetime.min.time()) + timedelta(hours=5),   # 5:00 AM
        "day_start": datetime.combine(base_date, datetime.min.time()) + timedelta(hours=9), # 9:00 AM
        "day_end": datetime.combine(base_date, datetime.min.time()) + timedelta(hours=17),  # 5:00 PM
        "bedtime": datetime.combine(base_date, datetime.min.time()) + timedelta(hours=22),  # 10:00 PM
    }

    offset = a_wake_up - baseline["wake_up"]

    adjusted = {
        "a_wake_up": a_wake_up,
        "a_day_start": baseline["day_start"] + offset,
        "a_day_end": baseline["day_end"] + offset,
        "a_bedtime": baseline["bedtime"] + offset,
    }

    return adjusted, offset


class ScheduleApp(App):
    def build(self):
        self.title = "Adjusted Schedule"
       
        # Main vertical container with mobile-friendly padding and spacing
        layout = BoxLayout(orientation="vertical", padding=40, spacing=25)

        # Header
        header = Label(
            text="Wake-Up Schedule Adjuster",
            font_size="24sp",
            bold=True,
            size_hint=(1, 0.15),
        )
        layout.add_widget(header)

        # Timestamp Input Box
        self.time_input = TextInput(
            hint_text="Enter wake time (e.g. 06:30 AM)",
            multiline=False,
            font_size="20sp",
            halign="center",
            padding_y=[20, 20],
            size_hint=(1, 0.15),
        )
        layout.add_widget(self.time_input)

        # Button Row
        btn_layout = BoxLayout(orientation="horizontal", spacing=15, size_hint=(1, 0.15))

        calc_btn = Button(
            text="Calculate",
            font_size="18sp",
            bold=True,
            background_color=(0.2, 0.6, 0.86, 1),
        )
        calc_btn.bind(on_press=self.on_calculate)

        now_btn = Button(
            text="Wake Up Now",
            font_size="18sp",
            bold=True,
            background_color=(0.18, 0.8, 0.44, 1),
        )
        now_btn.bind(on_press=self.on_wake_now)

        btn_layout.add_widget(calc_btn)
        btn_layout.add_widget(now_btn)
        layout.add_widget(btn_layout)

        # Results Display
        self.result_label = Label(
            text="Enter a time or tap 'Wake Up Now'",
            font_size="20sp",
            halign="center",
            valign="top",
            size_hint=(1, 0.55),
        )
        self.result_label.bind(size=self.result_label.setter("text_size"))
        layout.add_widget(self.result_label)

        return layout

    def on_wake_now(self, instance):
        # Fills input with current phone time and calculates immediately
        now_str = datetime.now().strftime("%I:%M %p")
        self.time_input.text = now_str
        self.on_calculate(instance)

    def on_calculate(self, instance):
        user_text = self.time_input.text
        try:
            schedule, shift = adjust_schedule(user_text)
           
            # Format shift cleanly (handles negative offsets cleanly)
            total_mins = int(shift.total_seconds() // 60)
            sign = "+" if total_mins >= 0 else "-"
            hours, mins = divmod(abs(total_mins), 60)
            shift_str = f"{sign}{hours}h {mins}m"

            output_lines = [
                f"Shift from 5:00 AM:  {shift_str}\n",
                f"a_wake_up:    {schedule['a_wake_up'].strftime('%I:%M %p')}",
                f"a_day_start:  {schedule['a_day_start'].strftime('%I:%M %p')}",
                f"a_day_end:    {schedule['a_day_end'].strftime('%I:%M %p')}",
                f"a_bedtime:    {schedule['a_bedtime'].strftime('%I:%M %p')}",
            ]
            self.result_label.text = "\n".join(output_lines)
        except ValueError as e:
            self.result_label.text = str(e)


if __name__ == "__main__":
    ScheduleApp().run()