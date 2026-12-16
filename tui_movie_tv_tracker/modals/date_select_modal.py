import calendar
import datetime

from textual import on
from textual.containers import Container, Horizontal, Vertical
from textual.screen import ModalScreen
from textual.widgets import Button, Label, Select

MONTHS = list(calendar.month_name)[1:]

MIN_YEAR = 1940


class DateSelectModal(ModalScreen):
    BINDINGS = [("escape", "exit", "Close modal")]

    def __init__(self, media_title, prompt="", *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.media_title = media_title
        self.year = 0
        self.month = 0
        self.day = 0

    def compose(self):
        if len(self.media_title) > 32:
            self.media_title = self.media_title[:29] + "..."

        today = datetime.datetime.today()

        yield Vertical(
            Label(f'Watched "{self.media_title}" on:'),
            Horizontal(
                Select.from_values(
                    [y for y in range(today.year, MIN_YEAR - 1, -1)],
                    prompt="Year",
                    value=today.year,
                    allow_blank=False,
                    id="diary-entry-year",
                ),
                Select.from_values(
                    MONTHS,
                    prompt="Month",
                    value=today.strftime("%B"),
                    allow_blank=False,
                    id="diary-entry-month",
                ),
                Select.from_values(
                    [f"{today.day:02d}"],
                    prompt="Day",
                    value=f"{today.day:02d}",
                    allow_blank=False,
                    id="diary-entry-day",
                ),
            ),
            Container(Button("ADD", id="diary-entry-button")),
            classes="modal-container",
            id="diary-entry-modal",
        )

    @on(Select.Changed, "#diary-entry-year")
    @on(Select.Changed, "#diary-entry-month")
    def update_day_range(self):
        year = int(self.query_one("#diary-entry-year").selection)
        month = MONTHS.index(str(self.query_one("#diary-entry-month").selection)) + 1

        days_select = self.query_one("#diary-entry-day")

        month_day_range = calendar.monthrange(year, month)[1]
        days_select.set_options(
            [(f"{d:02d}", f"{d:02d}") for d in range(1, month_day_range + 1)]
        )

        today = datetime.datetime.today()
        if today.year == year and today.month == month:
            days_select.value = f"{today.day:02d}"

        self.year = year
        self.month = month

    @on(Select.Changed, "#diary-entry-day")
    def update_day_var(self):
        self.day = int(self.query_one("#diary-entry-day").selection)

    @on(Button.Pressed, "#diary-entry-button")
    def select_date(self):
        try:
            today = datetime.datetime.today()

            if self.year == today.year:
                if self.month > today.month or (
                    self.month == today.month and int(self.day) > today.day
                ):
                    raise Exception("Cannot select future date")

            date_str = f"{self.year}-{self.month:02d}-{self.day:02d}"
            self.dismiss(date_str)

        except Exception as e:
            self.app.notify(str(e), severity="warning")

    def action_exit(self):
        self.dismiss(None)
