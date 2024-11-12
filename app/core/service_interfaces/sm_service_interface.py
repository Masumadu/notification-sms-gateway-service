import abc
from typing import Any, List, TypedDict


class SmsData(TypedDict):
    sender: str
    recipients: List[str]
    message: str
    type_: str
    webhook_url: str
    odoo_format: bool


class SMSServiceInterface(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, subclass):
        return (
            (hasattr(subclass, "send"))
            and callable(subclass.send)
            and hasattr(subclass, "client")
        )

    @property
    def client(self):
        raise NotImplementedError

    @abc.abstractmethod
    def send(self, sender: str, recipients: List[Any], message: str, **kwargs):
        raise NotImplementedError
