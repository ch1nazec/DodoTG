from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, Message, CallbackQuery, Update
from keyboards.Inline.builders import build_inline

from find_mongodb import check_birthday

from datetime import datetime


class BirthdayMiddleware(BaseMiddleware):
    async def get_id(self, event: TelegramObject, data: dict):
        if isinstance(event, Message):
            return event.from_user.id
        
        # Для CallbackQuery  
        elif isinstance(event, CallbackQuery):
            return event.from_user.id
        
        # Для Update (обработка вложенных объектов)
        elif isinstance(event, Update):
            if event.message:
                return event.message.from_user.id
            elif event.callback_query:
                return event.callback_query.from_user.id
            elif event.edited_message:
                return event.edited_message.from_user.id
        elif hasattr(event, 'from_user') and event.from_user:
            return event.from_user.id
        elif hasattr(event, 'message') and event.message and event.message.from_user:
            return event.message.from_user.id
        
        raise ValueError(f"Cannot get user ID from event type: {type(event)}")
         
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: Update,
        data: Dict[str, Any]
    ) -> Any:
        
        user_id = await self.get_id(event, data)
        db = data.get('db')
        check = await check_birthday(user_id, db)
        
        if not check:
            try:
                date_check = datetime.fromisoformat(event.message.text)
                
                if (datetime.today().year - date_check.year) < 13:
                    await event.message.answer('Пользователи могут регистрироваться с 14 лет.')
                else:
                    await db.users.insert_one(
                        {
                            '_id': user_id,
                            'balance': 0,
                            'birth_date': None,
                            'basket': [],
                            'promocode_user': None,
                        })
                    
                    await db.users.update_one(
                        {'_id': event.message.from_user.id},
                        {'$set': {'birth_date': date_check}},
                            )
                    await event.message.answer('Успешно зарегестрирован.')
            except BaseException as err:
                # print(err)
                await event.message.answer('Введите дату рождения. Например: 2000-01-01')
                return
        await handler(event, data)