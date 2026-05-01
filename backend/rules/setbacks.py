"""
Recuos obrigatórios e parâmetros construtivos baseados nas normas brasileiras.
Os valores padrão seguem o Código de Obras Municipal típico + ABNT NBR 15575.

Seções de referência:
  17.1 — Recuos e afastamentos
  17.2 — Regra de abertura em divisa (janelas/portas a ≥ 1.50 m da divisa)
  17.3 — Taxa de ocupação e coeficiente de aproveitamento
  Seção 2.3 / 3.1 — Circulação e corredor
"""

from dataclasses import dataclass

# ---------------------------------------------------------------------------
# Espessura de paredes
# ---------------------------------------------------------------------------
WALL_THICKNESS = 0.15         # Parede divisória interna (m)
OUTER_WALL_THICKNESS = 0.20   # Parede externa / estrutural (m)

# ---------------------------------------------------------------------------
# Recuos mínimos padrão (m) — Seção 17.1
# ---------------------------------------------------------------------------
DEFAULT_SETBACK_FRONT = 4.0   # Código Civil — mínimo típico 4.00–5.00 m
DEFAULT_SETBACK_BACK = 1.5
DEFAULT_SETBACK_LEFT = 1.5
DEFAULT_SETBACK_RIGHT = 1.5

# ---------------------------------------------------------------------------
# Regra de abertura em divisa — Seção 17.2
# Janelas, portas e aberturas não podem estar a menos de 1.50 m da divisa
# ---------------------------------------------------------------------------
OPENING_SETBACK_FROM_BOUNDARY: float = 1.50  # m

# ---------------------------------------------------------------------------
# Circulação — Seções 2.3 e 3.1
# ---------------------------------------------------------------------------
CORRIDOR_MIN_WIDTH: float = 0.90    # Largura mínima funcional de corredor
CORRIDOR_IDEAL_WIDTH: float = 1.10  # Largura ideal de corredor
HALLWAY_MAX_LENGTH: float = 6.0     # Comprimento máximo do hall íntimo (≥ 3 quartos)

# Largura mínima de circulação após abertura de porta
DOOR_CLEARANCE_MIN: float = 0.60    # m (Seção 10.4)

# ---------------------------------------------------------------------------
# Taxa de ocupação e coeficiente de aproveitamento — Seção 17.3
# ---------------------------------------------------------------------------
MAX_OCCUPATION_RATE = 0.60          # 60% padrão para zona residencial
MAX_UTILIZATION_COEFFICIENT = 2.0   # CA máximo típico (1 pavimento)

# ---------------------------------------------------------------------------
# Outros parâmetros
# ---------------------------------------------------------------------------
MIN_TERRAIN_AREA = 40.0   # Área mínima de terreno para construção residencial (m²)
MIN_FLOOR_HEIGHT = 2.40   # Pé-direito mínimo — cômodo habitável (ABNT NBR 15575)
STANDARD_FLOOR_HEIGHT = 2.80
PREMIUM_FLOOR_HEIGHT = 3.00


@dataclass
class UsableArea:
    x: float  # posição x do início da área edificável
    y: float  # posição y do início da área edificável
    width: float
    depth: float

    @property
    def area(self) -> float:
        return self.width * self.depth


def compute_usable_area(
    terrain_width: float,
    terrain_depth: float,
    front: float = DEFAULT_SETBACK_FRONT,
    back: float = DEFAULT_SETBACK_BACK,
    left: float = DEFAULT_SETBACK_LEFT,
    right: float = DEFAULT_SETBACK_RIGHT,
) -> UsableArea:
    """
    Calcula a área edificável após descontar os recuos.
    Retorna um objeto UsableArea com posição e dimensões.
    """
    usable_w = max(terrain_width - left - right, 0)
    usable_d = max(terrain_depth - front - back, 0)
    return UsableArea(x=left, y=front, width=usable_w, depth=usable_d)


def validate_setbacks(
    terrain_width: float,
    terrain_depth: float,
    front: float,
    back: float,
    left: float,
    right: float,
) -> list[str]:
    """Valida se os recuos são viáveis para o terreno informado."""
    warnings = []
    usable = compute_usable_area(terrain_width, terrain_depth, front, back, left, right)
    if usable.width <= 0:
        warnings.append(
            f"Recuos laterais ({left}m + {right}m) excedem a largura do terreno ({terrain_width}m)."
        )
    if usable.depth <= 0:
        warnings.append(
            f"Recuos frontal ({front}m) + fundos ({back}m) excedem a profundidade do terreno ({terrain_depth}m)."
        )
    if usable.area < 20:
        warnings.append(
            f"Área edificável de {usable.area:.1f}m² é muito pequena para construção residencial."
        )
    return warnings
