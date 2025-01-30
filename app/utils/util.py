import cProfile
import pstats
from typing import List

from app.constants import SMS_REQUEST_SIZE


def load_in_batches(data: list, size: int):
    for _ in range(0, len(data), size):
        batch = data[_ : size + _]
        yield batch


def profiler(report_name="profiler_report.prof", limit=10):
    def report(func):
        def wrapper(self, *args, **kwargs):
            with cProfile.Profile() as profile:
                result = func(self, *args, **kwargs)
            # reminder: save profiling results to a file
            profile.dump_stats(report_name)
            # reminder: print profiling statistics to console
            stats = pstats.Stats(report_name)
            stats.strip_dirs()
            stats.sort_stats("cumulative")
            stats.print_stats(limit)
            return result

        return wrapper

    return report


def alphanumeric_string(string: str):
    return "".join(char for char in string if char.isalnum())


def remove_duplicates(data: List[str | dict]):
    result = []
    for batch in load_in_batches(data=data, size=SMS_REQUEST_SIZE):
        if any(isinstance(value, dict) for value in batch):
            result += set_to_list_of_dict(list_of_dict_to_set(batch))
        else:
            result += list(set(batch))
    return result


def list_of_dict_to_set(data: List[dict]) -> set:
    return set(tuple(sorted(d.items())) for d in data)


def set_to_list_of_dict(data: set) -> list:
    return [dict(d) for d in data]
