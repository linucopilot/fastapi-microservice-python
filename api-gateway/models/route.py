from dataclasses import dataclass

from pydantic import BaseModel


@dataclass(frozen=True)
class RouteDefinition:
    route_id: str
    path_prefix: str
    target_uri: str
    strip_prefix: bool = True

    def matches(self, request_path: str) -> bool:
        return request_path == self.path_prefix or request_path.startswith(
            f"{self.path_prefix}/"
        )

    def rewrite_path(self, request_path: str) -> str:
        if not self.strip_prefix:
            return request_path or "/"

        rewritten = request_path[len(self.path_prefix) :]
        return rewritten or "/"


class RouteInfo(BaseModel):
    id: str
    path_prefix: str
    target_uri: str
    strip_prefix: bool
