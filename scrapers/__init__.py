from dataclasses import dataclass
from typing import Optional


@dataclass
class Listing:
    title: str
    price: str
    source: str
    url: str
    condition: Optional[str] = None
    shipping: Optional[str] = None
