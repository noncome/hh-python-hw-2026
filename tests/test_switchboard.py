import pytest

from app.switchboard import Switchboard
from app.users import ForeignUser, LocalUser
from app.switchboard import ActiveCall


def test_register_call_creates_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    active_call = switchboard.register_call(
        "1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567"
    )

    assert isinstance(active_call.caller, LocalUser)
    assert isinstance(active_call.receiver, ForeignUser)
    assert active_call.caller.id == 1
    assert active_call.receiver.id == 2


def test_register_call_counts_active_calls() -> None:
    switchboard = Switchboard()

    switchboard.register_call("1,Ivan Ivanov,+79990000000,2,Petr Petrov,+78880000000")
    switchboard.register_call("3,John Smith,+15551234567,4,Jane Doe,+33123456789")

    assert switchboard.get_active_calls_count() == 2


def test_register_call_counts_calls_between_local_and_foreign_users() -> None:
    switchboard = Switchboard()

    switchboard.register_call("1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")
    switchboard.register_call("3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233")
    switchboard.register_call("5,Jane Doe,+33123456789,6,Alex Doe,+442012345678")

    assert switchboard.get_active_calls_count() == 3
    assert switchboard.get_cross_border_calls_count() == 1


def test_create_user_creates_user_with_right_type() -> None:
    switchboard = Switchboard()

    local_user = switchboard._create_user(3, "Petr Petrov", "+78880000000")
    foreign_user = switchboard._create_user(2, "John Smith", "+15551234567")

    assert isinstance(local_user, LocalUser)
    assert isinstance(foreign_user, ForeignUser)


def test_register_call_returns_active_call_type() -> None:
    switchboard = Switchboard()
    active_call = switchboard.register_call("1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")

    assert isinstance(active_call, ActiveCall)


def test_caller_and_receiver_has_right_data_in_active_call() -> None:
    switchboard = Switchboard()
    active_call = switchboard.register_call("1,Ivan Ivanov,+79990000000,2,John Smith,+15551234567")
    caller_data = [active_call.caller.id, active_call.caller.fullname, active_call.caller.phone]
    receiver_data = [active_call.receiver.id, active_call.receiver.fullname, active_call.receiver.phone]

    assert caller_data == [1, "Ivan Ivanov", "+79990000000"]
    assert receiver_data == [2, "John Smith", "+15551234567"]

def test_same_type_users_call_doesnt_count_as_cross_border() -> None:
    switchboard = Switchboard()
    local_call = switchboard.register_call("3,Petr Petrov,+78880000000,4,Maria Petrova,+79991112233")
    foreign_call = switchboard.register_call("5,Jane Doe,+33123456789,6,Alex Doe,+442012345678")

    assert switchboard.get_cross_border_calls_count() == 0

@pytest.mark.parametrize("raw_call", [
    "WrongCallFormat",
    "1, Ivan Ivanov, +79009288678",
    "A, John Doe, +3159912556112, B, Ivan Ivanov, +79009288678",
    "John Doe, +3159912556112, Ivan Ivanov, +79009288678",
    "1, JohnDoe, +3159912556112, 2, IvanIvanov, +79009288678",
    "1, John Doe, 3159912556112, 2, Ivan Ivanov, 79009288678",
    "1 John Doe +3159912556112 2 Ivan Ivanov +79009288678",
    "1JohnDoe+31599125561122IvanIvanov+79009288678"
])
def test_raw_call_mask_correct_matching(raw_call):
    switchboard = Switchboard()
    with pytest.raises(ValueError):
        switchboard.register_call(raw_call)