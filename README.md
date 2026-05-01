# MakeBuild

Gerador inteligente de plantas baixas residenciais com validação arquitetônica orientada por regras técnicas.

MakeBuild combina um backend em FastAPI com um motor de geração geométrica (BSP + heurísticas de adjacência) e uma interface React para transformar requisitos de terreno e programa da casa em 3 variações de planta:

- Compacta
- Padrão
- Ampla

Cada variação retorna:

- Prévia PNG em base64
- Lista de cômodos e metadados de área
- Elementos arquitetônicos (portas, janelas, mobiliário técnico)
- Arquivo DXF para CAD
- Checklist de validação com severidade PASS/WARN/FAIL

> Importante: este projeto acelera estudos preliminares e pré-dimensionamento. Ele não substitui projeto executivo assinado por profissional habilitado.

## Destaques

- Geração automática de layout residencial com zoneamento social, íntimo e de serviço
- Estratégias para lotes estreitos com "spine" de circulação
- Três perfis de área por cômodo (compact, standard, spacious)
- Exportação DXF para AutoCAD, FreeCAD e LibreCAD
- Preview visual direto na UI
- Validação arquitetônica categorizada (circulação, dimensionamento, portas, janelas, normas e conforto)

## Arquitetura

```mermaid
flowchart LR
  A[Frontend React + Vite] --> B[FastAPI /plans/generate]
  B --> C[Engine: room_placer + elements_planner]
  C --> D[DXF Builder]
  C --> E[PNG Renderer]
  C --> F[Validation Runner]
  D --> G[(Store em memoria)]
  B --> H[Response: 3 plantas + checks]
  A --> I[Download DXF /plans/:id/dxf]
  I --> G
```

## Stack

- Backend: Python 3.12, FastAPI, Pydantic, ezdxf, matplotlib
- Frontend: React 19, TypeScript, Vite, Tailwind CSS, React Query
- Orquestração local: Makefile
- Ambiente containerizado: Docker + docker-compose

## Quick Start

### 1. Rodando local com Make

Pre-requisitos:

- Python 3.12+
- Node.js 22+
- npm
- make

Instalação e execução:

```bash
make install
make dev
```

Serviços:

- Frontend: http://localhost:5173
- Backend: http://localhost:8000
- Swagger: http://localhost:8000/docs

Para parar:

```bash
make stop
```

### 2. Rodando com Docker

```bash
make docker-up
```

Para encerrar:

```bash
make docker-down
```

## Fluxo de Uso

1. Preencha terreno, recuos e programa de necessidades.
2. Clique em "Gerar Plantas".
3. Compare as variações Compacta, Padrão e Ampla.
4. Abra os detalhes para revisar cômodos, áreas, avisos e checklist.
5. Baixe o DXF da opção escolhida.

## API

### Health Check

```http
GET /health
```

### Gerar Plantas

```http
POST /plans/generate
Content-Type: application/json
```

Exemplo de payload:

```json
{
  "terrain": { "width": 12, "depth": 25, "orientation": "north" },
  "house": {
    "bedrooms": 2,
    "suites": 1,
    "bathrooms": 2,
    "has_living_room": true,
    "has_dining_room": true,
    "has_kitchen": true,
    "has_laundry": true,
    "has_office": false,
    "has_balcony": false,
    "has_terrace": false,
    "has_storage": false,
    "garage_spaces": 1,
    "extra_notes": null
  },
  "setbacks": { "front": 5, "back": 1.5, "left": 1.5, "right": 1.5 }
}
```

### Download DXF

```http
GET /plans/{plan_id}/dxf
```

## Validação Arquitetônica

O motor retorna verificações organizadas por categorias, com IDs rastreáveis (ex.: C1, D2, P6, J2, Z4, N3, A1):

- Circulação
- Dimensionamento
- Portas
- Janelas
- Zonas
- Normas
- Conforto

As regras são condicionais ao programa solicitado. Dependendo dos ambientes presentes no programa da casa, o checklist normalmente retorna entre 30 e 37 verificações por variação.

Referência de critérios e diretrizes:

- [Diretrizes Arquitetônicas](docs/architectural-guidelines.md)

## Comandos Úteis

```bash
make help             # lista todos os alvos
make dev              # sobe backend + frontend
make logs             # acompanha logs em tempo real
make lint             # lint backend + frontend
make lint-frontend    # lint apenas frontend
make typecheck        # verificação TypeScript
make build-frontend   # build de produção do frontend
make generate-sample  # chamada de exemplo na API local
```

## Avaliação Técnica (Maio/2026)

Pontos fortes observados:

- Boa modularização do backend em engine, rules, models e validação
- UX clara no frontend com fluxo guiado em etapas
- Entrega de valor completa: geração + validação + visualização + exportação
- Documentação técnica detalhada em docs/

Riscos e limitações atuais:

- Armazenamento de DXF em memória (sem persistência entre reinicializações)
- Campo base_plan_id definido no contrato, mas ainda sem uso no engine
- Validações dependem de geometria 2D (não cobrem aspectos executivos completos)
- Meta de testes automatizados ainda em evolução

## Estrutura do Projeto

```text
.
├── backend
│   ├── engine
│   ├── models
│   ├── rules
│   ├── main.py
│   └── requirements.txt
├── frontend
│   ├── src
│   ├── package.json
│   └── vite.config.ts
├── docs
│   └── architectural-guidelines.md
├── docker-compose.yml
└── Makefile
```

## Roadmap

- Persistência de projetos (DB/cache com expiração)
- Refinamento de planta a partir de uma variação base
- Histórico de gerações por usuário
- Melhorias de explainability para checks FAIL/WARN
- Expansão de cenários arquitetônicos (mais tipologias e restrições)

## Contribuindo

Contribuições são bem-vindas por meio de issues e pull requests.

Sugestão de fluxo:

1. Abra uma issue descrevendo a melhoria.
2. Crie uma branch temática.
3. Envie PR com contexto técnico e evidências de validação.

## Licença

Defina aqui a licença oficial do projeto antes da publicação (por exemplo MIT, Apache-2.0 ou outra política interna).
