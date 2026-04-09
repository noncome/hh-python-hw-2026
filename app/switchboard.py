from __future__ import annotations

from dataclasses import dataclass

from app.users import User
from app.users import LocalUser
from app.users import ForeignUser

import re

LOCAL_PHONE_PREFIX = "+7"


@dataclass(slots=True)
class ActiveCall:
    caller: User
    receiver: User

    @property
    def is_cross_border(self) -> bool:
        return type(self.caller) is not type(self.receiver)


class Switchboard:
    def __init__(self) -> None:
        self._active_calls: list[ActiveCall] = []
        self._cross_border_calls: list[ActiveCall] = []

    _raw_call_mask = r"^(\d+,[a-zA-ZA-Яа-яёЁ]+\s[a-zA-ZA-Яа-яёЁ]+,[+]\d{11,13}),(\d+,[a-zA-ZA-Яа-яёЁ]+\s[a-zA-ZA-Яа-яёЁ]+,[+]\d{11,13})$"

    def _create_user(self, user_id: int, user_name: str, user_phone: str):
        user_class = (
            LocalUser if user_phone.startswith(LOCAL_PHONE_PREFIX) else ForeignUser
        )
        return user_class(user_id, user_name, user_phone)

    def register_call(self, raw_call: str) -> ActiveCall:
        keys = [
            "caller_id",
            "caller_name",
            "caller_phone",
            "receiver_id",
            "receiver_name",
            "receiver_phone",
        ]

        if re.fullmatch(self._raw_call_mask, raw_call):
            call_info = dict(zip(keys, raw_call.split(",")))

            caller = self._create_user(
                int(call_info["caller_id"]),
                call_info["caller_name"],
                call_info["caller_phone"],
            )
            receiver = self._create_user(
                int(call_info["receiver_id"]),
                call_info["receiver_name"],
                call_info["receiver_phone"],
            )

            active_call = ActiveCall(caller, receiver)
            self._active_calls.append(active_call)

            if active_call.is_cross_border:
                self._cross_border_calls.append(active_call)

            return active_call
        raise ValueError(f"Invalid call format: {raw_call}")
        """
        Метод должен принимать только 1 строку и возвращать класс ActiveCall.
        На входе строка должна быть вида "caller_id,caller_name,caller_phone,receiver_id,receiver_name,receiver_phone"

        Например: "1001,Иван Петров,+71234567890,1085,Адам Яковлев,+71255556666"
        """

    def get_active_calls_count(self) -> int:
        return len(self._active_calls)

    def get_cross_border_calls_count(self) -> int:
        return len(self._cross_border_calls)
