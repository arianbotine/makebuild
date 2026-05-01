"""
Matriz de adjacências arquitetônicas: define a preferência de proximidade entre cômodos.
Baseada no Apêndice A das diretrizes arquitetônicas (docs/architectural-guidelines.md).

Score > 0 = devem ficar próximos / adjacentes (até +10)
Score < 0 = devem ficar afastados (até -5)
Score = 0 = indiferente
"""

# ---------------------------------------------------------------------------
# Apêndice A — Tabela de Adjacências Recomendadas (14 pares com pontuação)
# ---------------------------------------------------------------------------
ADJACENCY_SCORES: dict[tuple[str, str], int] = {
    # Pares altamente desejáveis (+9 a +10)
    ("kitchen", "dining_room"): 10,     # Fluxo de serviço direto
    ("suite", "bathroom_suite"): 10,    # Acesso privativo obrigatório
    ("kitchen", "laundry"): 10,         # Instalações hidráulicas compartilhadas
    ("dining_room", "living_room"): 9,  # Espaço social integrado
    ("living_room", "balcony"): 8,      # Extensão do espaço social
    ("bedroom", "bathroom"): 8,         # Proximidade funcional noturna
    ("living_room", "kitchen"): 7,      # Integração open plan
    ("laundry", "kitchen"): 7,          # Instalações compartilhadas (alias)
    ("garage", "laundry"): 6,           # Entrada de mantimentos, acesso secundário
    ("office", "living_room"): 5,       # Zona social compatível
    ("bedroom", "bedroom"): 3,          # Pode compartilhar parede para acústica
    # Pares a evitar (-3 a -5)
    ("laundry", "bedroom"): -4,         # Ruído e umidade incompatíveis
    ("kitchen", "bedroom"): -4,         # Odores e ruído incompatíveis
    ("garage", "bedroom"): -5,          # Ruído, gases e vibração
    # Penalidade especial: banheiro de suíte acessível por corredor externo
    ("bathroom_suite", "corridor"): -5,
    ("bathroom_suite", "hallway"): -5,
}

# Bônus back-to-back: dois cômodos úmidos na mesma parede hidráulica (Seção 9.3 / 12.5)
BACK_TO_BACK_BONUS: int = 4


def get_adjacency_score(type_a: str, type_b: str) -> int:
    """Retorna o score de adjacência entre dois tipos de cômodo."""
    score = ADJACENCY_SCORES.get((type_a, type_b))
    if score is None:
        score = ADJACENCY_SCORES.get((type_b, type_a), 0)
    return score


# ---------------------------------------------------------------------------
# Seção 2.1 — Zonamento Funcional
# ---------------------------------------------------------------------------

# Zona Social: recebe visitantes; maior abertura para o exterior
SOCIAL_ZONE: set[str] = {
    "living_room", "dining_room", "office", "garage", "balcony",
}

# Zona Íntima: máxima privacidade; acesso mediado por hall ou corredor
INTIMATE_ZONE: set[str] = {
    "bedroom", "suite", "bathroom", "bathroom_full", "bathroom_suite",
    "bathroom_social",
}

# Zona de Serviço: acesso à rua de serviço; separação acústica desejável
SERVICE_ZONE: set[str] = {
    "kitchen", "laundry", "storage", "terrace",
}

# Posição preferencial de cada zona na implantação
ZONE_PREFERRED_POSITION: dict[str, str] = {
    "social": "front",       # Frente do terreno
    "intimate": "back",      # Fundos (maior privacidade)
    "service": "back_or_side",  # Fundos ou lateral
}

ZONE_MAP: dict[str, str] = (
    {t: "social" for t in SOCIAL_ZONE}
    | {t: "intimate" for t in INTIMATE_ZONE}
    | {t: "service" for t in SERVICE_ZONE}
)
ZONE_MAP["hallway"] = "intimate"  # corredor articula a zona íntima
ZONE_MAP["corridor"] = "intimate"


def get_zone(room_type: str) -> str:
    """Retorna a zona funcional do tipo de cômodo."""
    return ZONE_MAP.get(room_type, "social")


# Compatibilidade retroativa com código que importa ADJACENCY_MATRIX
ADJACENCY_MATRIX = ADJACENCY_SCORES
