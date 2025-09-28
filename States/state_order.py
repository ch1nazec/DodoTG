from aiogram.fsm.state import State, StatesGroup


class OrderState(StatesGroup):
    order_name = State()
    price = State()


class DeleteBacketState(StatesGroup):
    order_name = State()
    order_score = State()
    score = State()