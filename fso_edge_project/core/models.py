from dataclasses import dataclass


@dataclass
class Server:
    id: str
    capacity: float


@dataclass
class TrafficDemand:
    source: str
    demand: float