from aiogram.fsm.state import State, StatesGroup


class StockState(StatesGroup):
    name_stock = State()


class PromocodeState(StatesGroup):
    promocode = State()