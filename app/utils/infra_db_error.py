import json

from app.constants import (
    BULK_SMS_TRACKER,
    DELIVERY_TRACKER,
    PROVIDER_TRACKER,
    SINGLE_SMS_TRACKER,
)
from config import settings


def cache_sms_record(redis_instance, id_, user_id, data):
    cache_data = {
        "id": id_,
        "user_id": user_id,
        "sender": data.get("sender"),
        "message": data.get("message"),
        "type": data.get("type"),
        "tags": data.get("tags"),
    }
    if data.get("recipient"):
        cache_data["recipient"] = data.get("recipient")
        redis_instance.set(id_, json.dumps(cache_data))
        track_sms_record(id_, redis_instance)
    else:
        cache_data["recipients"] = data.get("recipients")
        redis_instance.set(id_, json.dumps(cache_data))
        track_bulk_sms_record(id_, redis_instance)
    return id_


def track_sms_record(id_, redis_instance):
    key = f"{settings.fastapi_config}_{SINGLE_SMS_TRACKER}"
    tracker: list = json.loads(redis_instance.get(key) or "[]")
    tracker.append(id_)
    redis_instance.set(key, json.dumps(tracker))
    return tracker


def track_bulk_sms_record(id_, redis_instance):
    key = f"{settings.fastapi_config}_{BULK_SMS_TRACKER}"
    tracker: list = json.loads(redis_instance.get(key) or "[]")
    tracker.append(id_)
    redis_instance.set(key, json.dumps(tracker))
    return tracker


def cache_delivery_record(id_, user_id, data, redis_instance):
    data = {"id": id_, **data, "created_by": user_id, "updated_by": user_id}
    redis_instance.set(id_, json.dumps(data))
    track_delivery_record(id_, redis_instance)
    return id_


def track_delivery_record(id_, redis_instance):
    key = f"{settings.fastapi_config}_{DELIVERY_TRACKER}"
    tracker: list = json.loads(redis_instance.get(key) or "[]")
    tracker.append(id_)
    redis_instance.set(key, json.dumps(tracker))
    return tracker


def cache_provider_record(id_, data, redis_instance):
    redis_instance.set(id_, json.dumps({"id": id_, **data}))
    track_provider_record(id_, redis_instance)
    return id_


def track_provider_record(id_, redis_instance):
    key = f"{settings.fastapi_config}_{PROVIDER_TRACKER}"
    tracker: list = json.loads(redis_instance.get(key) or "[]")
    tracker.append(id_)
    redis_instance.set(key, json.dumps(tracker))
    return tracker
