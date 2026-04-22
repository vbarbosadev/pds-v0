from dataclasses import asdict, dataclass, field


@dataclass(frozen=True)
class HealthComponent:
    name: str
    status: str
    details: dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class HealthReport:
    status: str
    service: str
    components: list[HealthComponent]

    def to_dict(self) -> dict[str, object]:
        return {
            "status": self.status,
            "service": self.service,
            "components": [component.to_dict() for component in self.components],
        }

