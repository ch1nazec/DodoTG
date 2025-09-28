from collections import Counter

from motor.core import AgnosticBase
from aiogram.types import CallbackQuery, Message


async def check_birthday(id: int, db: AgnosticBase) -> bool:
    try:
        check = (await db.users.find_one({'_id': id})).get('birth_date')
        return True if check else False
    except BaseException as err:
        return False
    

async def get_kb_menu(db: AgnosticBase) -> tuple[list[str], list[str]]:
    get_button = await db.menu.find().to_list(None)
    name_button = [elem.get('name') for elem in get_button] + ['Корзина', 'НАЗАД']
    name_callback = [elem.get('callback_name') for elem in get_button] + ['korzina', 'back_account']
    
    return name_button, name_callback


async def get_balance_basket(callback: CallbackQuery | Message, db: AgnosticBase,) -> tuple[dict, dict]:
    get_korzina = await db.users.find_one({'_id': callback.from_user.id},)
    balance = get_korzina.get('balance')
    basket = get_korzina.get('basket')
    
    return balance, basket


async def percent_change(mess: Message | CallbackQuery, pay: int, db: AgnosticBase, percent: int = None):
    if percent is None:
        percent = (await db.users.find_one({'_id': mess.from_user.id},)).get('promocode_user')
    if not percent:
        return pay
    else:
        return pay - (pay * (percent / 100))


async def remove_product_async(collection, user_id, product_name):
    user = await collection.find_one({"_id": user_id})
    if not user or "basket" not in user:
        return False
    
    basket = user["basket"]
    new_basket = []
    removed = False
    
    for item in basket:
        if not removed:
            # Проверяем все ключи элемента
            item_contains_product = any(
                product_name.lower() in key.lower() 
                for key in item.keys()
            )
            
            if item_contains_product:
                removed = True
                continue  # Пропускаем этот элемент (удаляем)
        
        new_basket.append(item)
    
    if removed:
        await collection.update_one(
            {"_id": user_id},
            {"$set": {"basket": new_basket}}
        )
    
    return removed


def unique_dict(dont_unique_dict: dict) -> dict:
    merge_data = {}
    for d in dont_unique_dict:
        merge_data.update(d)
    return merge_data


def count_products(dict_product: dict) -> dict:
    return Counter([k for elem in dict_product for k in elem.keys()])


def create_from_kb(dicts: dict) -> list[str]:
    '''
    Функция получает словарь
    и возвращает список строк:
    название продукта и его кол-во (если несколько)
    '''
    
    dict_counter = count_products(dicts)
    merge_data = unique_dict(dicts)
    
    string_result = [f'{k}: {merge_data[k]}' if v < 2 else f'{k} {v} шт. : {merge_data[k] * v}' for k, v in dict_counter.items()]
    return string_result