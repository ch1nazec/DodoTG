from aiogram.utils.keyboard import ReplyKeyboardBuilder


def reply_build(
    reply: str | list,
    row_width: int | list = 1,  # Переименовали для ясности
    **kwargs,
):
    if isinstance(reply, str):
        reply = [reply]
    if isinstance(row_width, int):
        row_width = [row_width]
    
    reply_builder = ReplyKeyboardBuilder()
    [reply_builder.button(text=elem) for elem in reply]
    
    reply_builder.adjust(*row_width)
    
    return reply_builder.as_markup(
        resize_keyboard=True, 
        row_width=row_width,  # Управляем количеством кнопок в строке
        one_time_keyboard=True, 
        **kwargs
    )