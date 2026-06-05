from typing import Protocol
from app.domain.models import RouteRequest, RouteResponse, GpsEvent


class MapProviderPort(Protocol):
    def calculate(self, request: RouteRequest) -> RouteResponse:
        pass


class RouteRepositoryPort(Protocol):
    def save_route(self, route: RouteResponse) -> RouteResponse:
        pass

    def get_route(self, delivery_id: str) -> RouteResponse | None:
        pass

    def save_gps_event(self, event: GpsEvent) -> GpsEvent:
        pass

    def count_routes(self) -> int:
        pass

    def count_gps_events(self) -> int:
        pass
