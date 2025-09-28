from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery

from motor.motor_asyncio import AsyncIOMotorClient as MDB


class CheckButton(BaseFilter):
    
    async def __call__(self, message: CallbackQuery, db: MDB) -> bool:
        arg = message.data
        check_data = await db.menu.find().to_list(None)
        name_but = set(elem.get('callback_name') for elem in check_data)
        
        if arg in name_but:
            return True
        else:
            return False