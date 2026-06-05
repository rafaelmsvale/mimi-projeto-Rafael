from random import randint
from app.domain.models import RouteRequest, RouteResponse, RouteStatus
from app.infrastructure.circuit_breaker import CircuitBreaker


class MapProviderAdapter:
    def __init__(self):
        self.breaker = CircuitBreaker()
        self.cache: dict[str, RouteResponse] = {}
        self.google_failures = 0
        self.fallback_count = 0
        self.cache_hits = 0

    def calculate(self, request: RouteRequest) -> RouteResponse:
        if not self.breaker.is_open():
            try:
                route = self._google_maps(request)
                self.breaker.record_success()
                self.cache[request.delivery_id] = route
                return route
            except RuntimeError:
                self.breaker.record_failure()

        route = self._open_street_map_or_cache(request)
        self.cache[request.delivery_id] = route
        self.fallback_count += 1
        return route

    def _google_maps(self, request: RouteRequest) -> RouteResponse:
        if request.priority == "alta" and self.google_failures < 1:
            self.google_failures += 1
            raise RuntimeError("provedor primario indisponivel")

        return RouteResponse(
            delivery_id=request.delivery_id,
            provider_used="google-maps",
            fallback_used=False,
            estimated_minutes=randint(25, 45),
            status=RouteStatus.recalculada.value,
        )

    def _open_street_map_or_cache(self, request: RouteRequest) -> RouteResponse:
        cached = self.cache.get(request.delivery_id)
        if cached:
            self.cache_hits += 1
            return RouteResponse(
                delivery_id=request.delivery_id,
                provider_used="route-cache",
                fallback_used=True,
                estimated_minutes=cached.estimated_minutes,
                status=RouteStatus.cache.value,
            )

        return RouteResponse(
            delivery_id=request.delivery_id,
            provider_used="open-street-map",
            fallback_used=True,
            estimated_minutes=randint(30, 55),
            status=RouteStatus.fallback.value,
        )
