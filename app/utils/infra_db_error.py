import json

from app.core.exceptions import AppException
from config import settings


def cache_request(key, value, redis_instance, tracker_key):
    value["id"] = key
    redis_instance.set(key, json.dumps(value))
    track_cached_request(key, redis_instance, tracker_key)
    return value


def track_cached_request(record_key, redis_instance, tracker_key):
    key = f"{settings.app_env}_{tracker_key}"
    requests: list = json.loads(redis_instance.get(key) or "[]")
    requests.append(record_key)
    redis_instance.set(key, json.dumps(requests))
    return requests


def save_cached_request(tracker_key, redis_instance, repository):
    key = f"{settings.app_env}_{tracker_key}"
    requests: list = json.loads(redis_instance.get(key) or "[]")
    total_requests = 5 if len(requests) > 5 else len(requests)
    if requests:
        for index in range(0, total_requests):
            try:
                repository.create(json.loads(redis_instance.get(requests[index])))
                redis_instance.set(key, json.dumps(requests[index + 1 :]))
                redis_instance.delete(requests[index])
            except AppException.BadRequestException:
                break
    return None
