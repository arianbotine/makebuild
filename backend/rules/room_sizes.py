"""
Tamanhos mínimos e proporções de cômodos baseados na ABNT NBR 15575:2013,
NBR 9050:2020 e nas diretrizes arquitetônicas do projeto (docs/architectural-guidelines.md).
Todas as dimensões estão em metros e m².

Seções de referência:
  Tabela 7.1 — Áreas mínimas e dimensão mínima de frente
  Tabela 8.1 — Proporções ideais por cômodo (razão L:C)
  Seção 9.2  — Módulo estrutural de 0.15 m
"""

import math

# ---------------------------------------------------------------------------
# Módulo estrutural (Seção 9.2)
# ---------------------------------------------------------------------------
MODULAR_GRID: float = 0.15  # m — múltiplo de bloco cerâmico + junta


def snap_to_grid(value: float) -> float:
    """Arredonda um valor para o múltiplo de MODULAR_GRID mais próximo."""
    return round(round(value / MODULAR_GRID) * MODULAR_GRID, 3)


# ---------------------------------------------------------------------------
# Tabela 7.1 — Áreas mínimas por tipo de cômodo (m²)
# living_room varia com o número de dormitórios:
#   ≤ 2 dormitórios → 10.0 m²  |  ≥ 3 dormitórios → 12.0 m²
# Use get_living_room_min_area(bedroom_count) para o valor correto.
# ---------------------------------------------------------------------------
MIN_AREAS: dict[str, float] = {
    "bedroom": 9.0,           # Quarto duplo (NBR 15575 — 9.00 m²)
    "bedroom_single": 7.5,    # Quarto individual
    "suite": 9.0,             # Dormitório da suíte (excluindo banheiro)
    "suite_master": 12.0,     # Suíte máster (quarto, excluindo banheiro e closet)
    "bathroom_suite": 2.5,    # Banheiro privativo de suíte
    "bathroom_full": 3.5,     # Banheiro completo (social / comum)
    "bathroom_social": 1.5,   # Lavabo (banheiro social mínimo)
    "bathroom": 3.5,          # Alias genérico — banheiro completo
    "kitchen": 5.0,           # Cozinha
    "living_room": 10.0,      # Sala de estar (≤ 2 dormitórios); ver get_living_room_min_area
    "dining_room": 5.0,       # Sala de jantar
    "laundry": 3.0,           # Área de serviço / lavanderia
    "office": 6.0,            # Escritório / home office
    "balcony": 2.0,           # Varanda funcional mínima
    "terrace": 4.0,           # Terraço
    "storage": 1.5,           # Depósito / despensa
    "garage": 13.5,           # 1 vaga confortável (2.70 × 5.00 m)
    "garage_space": 13.5,     # Alias de compatibilidade
    "garage_double": 26.0,    # 2 vagas lado a lado (5.20 × 5.00 m)
    "hallway": 0.0,           # Corredor — dimensionado por largura, não área
    "corridor": 0.0,
}

# Áreas ideais para variação "spacious" (padrão alto)
IDEAL_AREAS: dict[str, float] = {
    "bedroom": 14.0,
    "suite": 18.0,
    "suite_master": 24.0,
    "bathroom_suite": 4.5,
    "bathroom_full": 5.0,
    "bathroom": 5.0,
    "kitchen": 8.0,
    "living_room": 20.0,
    "dining_room": 10.0,
    "laundry": 5.0,
    "office": 10.0,
    "balcony": 6.0,
    "terrace": 10.0,
    "storage": 3.0,
    "garage": 16.5,
    "garage_space": 16.5,
}

# ---------------------------------------------------------------------------
# Tabela 7.1 — Dimensão mínima de frente por tipo de cômodo (m)
# ---------------------------------------------------------------------------
MIN_FRONT_DIMENSION: dict[str, float] = {
    "bedroom": 2.40,
    "bedroom_single": 2.00,
    "suite": 2.40,
    "suite_master": 2.40,
    "bathroom_suite": 1.20,
    "bathroom_full": 1.20,
    "bathroom_social": 0.90,
    "bathroom": 1.20,
    "kitchen": 1.80,
    "living_room": 2.80,      # ≤ 2 dormitórios; para 3+ usar 3.00
    "dining_room": 2.00,
    "laundry": 1.50,
    "office": 2.00,
    "balcony": 1.50,
    "terrace": 2.00,
    "storage": 1.00,
    "garage": 2.40,
    "garage_space": 2.40,
    "hallway": 0.90,
    "corridor": 0.90,
}

# ---------------------------------------------------------------------------
# Compatibilidade: MIN_DIMENSIONS usado pelo room_placer
# (largura, profundidade) — equivale a MIN_FRONT_DIMENSION × proporção mínima
# ---------------------------------------------------------------------------
MIN_DIMENSIONS: dict[str, tuple[float, float]] = {
    "bedroom": (2.40, 3.00),
    "bedroom_single": (2.00, 3.00),
    "suite": (2.40, 3.00),
    "suite_master": (2.40, 4.00),
    "bathroom_suite": (1.20, 1.80),
    "bathroom_full": (1.20, 2.40),
    "bathroom_social": (0.90, 1.50),
    "bathroom": (1.20, 2.40),
    "kitchen": (1.80, 2.40),
    "living_room": (2.80, 3.00),
    "dining_room": (2.00, 2.50),
    "laundry": (1.50, 2.00),
    "office": (2.00, 2.50),
    "balcony": (1.50, 1.30),
    "terrace": (2.00, 2.00),
    "storage": (1.00, 1.50),
    "garage": (2.70, 5.00),
    "garage_space": (2.70, 5.00),
    "hallway": (0.90, 2.00),
    "corridor": (0.90, 2.00),
}

# ---------------------------------------------------------------------------
# Tabela 8.1 — Proporções ideais por cômodo (razão L:C, i.e., width/depth)
# Representada como (min_ratio, max_ratio).
# Faixas conforme guidelines seção 8.1.
# ---------------------------------------------------------------------------
IDEAL_RATIOS: dict[str, tuple[float, float]] = {
    "bedroom": (0.67, 1.50),       # 1:1.0 a 1:1.50 → ratio 1.0 a 0.67
    "bedroom_single": (0.67, 1.50),
    "suite": (0.67, 1.50),
    "suite_master": (0.67, 1.50),
    "living_room": (0.56, 1.50),   # 1:1.0 a 1:1.80
    "dining_room": (0.50, 1.50),   # 1:1.0 a 1:2.00
    "kitchen": (0.40, 1.30),       # 1:1.20 a 1:2.50
    "bathroom": (0.50, 1.30),      # 1:1.20 a 1:2.00
    "bathroom_full": (0.50, 1.30),
    "bathroom_suite": (0.50, 1.50),# 1:1.00 a 1:2.00
    "bathroom_social": (0.50, 1.30),
    "office": (0.56, 1.50),        # 1:1.00 a 1:1.80
    "garage": (0.45, 0.63),        # 1:1.60 a 1:2.20
    "garage_space": (0.45, 0.63),
    "laundry": (0.29, 0.67),       # 1:1.50 a 1:3.50
    "storage": (0.29, 0.67),
    "hallway": (0.12, 0.33),       # 1:3.00 a 1:8.00
    "corridor": (0.12, 0.33),
    "balcony": (0.33, 2.00),
    "terrace": (0.40, 2.00),
}

# ---------------------------------------------------------------------------
# Fatores de escala por variação
# ---------------------------------------------------------------------------
SCALE_FACTORS: dict[str, float] = {
    "compact": 1.00,   # Mínimos ABNT exatos
    "standard": 1.35,  # 35% acima do mínimo
    "spacious": 1.70,  # 70% acima do mínimo
}

# ---------------------------------------------------------------------------
# Pé-direito mínimo por tipo de cômodo (m) — para metadados / validação N6
# ---------------------------------------------------------------------------
MIN_CEILING_HEIGHT: dict[str, float] = {
    "bedroom": 2.40,
    "suite": 2.40,
    "bathroom": 2.20,
    "bathroom_suite": 2.20,
    "bathroom_full": 2.20,
    "bathroom_social": 2.20,
    "kitchen": 2.40,
    "living_room": 2.40,
    "dining_room": 2.40,
    "laundry": 2.20,
    "hallway": 2.20,
    "corridor": 2.20,
    "garage": 2.20,
    "office": 2.40,
    "balcony": 2.20,
    "terrace": 0.0,   # externo
    "storage": 2.00,
}


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def get_living_room_min_area(total_bedrooms: int) -> float:
    """Retorna a área mínima da sala de estar conforme NBR 15575 Tabela 7.1.
    Para ≤ 2 dormitórios: 10.0 m². Para ≥ 3 dormitórios: 12.0 m²."""
    return 12.0 if total_bedrooms >= 3 else 10.0


def get_room_area(room_type: str, variation: str = "standard") -> float:
    """Retorna a área alvo para o cômodo na variação especificada."""
    if variation == "spacious" and room_type in IDEAL_AREAS:
        return IDEAL_AREAS[room_type]
    base = MIN_AREAS.get(room_type, 5.0)
    factor = SCALE_FACTORS.get(variation, 1.0)
    return round(base * factor, 2)


def get_room_min_dims(room_type: str) -> tuple[float, float]:
    """Retorna as dimensões mínimas (largura, profundidade) para o tipo de cômodo."""
    return MIN_DIMENSIONS.get(room_type, (2.0, 2.0))


def get_ideal_ratio(room_type: str) -> tuple[float, float]:
    """Retorna (min_ratio, max_ratio) de largura/profundidade para o tipo de cômodo."""
    return IDEAL_RATIOS.get(room_type, (0.40, 2.50))
