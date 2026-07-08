"""Proxy rotation utility."""
import random


class ProxyManager:
    """Rotate through a list of proxies."""

    def __init__(self, proxies: list[str] | None = None):
        self.proxies = proxies or []

    def get_proxy(self) -> str | None:
        if not self.proxies:
            return None
        return random.choice(self.proxies)
