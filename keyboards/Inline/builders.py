from aiogram.utils.keyboard import InlineKeyboardBuilder


def build_inline(
    name_button: str | list,
    name_callback: str | list,
    sizes: int | list[int]=2,
    **kwargs,):
    
    builder = InlineKeyboardBuilder()
    
    if isinstance(name_button, str):
        name_button = [name_button]
    if isinstance(name_callback, str):
        name_callback = [name_callback]
    if isinstance(sizes, int):
        sizes = [sizes]
    
    
    [builder.button(text=name, callback_data=callback) for name, callback in zip(name_button, name_callback)]
    
    builder.adjust(*sizes)
    return builder.as_markup(**kwargs)