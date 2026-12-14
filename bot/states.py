from aiogram.fsm.state import State, StatesGroup


class SearchState(StatesGroup):
    waiting_for_query = State()


class NoteState(StatesGroup):
    waiting_for_note = State()

class PlanReminderState(StatesGroup):
    waiting_for_time = State()


class DailyTimeState(StatesGroup):
    waiting_for_time = State()
