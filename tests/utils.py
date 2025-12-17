from httpx import AsyncClient
from src.config import config
import random
import string


async def _enable_security_header(client: AsyncClient) -> None:
    client.headers.update({"Access_key": config.STATIC_API_KEY})
    return None


def generate_random_string(n) -> str:
    return ''.join(random.choices(string.ascii_letters, k=n))


def generate_random_digits(n) -> str:
    return ''.join(random.choices(string.digits, k=n))


def create_fake_building(extra: dict = {}) -> dict:
    fake_building = {
        "address": generate_random_string(10),
        "latitude": random.uniform(0,5),
        "longitude": random.uniform(0,5)
    }
    for key, value in extra.items():
        fake_building[key] = value
    return fake_building


def create_fake_org(extra: dict = {}) -> dict:
    fake_org = {
        "title": generate_random_string(10),
        "phones": generate_random_digits(8)
    }
    for key, value in extra.items():
        fake_org[key] = value
    return fake_org


def create_fake_activity(extra: dict = {}) -> dict:
    fake_activity = {"title": generate_random_string(10)}
    for key, value in extra.items():
        fake_activity[key] = value
    return fake_activity

