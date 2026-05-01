# =============================================================================
# MakeBuild — Makefile de desenvolvimento local
# =============================================================================
# Uso rápido:
#   make install    → instala todas as dependências (backend + frontend)
#   make dev        → inicia backend e frontend simultaneamente
#   make stop       → mata todos os processos locais da aplicação
#   make test       → roda testes do backend
#   make lint       → verifica qualidade de código (backend + frontend)
# =============================================================================

# Diretórios
BACKEND_DIR  := backend
FRONTEND_DIR := frontend
VENV         := $(CURDIR)/backend/venv
PY           := $(VENV)/bin/python
PIP          := $(VENV)/bin/pip
UVICORN      := $(VENV)/bin/uvicorn

# Portas
BACKEND_PORT  := 8000
FRONTEND_PORT := 5173

# Arquivo de PIDs para controle de processos
PID_DIR   := .pids
FE_PID    := $(CURDIR)/.pids/frontend.pid
BE_PID    := $(CURDIR)/.pids/backend.pid
LOG_DIR   := .logs
BE_LOG    := $(CURDIR)/.logs/backend.log
FE_LOG    := $(CURDIR)/.logs/frontend.log

# Cores para output
CYAN  := \033[0;36m
GREEN := \033[0;32m
YELLOW:= \033[0;33m
RED   := \033[0;31m
RESET := \033[0m

.PHONY: help install install-backend install-frontend \
        dev dev-backend dev-frontend \
        stop stop-backend stop-frontend \
        restart restart-backend restart-frontend \
        test test-backend \
        lint lint-backend lint-frontend typecheck \
        format format-backend format-frontend \
        logs logs-backend logs-frontend \
        clean clean-backend clean-frontend clean-all \
        docker-up docker-down docker-logs docker-build \
        status check-ports generate-sample

# -----------------------------------------------------------------------------
# Alvo padrão: exibe ajuda
# -----------------------------------------------------------------------------
help:
	@echo ""
	@echo "$(CYAN)╔══════════════════════════════════════════╗$(RESET)"
	@echo "$(CYAN)║         MakeBuild — Comandos Make         ║$(RESET)"
	@echo "$(CYAN)╚══════════════════════════════════════════╝$(RESET)"
	@echo ""
	@echo "$(GREEN)▸ Setup$(RESET)"
	@echo "  make install           Instala backend (venv) + frontend (npm)"
	@echo "  make install-backend   Instala apenas dependências Python"
	@echo "  make install-frontend  Instala apenas dependências Node"
	@echo ""
	@echo "$(GREEN)▸ Desenvolvimento$(RESET)"
	@echo "  make dev               Inicia backend + frontend em paralelo"
	@echo "  make dev-backend       Inicia apenas o servidor FastAPI"
	@echo "  make dev-frontend      Inicia apenas o Vite dev server"
	@echo "  make stop              Para todos os processos"
	@echo "  make restart           Para e reinicia tudo"
	@echo "  make status            Mostra o que está rodando"
	@echo ""
	@echo "$(GREEN)▸ Qualidade de Código$(RESET)"
	@echo "  make lint              Roda linters (ruff + eslint)"
	@echo "  make lint-backend      Apenas ruff no backend"
	@echo "  make lint-frontend     Apenas eslint no frontend"
	@echo "  make typecheck         TypeScript tsc --noEmit"
	@echo "  make format            Auto-formata código (ruff + prettier)"
	@echo ""
	@echo "$(GREEN)▸ Testes$(RESET)"
	@echo "  make test              Roda todos os testes"
	@echo "  make test-backend      Pytest no backend"
	@echo "  make generate-sample   Gera planta de exemplo via API (curl)"
	@echo ""
	@echo "$(GREEN)▸ Build$(RESET)"
	@echo "  make build-frontend    Build de produção do frontend"
	@echo ""
	@echo "$(GREEN)▸ Logs$(RESET)"
	@echo "  make logs              Tail de backend + frontend"
	@echo "  make logs-backend      Apenas log do backend"
	@echo "  make logs-frontend     Apenas log do frontend"
	@echo ""
	@echo "$(GREEN)▸ Limpeza$(RESET)"
	@echo "  make clean             Remove pids/logs/cache Python"
	@echo "  make clean-all         Remove venv, node_modules e tudo mais"
	@echo ""
	@echo "$(GREEN)▸ Docker$(RESET)"
	@echo "  make docker-up         Sobe todos os serviços via docker-compose"
	@echo "  make docker-down       Para e remove containers"
	@echo "  make docker-build      Rebuild das imagens"
	@echo "  make docker-logs       Tail dos logs Docker"
	@echo ""

# -----------------------------------------------------------------------------
# Setup / Instalação
# -----------------------------------------------------------------------------
install: install-backend install-frontend
	@echo "$(GREEN)✓ Instalação completa!$(RESET)"

install-backend: $(VENV)/bin/activate
	@echo "$(CYAN)→ Instalando dependências Python...$(RESET)"
	$(PIP) install -q --upgrade pip
	$(PIP) install -q -r $(BACKEND_DIR)/requirements.txt
	@echo "$(GREEN)✓ Backend pronto$(RESET)"

$(VENV)/bin/activate:
	@echo "$(CYAN)→ Criando virtualenv em $(VENV)...$(RESET)"
	python3 -m venv $(VENV)

install-frontend: $(FRONTEND_DIR)/node_modules/.package-lock.json
	@echo "$(GREEN)✓ Frontend pronto$(RESET)"

$(FRONTEND_DIR)/node_modules/.package-lock.json: $(FRONTEND_DIR)/package-lock.json
	@echo "$(CYAN)→ Instalando dependências Node...$(RESET)"
	cd $(FRONTEND_DIR) && npm ci --silent
	@touch $(FRONTEND_DIR)/node_modules/.package-lock.json

# -----------------------------------------------------------------------------
# Desenvolvimento local (processos em background com PIDs)
# -----------------------------------------------------------------------------
dev: _ensure-dirs stop
	@echo "$(CYAN)→ Iniciando MakeBuild em modo desenvolvimento...$(RESET)"
	@echo ""
	@$(MAKE) --no-print-directory dev-backend
	@$(MAKE) --no-print-directory dev-frontend
	@echo ""
	@echo "$(GREEN)╔══════════════════════════════════════════╗$(RESET)"
	@echo "$(GREEN)║  MakeBuild rodando!                       ║$(RESET)"
	@echo "$(GREEN)║  Frontend → http://localhost:$(FRONTEND_PORT)       ║$(RESET)"
	@echo "$(GREEN)║  Backend  → http://localhost:$(BACKEND_PORT)        ║$(RESET)"
	@echo "$(GREEN)║  Docs API → http://localhost:$(BACKEND_PORT)/docs   ║$(RESET)"
	@echo "$(GREEN)║                                           ║$(RESET)"
	@echo "$(GREEN)║  make stop  → para tudo                   ║$(RESET)"
	@echo "$(GREEN)║  make logs  → ver logs em tempo real       ║$(RESET)"
	@echo "$(GREEN)╚══════════════════════════════════════════╝$(RESET)"

dev-backend: _ensure-dirs
	@echo "$(CYAN)→ Iniciando backend (porta $(BACKEND_PORT))...$(RESET)"
	@cd $(BACKEND_DIR) && \
		$(UVICORN) main:app \
			--host 0.0.0.0 \
			--port $(BACKEND_PORT) \
			--reload \
		> $(BE_LOG) 2>&1 & \
		echo $$! > $(BE_PID)
	@sleep 2
	@if curl -s --max-time 2 http://localhost:$(BACKEND_PORT)/health > /dev/null 2>&1; then \
		echo "$(GREEN)  ✓ Backend ativo em http://localhost:$(BACKEND_PORT)$(RESET)"; \
	else \
		echo "$(YELLOW)  ⚠ Backend iniciando... verifique com: make logs-backend$(RESET)"; \
	fi

dev-frontend: _ensure-dirs
	@echo "$(CYAN)→ Iniciando frontend (porta $(FRONTEND_PORT))...$(RESET)"
	@cd $(FRONTEND_DIR) && \
		npm run dev -- --port $(FRONTEND_PORT) \
		> $(FE_LOG) 2>&1 & \
		echo $$! > $(FE_PID)
	@sleep 3
	@if curl -s --max-time 2 http://localhost:$(FRONTEND_PORT) > /dev/null 2>&1; then \
		echo "$(GREEN)  ✓ Frontend ativo em http://localhost:$(FRONTEND_PORT)$(RESET)"; \
	else \
		echo "$(YELLOW)  ⚠ Frontend iniciando... verifique com: make logs-frontend$(RESET)"; \
	fi

# -----------------------------------------------------------------------------
# Parar processos
# -----------------------------------------------------------------------------
stop: stop-backend stop-frontend
	@echo "$(GREEN)✓ Todos os processos parados$(RESET)"

stop-backend:
	@if [ -f $(BE_PID) ]; then \
		PID=$$(cat $(BE_PID)); \
		if kill -0 $$PID 2>/dev/null; then \
			kill $$PID && echo "$(CYAN)→ Backend parado (PID $$PID)$(RESET)"; \
		fi; \
		rm -f $(BE_PID); \
	fi
	@pkill -f "[u]vicorn main:app" 2>/dev/null || true
	@sleep 0.5

stop-frontend:
	@if [ -f $(FE_PID) ]; then \
		PID=$$(cat $(FE_PID)); \
		if kill -0 $$PID 2>/dev/null; then \
			kill $$PID && echo "$(CYAN)→ Frontend parado (PID $$PID)$(RESET)"; \
		fi; \
		rm -f $(FE_PID); \
	fi
	@pkill -f "[v]ite --port $(FRONTEND_PORT)" 2>/dev/null || true

restart: stop dev

restart-backend: stop-backend dev-backend

restart-frontend: stop-frontend dev-frontend

# -----------------------------------------------------------------------------
# Status
# -----------------------------------------------------------------------------
status:
	@echo "$(CYAN)Status dos serviços:$(RESET)"
	@printf "  Backend  ($(BACKEND_PORT)):  "
	@if curl -s --max-time 2 http://localhost:$(BACKEND_PORT)/health > /dev/null 2>&1; then \
		echo "$(GREEN)● rodando$(RESET)"; \
	else \
		echo "$(RED)○ parado$(RESET)"; \
	fi
	@printf "  Frontend ($(FRONTEND_PORT)): "
	@if ss -tlnp 2>/dev/null | grep -q ":$(FRONTEND_PORT) "; then \
		echo "$(GREEN)● rodando$(RESET)"; \
	else \
		echo "$(RED)○ parado$(RESET)"; \
	fi

check-ports:
	@echo "$(CYAN)Processos nas portas da aplicação:$(RESET)"
	@ss -tlnp 2>/dev/null | grep ":$(BACKEND_PORT) " || echo "  :$(BACKEND_PORT) livre"
	@ss -tlnp 2>/dev/null | grep ":$(FRONTEND_PORT) " || echo "  :$(FRONTEND_PORT) livre"

# -----------------------------------------------------------------------------
# Testes
# -----------------------------------------------------------------------------
test: test-backend
	@echo "$(GREEN)✓ Todos os testes passaram$(RESET)"

test-backend:
	@echo "$(CYAN)→ Rodando testes do backend...$(RESET)"
	@if [ -d $(BACKEND_DIR)/tests ]; then \
		cd $(BACKEND_DIR) && $(PY) -m pytest tests/ -v --tb=short; \
	else \
		echo "$(YELLOW)  Nenhuma pasta tests/ encontrada. Rodando smoke test...$(RESET)"; \
		$(MAKE) --no-print-directory _smoke-test-backend; \
	fi

_smoke-test-backend:
	@echo "$(CYAN)→ Smoke test: geração de planta...$(RESET)"
	@cd $(BACKEND_DIR) && $(PY) -c "\
from models.inputs import GenerationRequest, TerrainInput, HouseInput, SetbackInput; \
from engine.floor_plan_engine import generate_plans; \
import uuid; \
req = GenerationRequest( \
    terrain=TerrainInput(width=10, depth=20, orientation='north'), \
    house=HouseInput(bedrooms=2, suites=1, bathrooms=2, \
        has_living_room=True, has_dining_room=True, has_kitchen=True, \
        has_laundry=True, garage_spaces=1), \
    setbacks=SetbackInput(front=5, back=1.5, left=1.5, right=1.5), \
); \
resp = generate_plans(req, str(uuid.uuid4())); \
assert len(resp.plans) == 3, 'Deveria gerar 3 variações'; \
for p in resp.plans: \
    assert p.png_base64, 'PNG não gerado'; \
    assert len(p.rooms) > 0, 'Nenhum cômodo posicionado'; \
    print(f'  ✓ {p.variation}: {p.total_area:.1f}m², {len(p.rooms)} cômodos'); \
print('Smoke test OK'); \
"
	@echo "$(GREEN)✓ Smoke test passou$(RESET)"

generate-sample:
	@echo "$(CYAN)→ Gerando planta de exemplo via API...$(RESET)"
	@curl -s -X POST http://localhost:$(BACKEND_PORT)/plans/generate \
		-H "Content-Type: application/json" \
		-d '{ \
			"terrain": {"width": 12, "depth": 25, "orientation": "north"}, \
			"house": { \
				"bedrooms": 2, "suites": 1, "bathrooms": 2, \
				"has_living_room": true, "has_dining_room": true, \
				"has_kitchen": true, "has_laundry": true, \
				"has_office": false, "has_balcony": true, \
				"has_terrace": false, "has_storage": false, \
				"garage_spaces": 1, "extra_notes": null \
			}, \
			"setbacks": {"front": 5, "back": 1.5, "left": 1.5, "right": 1.5} \
		}' \
		| python3 -c "\
import json, sys; \
d = json.load(sys.stdin); \
print(f\"request_id: {d['request_id'][:8]}\"); \
[print(f\"  {p['variation']}: {p['total_area']:.1f}m², {len(p['rooms'])} cômodos, PNG {len(p['png_base64'])} chars\") for p in d['plans']]; \
first_id = d['plans'][0]['id']; \
print(f\"\nDXF da variação compacta:\"); \
print(f\"  curl http://localhost:$(BACKEND_PORT)/plans/{first_id}/dxf --output planta.dxf\"); \
"

# -----------------------------------------------------------------------------
# Lint
# -----------------------------------------------------------------------------
lint: lint-backend lint-frontend
	@echo "$(GREEN)✓ Lint completo sem erros$(RESET)"

lint-backend:
	@echo "$(CYAN)→ Lint backend (ruff)...$(RESET)"
	@if $(PY) -m ruff --version > /dev/null 2>&1; then \
		cd $(BACKEND_DIR) && $(PY) -m ruff check . --exclude venv; \
	else \
		$(PIP) install -q ruff && \
		cd $(BACKEND_DIR) && $(PY) -m ruff check . --exclude venv; \
	fi
	@echo "$(GREEN)  ✓ Backend OK$(RESET)"

lint-frontend:
	@echo "$(CYAN)→ Lint frontend (eslint)...$(RESET)"
	@cd $(FRONTEND_DIR) && npm run lint 2>/dev/null || \
		npx eslint src/ --ext .ts,.tsx --max-warnings 0
	@echo "$(GREEN)  ✓ Frontend OK$(RESET)"

typecheck:
	@echo "$(CYAN)→ TypeScript type-check...$(RESET)"
	@cd $(FRONTEND_DIR) && npx tsc --noEmit
	@echo "$(GREEN)  ✓ TypeScript OK$(RESET)"

# -----------------------------------------------------------------------------
# Formatação
# -----------------------------------------------------------------------------
format: format-backend format-frontend
	@echo "$(GREEN)✓ Código formatado$(RESET)"

format-backend:
	@echo "$(CYAN)→ Formatando backend (ruff format)...$(RESET)"
	@if ! $(PY) -m ruff --version > /dev/null 2>&1; then \
		$(PIP) install -q ruff; \
	fi
	@cd $(BACKEND_DIR) && $(PY) -m ruff format . --exclude venv
	@cd $(BACKEND_DIR) && $(PY) -m ruff check . --exclude venv --fix
	@echo "$(GREEN)  ✓ Backend formatado$(RESET)"

format-frontend:
	@echo "$(CYAN)→ Formatando frontend (prettier)...$(RESET)"
	@cd $(FRONTEND_DIR) && \
		(npx prettier --version > /dev/null 2>&1 || npm install -D --silent prettier) && \
		npx prettier --write "src/**/*.{ts,tsx,css}" --log-level warn
	@echo "$(GREEN)  ✓ Frontend formatado$(RESET)"

# -----------------------------------------------------------------------------
# Build de produção
# -----------------------------------------------------------------------------
build-frontend:
	@echo "$(CYAN)→ Build de produção do frontend...$(RESET)"
	@cd $(FRONTEND_DIR) && npm run build
	@echo "$(GREEN)✓ Build em frontend/dist/$(RESET)"

# -----------------------------------------------------------------------------
# Logs
# -----------------------------------------------------------------------------
logs: _ensure-dirs
	@echo "$(CYAN)→ Logs em tempo real (Ctrl+C para sair)...$(RESET)"
	@echo ""
	@tail -f $(BE_LOG) $(FE_LOG) 2>/dev/null || \
		echo "$(YELLOW)Nenhum log encontrado. Rode 'make dev' primeiro.$(RESET)"

logs-backend: _ensure-dirs
	@echo "$(CYAN)→ Log do backend (Ctrl+C para sair)...$(RESET)"
	@tail -f $(BE_LOG) 2>/dev/null || \
		echo "$(YELLOW)Log não encontrado: $(BE_LOG)$(RESET)"

logs-frontend: _ensure-dirs
	@echo "$(CYAN)→ Log do frontend (Ctrl+C para sair)...$(RESET)"
	@tail -f $(FE_LOG) 2>/dev/null || \
		echo "$(YELLOW)Log não encontrado: $(FE_LOG)$(RESET)"

# -----------------------------------------------------------------------------
# Limpeza
# -----------------------------------------------------------------------------
clean: stop
	@echo "$(CYAN)→ Limpando arquivos temporários...$(RESET)"
	@rm -rf $(PID_DIR) $(LOG_DIR)
	@find $(BACKEND_DIR) -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find $(BACKEND_DIR) -name "*.pyc" -delete 2>/dev/null || true
	@find $(BACKEND_DIR) -name ".ruff_cache" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf $(FRONTEND_DIR)/dist
	@echo "$(GREEN)✓ Limpeza concluída$(RESET)"

clean-backend: stop-backend
	@echo "$(CYAN)→ Removendo venv e cache Python...$(RESET)"
	@rm -rf $(VENV)
	@find $(BACKEND_DIR) -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@echo "$(GREEN)✓ Backend limpo$(RESET)"

clean-frontend: stop-frontend
	@echo "$(CYAN)→ Removendo node_modules e dist...$(RESET)"
	@rm -rf $(FRONTEND_DIR)/node_modules $(FRONTEND_DIR)/dist
	@echo "$(GREEN)✓ Frontend limpo$(RESET)"

clean-all: clean clean-backend clean-frontend
	@echo "$(GREEN)✓ Limpeza completa concluída$(RESET)"

# -----------------------------------------------------------------------------
# Docker
# -----------------------------------------------------------------------------
docker-up:
	@echo "$(CYAN)→ Subindo serviços Docker...$(RESET)"
	docker-compose up -d
	@echo "$(GREEN)✓ Containers rodando$(RESET)"
	@echo "  Frontend → http://localhost:$(FRONTEND_PORT)"
	@echo "  Backend  → http://localhost:$(BACKEND_PORT)"
	@echo "  Docs API → http://localhost:$(BACKEND_PORT)/docs"

docker-down:
	@echo "$(CYAN)→ Parando containers...$(RESET)"
	docker-compose down
	@echo "$(GREEN)✓ Containers parados$(RESET)"

docker-build:
	@echo "$(CYAN)→ Rebuild das imagens Docker...$(RESET)"
	docker-compose build --no-cache
	@echo "$(GREEN)✓ Imagens reconstruídas$(RESET)"

docker-logs:
	@echo "$(CYAN)→ Logs Docker (Ctrl+C para sair)...$(RESET)"
	docker-compose logs -f

# -----------------------------------------------------------------------------
# Utilitários internos
# -----------------------------------------------------------------------------
_ensure-dirs:
	@mkdir -p $(PID_DIR) $(LOG_DIR)
