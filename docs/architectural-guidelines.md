# Diretrizes Arquitetônicas para Geração Algorítmica de Plantas Baixas Residenciais

> **Escopo:** Residência unifamiliar de 1 ou 2 pavimentos, Brasil, uso urbano.  
> **Normas-base:** ABNT NBR 15575:2013 (Desempenho), NBR 9050:2020 (Acessibilidade), NBR 6118:2014 (Estrutura), Código Civil art. 1.301 (afastamentos) e diretrizes do Ministério das Cidades.  
> **Versão:** 1.0 — Maio/2026

---

## Sumário

1. [Filosofia de Projeto](#1-filosofia-de-projeto)
2. [Zonamento Funcional](#2-zonamento-funcional)
3. [Hierarquia de Circulação e Fluxos](#3-hierarquia-de-circulação-e-fluxos)
4. [Orientação Solar e Ventos Dominantes](#4-orientação-solar-e-ventos-dominantes)
5. [Iluminação Natural](#5-iluminação-natural)
6. [Ventilação Natural e Cruzada](#6-ventilação-natural-e-cruzada)
7. [Dimensionamentos Mínimos e Normas](#7-dimensionamentos-mínimos-e-normas)
8. [Proporções Ideais por Cômodo](#8-proporções-ideais-por-cômodo)
9. [Espessura de Paredes e Módulos Estruturais](#9-espessura-de-paredes-e-módulos-estruturais)
10. [Portas — Posicionamento, Colisões e Sentido de Abertura](#10-portas--posicionamento-colisões-e-sentido-de-abertura)
11. [Janelas — Posicionamento e Conflitos com Mobiliário](#11-janelas--posicionamento-e-conflitos-com-mobiliário)
12. [Banheiros e Suítes](#12-banheiros-e-suítes)
13. [Cozinha e Área de Serviço](#13-cozinha-e-área-de-serviço)
14. [Dormitórios](#14-dormitórios)
15. [Sala de Estar, Sala de Jantar e Integração](#15-sala-de-estar-sala-de-jantar-e-integração)
16. [Garagem e Acessos Veiculares](#16-garagem-e-acessos-veiculares)
17. [Afastamentos e Recuos](#17-afastamentos-e-recuos)
18. [Áreas de Lazer — Varanda, Terraço e Quintal](#18-áreas-de-lazer--varanda-terraço-e-quintal)
19. [Checklist de Validação Algorítmica](#19-checklist-de-validação-algorítmica)

---

## 1. Filosofia de Projeto

Uma planta baixa residencial de qualidade não é apenas um arranjo geométrico de cômodos. É um roteiro de vida — um mapa que determina como os moradores se movem, se relacionam, descansam e trabalham dentro de um espaço. O arquiteto experiente sabe que metros quadrados bem distribuídos valem mais do que área bruta mal resolvida.

### 1.1 Princípios Inegociáveis

- **Habitabilidade funcional:** Todo espaço deve ser utilizável conforme seu programa. Uma sala de 12 m² com proporção 1:4 é menos funcional do que 10 m² com proporção 1:1,3.
- **Economia de movimento:** O percurso diário mais frequente (entrada → cozinha → área de serviço; quarto → banheiro) deve ser o mais curto e direto possível.
- **Privacidade graduada:** A planta deve filtrar o acesso progressivamente — o visitante entra na zona social sem atravessar a zona íntima.
- **Conforto ambiental passivo:** Antes de qualquer equipamento mecânico, a geometria da planta deve maximizar ventilação e iluminação natural.
- **Flexibilidade de mobiliário:** Um cômodo tecnicamente bem dimensionado admite ao menos duas configurações distintas de mobiliário sem perda de funcionalidade.

### 1.2 Hierarquia de Decisões

Quando parâmetros conflitam, a prioridade de resolução deve seguir a ordem:

1. Segurança estrutural e normas de saída de emergência
2. Afastamentos legais (recuos)
3. Habitabilidade mínima (áreas e pé-direito da NBR 15575)
4. Privacidade e separação de zonas
5. Conforto ambiental (orientação solar, ventilação)
6. Eficiência de circulação
7. Estética e proporção

---

## 2. Zonamento Funcional

A divisão em zonas é o alicerce de qualquer planta residencial. Viola-la gera plantas confusas, desconfortáveis e de difícil venda ou locação.

### 2.1 As Três Zonas Fundamentais

| Zona        | Cômodos                                                                     | Característica                                                                            |
| ----------- | --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| **Social**  | Sala de estar, sala de jantar, home office, garagem, varanda social, lavabo | Recebe visitantes; maior abertura para o exterior; pé-direito generoso desejável          |
| **Íntima**  | Dormitórios, suítes, banheiros, closet                                      | Máxima privacidade; acesso mediado por hall ou corredor; não é caminho de passagem        |
| **Serviço** | Cozinha, área de serviço/lavanderia, despensa, depósito, terraço de serviço | Acesso à rua de serviço (quando houver); separação acústica desejável; janela obrigatória |

### 2.2 Regras de Transição Entre Zonas

- **Zona Social → Zona Íntima:** obrigatoriamente mediada por um hall, corredor ou antecâmara de ao menos 0,90 m de largura. Nunca por dentro de outro cômodo social (sala de jantar não deve ser passagem para os quartos).
- **Zona Social → Zona de Serviço:** pode ser direta (cozinha integrada à sala em plantas contemporâneas) ou separada por porta. Quando direta, separação visual mínima por bancada ou ilha.
- **Zona Íntima ↔ Zona de Serviço:** nunca devem ser contíguas sem mediação. A rota íntima → serviço deve passar pela zona social ou por corredor próprio.

### 2.3 O Hall como Elemento Articulador

O hall de distribuição é o pulmão da planta. Deve:

- Dar acesso direto a todos os dormitórios e banheiros sociais/de serviço da zona íntima.
- Não exigir que o morador atravesse um dormitório para chegar a outro.
- Ter largura mínima de **0,90 m** (funcional) e ideal de **1,10 m** (confortável).
- Ter acesso à iluminação natural ou artificial de emergência.
- Em plantas com mais de 3 dormitórios, ter comprimento ≤ 6,0 m para evitar a sensação de "corredor de hotel".

```
✅ CORRETO                        ❌ INCORRETO

 [Sala] ──→ [Hall] ──→ [Q1]        [Sala] ──→ [Q1] ──→ [Q2]
                   ──→ [Q2]                          ──→ [BH]
                   ──→ [BH]        (Q2 e BH acessados por Q1 = violação de privacidade)
```

### 2.4 Proporção de Áreas por Zona (referência empírica)

| Porte da casa            | Social | Íntima | Serviço | Circulação |
| ------------------------ | ------ | ------ | ------- | ---------- |
| Econômica (50–70 m²)     | 25–30% | 45–50% | 15–20%  | 8–12%      |
| Médio padrão (80–130 m²) | 30–35% | 40–45% | 15–18%  | 8–10%      |
| Alto padrão (150 m²+)    | 35–40% | 35–40% | 15–20%  | 8–12%      |

---

## 3. Hierarquia de Circulação e Fluxos

### 3.1 Classificação de Circulações

| Tipo           | Largura mínima | Largura ideal | Exemplos                                                |
| -------------- | -------------- | ------------- | ------------------------------------------------------- |
| **Principal**  | 1,20 m         | 1,40 m        | Hall de entrada, corredor principal de acesso a quartos |
| **Secundária** | 0,90 m         | 1,10 m        | Corredor entre cômodos, acesso a banheiro social        |
| **De serviço** | 0,80 m         | 1,00 m        | Passagem lateral de garagem, acesso a depósito          |
| **Íntima**     | 0,80 m         | 0,90 m        | Passagem dentro de suíte, entre closet e banheiro       |

### 3.2 Regras de Fluxo

1. **Regra do salto único:** O acesso a qualquer cômodo íntimo a partir do hall principal deve exigir no máximo 1 porta intermediária. Dois saltos (hall → antecâmara → quarto) são aceitáveis em suítes master de alto padrão.

2. **Regra de não-passagem:** Dormitórios, suítes e banheiros **nunca** devem ser utilizados como corredor de circulação para outros cômodos. Banheiro de serviço não pode ser acesso exclusivo a um dormitório (exceto banheiro privativo de suíte).

3. **Regra do triângulo de atividades:** Os três fluxos mais frequentes em uma residência são:
   - Entrada → sala de estar
   - Sala de estar → cozinha
   - Dormitório → banheiro  
     Os três devem ser os mais curtos e sem obstáculos da planta.

4. **Regra de emergência:** Toda rota de saída da edificação deve estar desobstruída. Em 2 pavimentos, a escada não pode estar atrás de porta com chave.

### 3.3 Distâncias Máximas Recomendadas

| Percurso                               | Distância máxima recomendada |
| -------------------------------------- | ---------------------------- |
| Entrada principal → qualquer cômodo    | 12 m (sem escada)            |
| Hall íntimo → dormitório mais afastado | 8 m                          |
| Cozinha → banheiro de serviço          | 5 m                          |
| Dormitório → banheiro mais próximo     | 6 m                          |

---

## 4. Orientação Solar e Ventos Dominantes

> **Referência hemisférica:** Brasil — hemisfério sul. O sol nasce a Leste, culmina ao Norte e se põe a Oeste.

### 4.1 Mapeamento de Fachadas por Cômodo

| Fachada   | Características                                                                           | Cômodos recomendados                                                         |
| --------- | ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| **Norte** | Sol durante todo o dia (inverno); maior insolação; quente no verão se não houver proteção | Salas de estar e jantar, varanda coberta, dormitórios principais (com brise) |
| **Leste** | Sol da manhã (suave); agradável; aquece o ambiente para início do dia                     | Dormitórios, cozinha, café da manhã                                          |
| **Sul**   | Sem insolação direta; iluminação difusa uniforme; mais frio                               | Garagem, depósito, área de serviço, banheiros sem janela                     |
| **Oeste** | Sol da tarde (intenso); mais quente; difícil de controlar                                 | Evitar dormitórios e salas sem proteção; aceito para garagem e serviço       |

### 4.2 Regras de Orientação por Tipo de Cômodo

- **Dormitórios:** preferencialmente Norte ou Leste. Sul é aceitável com janelas maiores. Oeste é indesejável (calor no período de descanso noturno).
- **Cozinha:** preferencialmente Leste ou Norte. O Oeste aquece demais o ambiente de trabalho culinário no período da tarde.
- **Sala de estar:** Norte é ideal (sol no inverno, controlável no verão com beirado). Nordeste é excelente.
- **Banheiros:** qualquer orientação é aceitável. Se externa, evitar Oeste por calor.
- **Garagem:** Sul é ideal (não há perda de insolação útil; protege fachada mais nobre).

### 4.3 Ventos Dominantes

- Identificar a direção predominante dos ventos para a região (Rio de Janeiro: NE; São Paulo: SE/S; Nordeste: E/SE).
- A fachada de entrada de ventos deve ter aberturas nos cômodos de maior permanência (sala, dormitórios).
- Cômodos úmidos (cozinha, banheiro, lavanderia) devem estar na saída do vento para não contaminar os demais cômodos com vapores e odores.

### 4.4 Parâmetros de Entrada do Algoritmo

Quando o usuário informa a orientação da testada do terreno, o algoritmo deve:

1. Definir qual fachada da edificação enfrenta cada ponto cardeal.
2. Atribuir prioridade de fachada por cômodo conforme tabela 4.1.
3. Penalizar configurações que coloquem dormitórios na fachada Oeste sem que haja opção alternativa.

---

## 5. Iluminação Natural

### 5.1 Índices Mínimos (NBR 15575)

| Tipo de ambiente                | Razão mínima janela/piso   | Razão recomendada             |
| ------------------------------- | -------------------------- | ----------------------------- |
| Cômodo habitável (sala, quarto) | 1/8 da área do piso        | 1/6                           |
| Cozinha                         | 1/8                        | 1/6                           |
| Banheiro com janela             | 1/10                       | 1/8                           |
| Corredor/hall                   | Iluminação indireta aceita | Janela zenitial ou emprestada |

> Exemplo: dormitório de 12 m² exige no mínimo 1,50 m² de janela (1/8). Janela de 1,20 × 1,40 m = 1,68 m² ✅

### 5.2 Regras de Posicionamento de Janelas para Iluminação

- Janelas altas (peitoril 1,20 m+) lançam luz mais fundo no ambiente, iluminando melhor a área central do cômodo.
- Janelas em duas paredes opostas ou perpendiculares eliminam zonas de sombra profunda.
- Em cômodos de mais de 4,0 m de profundidade (distância da janela até a parede oposta), uma janela única raramente é suficiente — usar janela adicional, claraboia ou cobogó.
- **Luz emprestada** (janela interna entre cômodos ou janela para corredor envidraçado) é aceitável para halls e banheiros internos, mas não substitui janela externa em cômodos habitáveis.

### 5.3 Proteção Solar

- Beirados/alpendres com profundidade de **H/2** (metade da altura do pé-direito até a base da janela) bloqueiam o sol de verão (alto) sem impedir o sol de inverno (baixo) na fachada Norte.
- Brises verticais são mais eficientes na fachada Leste e Oeste.
- O algoritmo não precisa modelar beirados, mas deve registrar alerta quando cômodo nobre (sala, dormitório principal) está na fachada Oeste sem indicação de proteção.

---

## 6. Ventilação Natural e Cruzada

### 6.1 Conceito de Ventilação Cruzada

Ventilação cruzada ocorre quando existem aberturas em **paredes opostas ou perpendiculares** de um cômodo, permitindo que o vento entre por um lado e saia pelo outro. É o método mais eficiente de ventilação passiva e reduz dependência de ar-condicionado.

```
Vento →  [Janela A]  ════════════════════  [Janela B]  → saída
               parede Norte             parede Sul
                      ←── fluxo de ar ───→
```

### 6.2 Regras de Ventilação por Cômodo

| Cômodo        | Requisito mínimo                      | Recomendado                           |
| ------------- | ------------------------------------- | ------------------------------------- |
| Dormitório    | 1 janela externa (NBR mínimo)         | 2 janelas em paredes diferentes       |
| Sala de estar | 1 janela + 1 abertura (porta varanda) | Ventilação cruzada                    |
| Cozinha       | 1 janela (obrigatória)                | Janela + exaustor ou segunda abertura |
| Banheiro      | 1 janela ou exaustor mecânico         | Janela externa direta                 |
| Lavanderia    | 1 janela (obrigatória)                | Janela + porta de serviço             |

### 6.3 O Corredor Central como Inimigo da Ventilação

Plantas com corredor central longitudinal criam uma barreira que **separa** os dormitórios das salas, impedindo ventilação cruzada em nível de planta. Estratégias de mitigação:

- **Pátio interno:** corredor aberto ou coberto com pergolado entre as zonas.
- **Corredor lateral:** posicionar o corredor numa das laterais, deixando os dormitórios em fila com janelas para o exterior em dois lados.
- **Corredor central com aberturas zenitiais:** claraboias no corredor permitem tiragem térmica.

### 6.4 Cômodos Úmidos e Contaminação de Ar

A ventilação deve "correr" dos cômodos secos (sala, quarto) em direção aos cômodos úmidos (cozinha, banheiro, lavanderia). O algoritmo deve verificar que cômodos úmidos estão posicionados de forma que o vento dominante não os atravesse antes de atingir os cômodos de permanência prolongada.

---

## 7. Dimensionamentos Mínimos e Normas

### 7.1 Tabela de Áreas e Dimensões Mínimas (NBR 15575:2013)

| Cômodo                        | Área mínima (m²) | Dimensão mínima de frente (m) | Pé-direito mínimo (m) |
| ----------------------------- | ---------------- | ----------------------------- | --------------------- |
| Dormitório duplo              | 9,00             | 2,40                          | 2,40                  |
| Dormitório individual         | 7,50             | 2,00                          | 2,40                  |
| Suíte (dormitório + banheiro) | 11,50            | 2,40 (dorm.)                  | 2,40                  |
| Banheiro de suíte             | 2,50             | 1,20                          | 2,20                  |
| Banheiro social (lavabo)      | 1,50             | 0,90                          | 2,20                  |
| Banheiro completo             | 3,50             | 1,20                          | 2,20                  |
| Sala de estar (até 2 dorms.)  | 10,00            | 2,80                          | 2,40                  |
| Sala de estar (3+ dorms.)     | 12,00            | 3,00                          | 2,40                  |
| Sala de jantar                | 5,00             | 2,00                          | 2,40                  |
| Cozinha                       | 5,00             | 1,80                          | 2,40                  |
| Área de serviço/lavanderia    | 3,00             | 1,50                          | 2,20                  |
| Corredor/hall                 | —                | 0,90                          | 2,20                  |
| Garagem (1 vaga)              | 12,00            | 2,40                          | 2,20                  |
| Garagem (2 vagas lado a lado) | 25,00            | 5,00                          | 2,20                  |

> **Nota:** As áreas da tabela são mínimas absolutas. Plantas de alto padrão devem usar os valores da coluna "Área ideal" da seção 8.

### 7.2 Larguras de Portas (NBR 9050:2020)

| Uso                 | Largura mínima (folha) | Largura acessível |
| ------------------- | ---------------------- | ----------------- |
| Entrada principal   | 0,90 m                 | 1,00 m            |
| Dormitório          | 0,80 m                 | 0,90 m            |
| Banheiro            | 0,70 m                 | 0,80 m            |
| Banheiro acessível  | 0,80 m                 | 0,90 m            |
| Garagem (pedestre)  | 0,80 m                 | 0,90 m            |
| Corredor de serviço | 0,80 m                 | —                 |

### 7.3 Altura de Janelas

| Parâmetro                               | Valor mínimo        | Valor recomendado   |
| --------------------------------------- | ------------------- | ------------------- |
| Peitoril (cômodo habitável)             | 0,60 m              | 0,90 m              |
| Peitoril (segurança — acima do 1º pav.) | 1,00 m              | 1,10 m              |
| Peitoril (banheiro com privacidade)     | 1,50 m              | 1,60 m              |
| Verga (topo da janela)                  | pé-direito − 0,20 m | pé-direito − 0,10 m |

---

## 8. Proporções Ideais por Cômodo

Uma sala com a área correta mas proporções erradas é inutilizável. A razão largura:comprimento define quais configurações de mobiliário são possíveis.

### 8.1 Razões Recomendadas

| Cômodo                    | Razão L:C mínima | Razão L:C máxima | Nota                                                 |
| ------------------------- | ---------------- | ---------------- | ---------------------------------------------------- |
| Dormitório                | 1 : 1,0          | 1 : 1,50         | Próximo ao quadrado favorece layout de cama          |
| Suíte (apenas dormitório) | 1 : 1,0          | 1 : 1,50         | —                                                    |
| Sala de estar             | 1 : 1,0          | 1 : 1,80         | Evitar retângulos muito alongados                    |
| Sala de jantar            | 1 : 1,0          | 1 : 2,00         | Mesas retangulares toleram mais comprimento          |
| Cozinha                   | 1 : 1,20         | 1 : 2,50         | Cozinhas muito quadradas dificultam bancada contínua |
| Banheiro completo         | 1 : 1,20         | 1 : 2,00         | —                                                    |
| Banheiro de suíte         | 1 : 1,00         | 1 : 2,00         | —                                                    |
| Corredor                  | 1 : 3,00         | 1 : 8,00         | Acima de 1:8 parece "tubo"                           |
| Hall de entrada           | 1 : 1,00         | 1 : 2,50         | —                                                    |
| Garagem                   | 1 : 1,60         | 1 : 2,20         | Para cabeceiras de carro                             |
| Área de serviço           | 1 : 1,50         | 1 : 3,50         | Bancada linear exige comprimento                     |
| Escritório/home office    | 1 : 1,00         | 1 : 1,80         | —                                                    |

### 8.2 Como Aplicar no Algoritmo

Quando o algoritmo particionar áreas:

1. Calcular a razão do retângulo resultante antes de finalizar a divisão.
2. Se a razão cair fora do intervalo da tabela, forçar reajuste da dimensão de divisão.
3. Priorizar dimensão mínima de frente da seção 7.1 antes da razão — largura mínima é inegociável.

---

## 9. Espessura de Paredes e Módulos Estruturais

### 9.1 Espessuras Padrão

| Tipo de parede            | Espessura (m) | Observação                              |
| ------------------------- | ------------- | --------------------------------------- |
| Externa / estrutural      | 0,15          | Bloco cerâmico 14 cm + revestimento     |
| Divisória interna         | 0,10          | Bloco cerâmico 9 cm + revestimento      |
| Parede hidráulica         | 0,15          | Banheiro/cozinha; shafts passam por ela |
| Parede de alvenaria dupla | 0,25          | Fachadas com câmara de ar (alto padrão) |

> **Impacto no cômputo de área:** A área interna útil de um cômodo é medida entre faces internas das paredes. Um cômodo especificado como "3,00 × 4,00 m" tem área de 12,00 m² úteis, mas ocupa no mínimo 3,20 × 4,20 m na planta estrutural (adicionando espessura das paredes de ambos os lados).

### 9.2 Módulo Estrutural

- O módulo básico de alvenaria cerâmica é **0,15 m** (1/2 bloco + junta). Dimensões de cômodos múltiplas de 0,15 m evitam quebra de bloco e facilitam execução.
- Dimensões ideais de cômodo seguem progressão: 2,40 / 2,55 / 2,70 / 2,85 / 3,00 / 3,15 / 3,30... m.
- O algoritmo deve arredondar dimensões para o múltiplo de 0,15 m mais próximo após calcular a área-alvo.

### 9.3 Paredes Compartilhadas (Back-to-Back)

- **Banheiros back-to-back** (dois banheiros separados pela mesma parede hidráulica) reduzem custo de instalação hidráulica em até 40%. São uma boa prática construtiva.
- **Cozinha e área de serviço** devem compartilhar parede hidráulica ou estar imediatamente adjacentes para reduzir comprimento de tubulações.
- O shaft (coluna de esgoto) deve estar alinhado verticalmente em plantas de 2 pavimentos.

---

## 10. Portas — Posicionamento, Colisões e Sentido de Abertura

### 10.1 Largura e Posicionamento na Parede

- A porta deve estar posicionada com distância mínima de **0,10 m** da quina da parede (espaço para batente + guarnição).
- Em paredes de menos de **2,0 m de comprimento**, não posicionar mais de uma porta.
- A porta não deve ser instalada em parede que receberá móvel fixo (guarda-roupa embutido, armário de cozinha) sem folga suficiente de **pelo menos 0,10 m** entre a porta e o móvel previsto.

### 10.2 Regra dos 90° — Colisão de Folhas

Quando duas portas estão na mesma área de circulação, suas folhas **não podem colidir** quando abertas simultaneamente. Verificar:

```
Folga mínima livre após abertura: 0,60 m

[Porta A] → ←↑ (arco de abertura 90°)
                ↑ folga ≥ 0,60 m necessária
             ← [Porta B] (arco de abertura 90°)
```

- Portas em paredes perpendiculares: verificar se os arcos se intersectam.
- Portas em paredes opostas: se alinhadas, a folga deve ser ≥ largura da folha + 0,10 m.

### 10.3 Sentido de Abertura — Regras

| Situação                    | Sentido correto                                                                    |
| --------------------------- | ---------------------------------------------------------------------------------- |
| Porta de entrada principal  | Abre para dentro da residência                                                     |
| Porta de dormitório         | Abre para dentro do cômodo                                                         |
| Porta de banheiro           | **Abre para fora do banheiro** (segurança: alguém que cair não bloqueia a porta)   |
| Porta de banheiro de suíte  | Pode abrir para dentro se espaço interno permitir sem colidir com peças sanitárias |
| Porta de garagem (pedestre) | Abre para fora da garagem (saída de emergência)                                    |
| Porta de emergência / saída | Sempre abre para fora na direção de fuga                                           |

### 10.4 Folga de Circulação Após a Porta

Após a abertura de uma porta (arco de 90°), deve restar um espaço livre de **mínimo 0,60 m** entre a folha aberta e qualquer obstáculo (parede, móvel fixo, outra porta, borda de cama).

```
Passagem ≥ 0,60 m      |Folha aberta|     Obstáculo
◄─────────────────────── min 0,60 m ──────────►
```

### 10.5 Portas e Largura de Corredor

A porta não deve, ao abrir, reduzir a largura útil de passagem de um corredor abaixo de **0,90 m**. Se o corredor tem 0,90 m, a porta deve abrir para dentro de um cômodo, nunca para o corredor.

---

## 11. Janelas — Posicionamento e Conflitos com Mobiliário

### 11.1 Conflitos a Evitar

| Situação de conflito                              | Motivo                                                  | Solução                                               |
| ------------------------------------------------- | ------------------------------------------------------- | ----------------------------------------------------- |
| Janela na parede de cabeceira da cama             | Correntes de ar, falta de privacidade, colisão com cama | Mover janela para parede lateral ou oposta            |
| Janela atrás de armário de cozinha                | Armário bloqueia abertura e iluminação                  | Posicionar janela acima da bancada (peitoril = tampo) |
| Janela na parede onde vai o guarda-roupa embutido | Guarda-roupa bloqueia a janela                          | Posicionar janela na parede oposta ou lateral         |
| Janela próxima ao chuveiro sem proteção           | Privacidade e vazamento                                 | Peitoril alto (≥ 1,60 m) ou veneziana                 |
| Janela muito próxima da quina (< 0,30 m)          | Problema estrutural e estético                          | Distância mínima de 0,30 m da quina                   |

### 11.2 Posicionamento em Relação às Portas

- A janela não deve ser posicionada na mesma parede que uma porta a menos de **0,50 m** de distância, pois a folha aberta bloqueia a janela.
- Em paredes com largura ≤ 1,80 m, evitar janela e porta na mesma parede.

### 11.3 Janelas em Banheiros

- Peitoril mínimo de **1,50 m** para privacidade visual do interior.
- Se banheiro for interno (sem parede externa), usar ventilação mecânica forçada (exaustor) — é permitido pela NBR 15575.
- Janela de banheiro no pavimento térreo com calçada pública: peitoril mínimo **1,70 m** ou vidro jateado.

### 11.4 Número de Janelas por Cômodo

| Área do cômodo             | Número mínimo de janelas |
| -------------------------- | ------------------------ |
| < 10 m²                    | 1                        |
| 10–20 m²                   | 1 (largo) ou 2           |
| > 20 m²                    | 2 (em paredes distintas) |
| Cozinha (qualquer tamanho) | 1 (obrigatória)          |
| Sala > 15 m²               | 2 (ventilação cruzada)   |

---

## 12. Banheiros e Suítes

### 12.1 Peças Sanitárias — Espaço Mínimo de Uso

| Peça            | Largura da peça            | Espaço de uso frontal | Espaço lateral     |
| --------------- | -------------------------- | --------------------- | ------------------ |
| Bacia sanitária | 0,37–0,42 m                | 0,60 m (à frente)     | 0,15 m (cada lado) |
| Chuveiro box    | 0,90 × 0,90 m (mínimo)     | —                     | —                  |
| Pia/lavatório   | 0,40–0,55 m (profundidade) | 0,60 m                | 0,10 m             |
| Banheira        | 0,70 × 1,50 m (mínimo)     | 0,60 m (1 lado)       | —                  |

### 12.2 Layout Sequencial do Banheiro

A sequência funcional recomendada para layout linear:

```
[Pia] → [Bacia] → [Chuveiro/Box]
```

Esta ordem permite que: (1) o lavabo fique próximo da entrada, acessível sem entrar no espaço molhado; (2) o box fique no fundo, mais privado; (3) a sequência de uso matinal seja linear sem cruzamentos.

### 12.3 Banheiro de Suíte — Regras Específicas

- **Acesso exclusivo e direto** do dormitório da suíte. Nunca acessado por corredor externo (salvo em plantas de altíssimo padrão com antecâmara própria).
- **Sem segundo acesso** de corredor ou outro cômodo — isso transformaria o banheiro de suíte em banheiro social, violando a privacidade da suíte.
- A porta do banheiro de suíte não deve ser visível da entrada do dormitório sem que o visitante adentre profundamente o quarto (princípio de privacidade visual).

### 12.4 Banheiro Social (Compartilhado)

- Deve ser acessado exclusivamente pelo hall/corredor, nunca por dentro de dormitório.
- Em casas com 3+ dormitórios, ideal ter 2 banheiros sociais ou 1 banheiro + 1 lavabo.
- Distância máxima de um dormitório ao banheiro social mais próximo: **6,0 m** pelo percurso real de circulação.

### 12.5 Encosto Hidráulico (Back-to-Back)

Dois banheiros separados pela mesma parede ou cozinha/banheiro adjacentes compartilhando a parede hidráulica é a solução mais econômica e tecnicamente correta. O algoritmo deve bonificar essa configuração no sistema de adjacências.

```
[Banheiro 1] | PAREDE HIDRÁULICA | [Banheiro 2]
              ↑
     toda a instalação concentrada aqui
```

---

## 13. Cozinha e Área de Serviço

### 13.1 O Triângulo de Trabalho

O triângulo de trabalho culinário conecta os três pontos de uso mais frequente: **Pia – Fogão/Cooktop – Geladeira**. Regras:

- Perímetro total do triângulo: mínimo **4,0 m**, máximo **9,0 m**.
- Abaixo de 4,0 m: cozinha congestionada, sem espaço de manipulação.
- Acima de 9,0 m: deslocamento excessivo durante preparo.
- Nenhum lado do triângulo deve ser cruzado por circulação de passagem. Se a cozinha é corredor entre sala e área de serviço, o triângulo de trabalho fica comprometido.

```
          [Geladeira]
              /  \
         1,5-2m  1,5-2m
          /        \
      [Pia]─────[Fogão]
           1,2-2,5m
```

### 13.2 Bancada e Armários

- Bancada de trabalho: profundidade padrão **0,60 m**, altura **0,85–0,90 m**.
- Armário aéreo: profundidade **0,35 m**, altura inferior a **1,80 m** do piso (alcance manual).
- Bancada mínima entre pia e fogão: **0,30 m** de espaço de trabalho livre.
- Bancada mínima entre fogão e geladeira: **0,30 m** (por segurança).

### 13.3 Cozinha Integrada vs. Fechada

| Tipo                                  | Vantagens                                                 | Desvantagens                                       | Quando usar                                                |
| ------------------------------------- | --------------------------------------------------------- | -------------------------------------------------- | ---------------------------------------------------------- |
| **Integrada** (sem parede, open plan) | Sensação de amplitude, integração social, mais ventilação | Odores se dispersam, ruído do preparo chega à sala | Apartamentos e casas < 100 m², famílias que cozinham pouco |
| **Semifechada** (balcão ou ilha)      | Separação visual sem perda de integração                  | Requer área maior                                  | Casas 90–150 m²                                            |
| **Fechada** (com porta)               | Máximo isolamento de odores e som                         | Menos integração, precisa de janela própria        | Casas > 120 m², perfil de uso culinário intenso            |

### 13.4 Adjacências Obrigatórias

- **Cozinha ↔ Área de serviço:** devem ser adjacentes ou conectadas por porta interna. Distância máxima de **2 portas** entre as duas.
- **Cozinha ↔ Sala de jantar:** conexão direta ou visual (a menos de 1 porta de distância).
- **Área de serviço:** deve ter acesso ao exterior (porta de serviço ou janela grande) para entrada de mantimentos e saída de lixo, independente do acesso social.

### 13.5 Janela de Cozinha — Obrigatória

A cozinha **sempre** deve ter janela para o exterior. Uma cozinha interna (sem janela) é um risco sanitário e viola a NBR 15575. A janela deve estar posicionada de modo que o vapor/fumaça do fogão seja diretamente ventilado.

---

## 14. Dormitórios

### 14.1 Dimensionamento de Mobiliário Mínimo

Para validar se um dormitório é funcional, o algoritmo deve verificar que os móveis mínimos abaixo cabem sem obstruir a circulação:

| Móvel                       | Dimensões padrão (m) | Circulação necessária ao redor       |
| --------------------------- | -------------------- | ------------------------------------ |
| Cama de casal               | 1,40 × 1,90          | 0,60 m nos 3 lados livres            |
| Cama queen                  | 1,60 × 2,00          | 0,60 m nos 3 lados livres            |
| Cama king                   | 1,93 × 2,03          | 0,70 m nos 3 lados livres            |
| Cama solteiro               | 0,88 × 1,88          | 0,60 m nos 2 lados longos            |
| Guarda-roupa (profundidade) | 0,60                 | + 0,60 m de abertura de portas       |
| Criado-mudo                 | 0,40 × 0,40          | Inserido no espaço de 0,60 m lateral |

### 14.2 Posicionamento da Cama

- **Cabeceira:** posicionar contra parede sólida (sem janela, sem porta). A cabeceira contra parede garante segurança subconsciente e estabilidade de mobiliário.
- A cama **não deve** estar posicionada com a cabeça diretamente sob janela (correntes de ar, privacidade) nem com os pés apontados para a porta (desconforto cultural e visual).
- **Distância da cama à porta:** mínimo 0,60 m de folga de circulação.

### 14.3 Guarda-Roupa e Janela

- O guarda-roupa embutido fica preferencialmente na parede **oposta** ou **lateral** à janela principal.
- Nunca instalar guarda-roupa na parede onde está a janela (bloquearia abertura e iluminação).
- Se não houver parede suficiente sem janela, usar guarda-roupa menor ou closet separado.

### 14.4 Suíte Master

- Área mínima do dormitório: **12,0 m²** (excluindo banheiro e closet).
- Closet integrado (quando previsto): mínimo **3,0 m²**, largura mínima de **1,20 m** para circulação interna.
- Banheiro de suíte master: mínimo **4,5 m²** com box separado e pia dupla em casas de alto padrão.

---

## 15. Sala de Estar, Sala de Jantar e Integração

### 15.1 Sala de Estar — Mobiliário Mínimo

Para validar a funcionalidade, o seguinte conjunto mínimo deve caber com as respectivas folgas:

| Móvel             | Dimensões padrão (m) | Observação                      |
| ----------------- | -------------------- | ------------------------------- |
| Sofá de 3 lugares | 2,20 × 0,85          | + circulação de 0,45 m à frente |
| Mesa de centro    | 0,60 × 1,20          | Entre sofá e TV                 |
| Painel/rack de TV | 1,60 × 0,40          | Na parede oposta ao sofá        |

- **Distância mínima sofá–TV:** 2,00 m (conforto visual para TV de 55").
- **Distância ideal:** 2,50–3,50 m.
- O eixo principal da sala (sofá → TV) não deve ser cruzado por porta em posição que force circulação na frente da TV.

### 15.2 Sala de Jantar

| Configuração da mesa                | Área necessária (mesa + cadeiras + circulação) |
| ----------------------------------- | ---------------------------------------------- |
| Mesa para 4 pessoas (1,20 × 0,80 m) | 3,60 × 3,20 m (11,5 m²)                        |
| Mesa para 6 pessoas (1,60 × 0,90 m) | 4,00 × 3,40 m (13,6 m²)                        |
| Mesa para 8 pessoas (2,00 × 1,00 m) | 4,40 × 3,60 m (15,8 m²)                        |

> A circulação mínima entre a borda da mesa e a parede (ou móvel) é **0,80 m** para cadeira recuada + pessoa passando = **1,10 m** ideal.

### 15.3 Integração Sala–Cozinha–Jantar

O conceito de **open plan** integra as três funções em um único volume. Requisitos:

- Área mínima integrada: **20 m²** para funcionar sem sensação de congestionamento.
- A circulação principal (do acesso → cozinha) não deve cortar a área de estar/jantar.
- Posicionar a ilha ou bancada de cozinha como elemento definidor de zona, não de separação total.

---

## 16. Garagem e Acessos Veiculares

### 16.1 Dimensionamentos Mínimos

| Configuração                         | Largura (m) | Profundidade (m) | Área (m²) |
| ------------------------------------ | ----------- | ---------------- | --------- |
| 1 vaga simples                       | 2,70        | 5,00             | 13,5      |
| 1 vaga confortável                   | 3,00        | 5,50             | 16,5      |
| 2 vagas lado a lado                  | 5,20        | 5,00             | 26,0      |
| 2 vagas em tandem (1 atrás da outra) | 3,00        | 10,00            | 30,0      |
| 3 vagas                              | 7,70        | 5,00             | 38,5      |

> Para SUVs e picapes, adicionar **0,30 m** na largura e **0,50 m** na profundidade.

### 16.2 Posicionamento na Planta

- **Acesso da garagem ao interior da casa:** obrigatório por porta interna, preferencialmente para a área de serviço ou hall social (com desnível de 5 cm e grelha de escoamento para evitar entrada de gases/água).
- A garagem **não deve** ter acesso direto a dormitórios ou banheiros — sempre mediar com corredor, hall ou área de serviço.
- Posicionar garagem preferencialmente na fachada de serviço ou lateral, jamais obstruindo a fachada social principal.
- **Porta de garagem:** largura mínima de **2,40 m** para garagem simples; **4,60 m** para dupla (portão de correr) ou dois portões de **2,30 m** cada.

### 16.3 Acesso de Pedestre Separado

Em terrenos com garagem lateral ou fundos, é boa prática ter:

- **Porta pedestre lateral** separada do portão de veículos para uso rotineiro sem abrir o portão principal.
- Corredor lateral mínimo de **0,90 m** entre a edificação e o muro para passagem de pedestre com objetos.

---

## 17. Afastamentos e Recuos

### 17.1 Referência Legal

Os recuos mínimos são definidos pelo Plano Diretor Municipal e pelo Código de Obras local. Os valores abaixo são os mínimos típicos praticados no Brasil, conforme o Código Civil (art. 1.301) e a Lei 6.766/79:

| Recuo                | Mínimo típico (m) | Observação                                                             |
| -------------------- | ----------------- | ---------------------------------------------------------------------- |
| **Frontal**          | 4,00–5,00         | Determinado pelo município; pode ser reduzido em ZEISs e ZEIS-3        |
| **Lateral esquerdo** | 1,50              | Sem abertura: pode ser 0 em alguns municípios para construção geminada |
| **Lateral direito**  | 1,50              | Idem                                                                   |
| **Fundos**           | 1,50–3,00         | Normalmente 1,50 m; aumenta com o gabarito (altura)                    |

### 17.2 Regra de Abertura em Divisa

- Janelas, portas e aberturas em geral não podem ser instaladas em paredes a menos de **1,50 m** da divisa do vizinho (Código Civil art. 1.301).
- Paredes cegas (sem abertura) podem ser construídas diretamente na divisa em muitos municípios, mediante licença.
- O algoritmo deve bloquear a colocação de janelas em qualquer parede que esteja a menos de 1,50 m da divisa.

### 17.3 Taxa de Ocupação e Coeficiente de Aproveitamento

| Indicador                              | Definição                                     | Valor típico (zona residencial)          |
| -------------------------------------- | --------------------------------------------- | ---------------------------------------- |
| **Taxa de Ocupação (TO)**              | Área de projeção horizontal / área do terreno | 50–70%                                   |
| **Coeficiente de Aproveitamento (CA)** | Área construída total / área do terreno       | 1,0–2,0 (1 pavimento) / 2,0–4,0 (2 pav.) |
| **Permeabilidade mínima**              | Área permeável / área do terreno              | 15–30%                                   |

> O algoritmo deve calcular a TO resultante e emitir alerta se exceder o valor configurado pelo usuário ou o padrão de 60%.

### 17.4 Área Útil vs. Área Construída vs. Área Total

- **Área útil:** soma das áreas internas dos cômodos (entre faces internas das paredes). É o que o morador usa.
- **Área construída:** área útil + espessura de paredes + varandas cobertas + garagem coberta.
- **Área total do projeto:** área construída + áreas descobertas (terraços abertos, áreas de uso externo).
- O algoritmo deve apresentar claramente qual área está sendo computada nos relatórios.

---

## 18. Áreas de Lazer — Varanda, Terraço e Quintal

### 18.1 Varanda

| Tipo                          | Profundidade mínima (m) | Observação                       |
| ----------------------------- | ----------------------- | -------------------------------- |
| Varanda de serviço            | 1,00                    | Apenas para circulação e plantas |
| Varanda de uso funcional      | 1,50                    | Cadeira + espaço de passagem     |
| Varanda social                | 2,00                    | Mesa + 4 cadeiras + circulação   |
| Varanda gourmet/churrasqueira | 3,00                    | Equipamentos + mesa + circulação |

- **Orientação ideal:** Norte ou Leste, para uso no inverno e manhã.
- Varanda voltada para Oeste: calor intenso à tarde — coberta obrigatória com beiral generoso.
- Conexão direta com sala de estar é a configuração padrão. Em casas com sala de jantar separada, varanda conectada à sala de jantar é solução elegante.

### 18.2 Terraço

- Terraço descoberto sobre laje requer impermeabilização adequada e caimento mínimo de **1,5%** para escoamento.
- Terraço sobre área habitável: verificar sobrecarga estrutural de **2,0 kN/m²** para uso social.
- Acesso: por escada interna ou porta no nível superior. Nunca como rota de circulação principal.

### 18.3 Quintal e Área Externa

- Quintal posterior: largura mínima útil de **3,0 m** para uso de jardim ou lazer.
- Área de churrasqueira externa: posicionar no lado oposto ao vento dominante em relação ao interior da casa (fumaça não deve entrar pelas janelas).
- Área de serviço externa (tanque): protegida de chuva por cobertura mínima.

---

## 19. Checklist de Validação Algorítmica

Este checklist define os **pontos de validação obrigatórios** que o algoritmo deve executar antes de entregar uma planta gerada. Cada item deve resultar em `PASS` (aprovado), `WARN` (alerta não bloqueante) ou `FAIL` (bloqueante, planta inválida).

### 19.1 Conectividade e Circulação

| #   | Verificação                                                                                            | Resultado se falhar |
| --- | ------------------------------------------------------------------------------------------------------ | ------------------- |
| C1  | Todos os cômodos habitáveis têm ao menos 1 porta conectada ao sistema de circulação                    | FAIL                |
| C2  | Nenhum cômodo íntimo (dormitório, banheiro, suíte) é usado como corredor de passagem para outro cômodo | FAIL                |
| C3  | Existe ao menos um caminho entre qualquer par de cômodos dentro da edificação (grafo conectado)        | FAIL                |
| C4  | O número de saltos (portas) do hall principal ao cômodo mais afastado é ≤ 3                            | WARN                |
| C5  | Largura de todos os corredores ≥ 0,90 m                                                                | FAIL                |
| C6  | Nenhuma porta abre para um corredor reduzindo sua largura abaixo de 0,90 m                             | WARN                |

### 19.2 Dimensionamento de Cômodos

| #   | Verificação                                                           | Resultado se falhar |
| --- | --------------------------------------------------------------------- | ------------------- |
| D1  | Área de cada cômodo ≥ área mínima da tabela 7.1                       | FAIL                |
| D2  | Dimensão mínima de frente de cada cômodo ≥ valor da tabela 7.1        | FAIL                |
| D3  | Razão L:C de cada cômodo dentro dos limites da tabela 8.1             | WARN                |
| D4  | Dormitório comporta cama + circulação de 0,60 m em 3 lados            | WARN                |
| D5  | Sala de estar comporta sofá + mesa + TV com 2,0 m de distância mínima | WARN                |
| D6  | Banheiro comporta bacia + pia + box com espaços de uso da tabela 12.1 | FAIL                |

### 19.3 Portas

| #   | Verificação                                                                             | Resultado se falhar |
| --- | --------------------------------------------------------------------------------------- | ------------------- |
| P1  | Largura de todas as portas ≥ mínimos da tabela 7.2                                      | FAIL                |
| P2  | Nenhuma folha de porta colide com outra ao abrir (regra dos 90°)                        | WARN                |
| P3  | Folga de circulação de 0,60 m após abertura de cada porta                               | WARN                |
| P4  | Porta de banheiro abre para fora do banheiro (ou para dentro com espaço livre ≥ 0,60 m) | WARN                |
| P5  | Porta posicionada a ≥ 0,10 m das quinas da parede                                       | FAIL                |
| P6  | Suíte tem porta direta e exclusiva para seu banheiro                                    | FAIL                |

### 19.4 Janelas

| #   | Verificação                                                        | Resultado se falhar |
| --- | ------------------------------------------------------------------ | ------------------- |
| J1  | Todo cômodo habitável tem ao menos 1 janela para exterior          | FAIL                |
| J2  | Área total de janelas ≥ 1/8 da área do piso do cômodo              | FAIL                |
| J3  | Nenhuma janela posicionada na parede de cabeceira prevista da cama | WARN                |
| J4  | Nenhuma janela bloqueia armário embutido previsto                  | WARN                |
| J5  | Janela de banheiro com peitoril ≥ 1,50 m                           | WARN                |
| J6  | Nenhuma janela a menos de 1,50 m de divisa com vizinho             | FAIL                |

### 19.5 Zonas e Adjacências

| #   | Verificação                                                                                    | Resultado se falhar |
| --- | ---------------------------------------------------------------------------------------------- | ------------------- |
| Z1  | Zona íntima acessível apenas por hall/corredor (não pela zona social diretamente)              | WARN                |
| Z2  | Banheiro social acessível pelo corredor, não por dentro de dormitório                          | FAIL                |
| Z3  | Cozinha tem acesso (direto ou por 1 porta) à área de serviço                                   | WARN                |
| Z4  | Garagem não tem acesso direto a dormitório ou banheiro (sem corredor intermediário)            | WARN                |
| Z5  | Cômodos úmidos (cozinha, banheiro, lavanderia) estão na direção de saída dos ventos dominantes | WARN                |

### 19.6 Normas e Implantação

| #   | Verificação                                                 | Resultado se falhar |
| --- | ----------------------------------------------------------- | ------------------- |
| N1  | Todos os recuos (frente, fundo, laterais) respeitados       | FAIL                |
| N2  | Taxa de Ocupação ≤ limite configurado (padrão 60%)          | WARN                |
| N3  | Área total construída ≤ CA × área do terreno                | WARN                |
| N4  | Cozinha tem janela para exterior                            | FAIL                |
| N5  | Lavanderia/área de serviço tem janela ou porta externa      | WARN                |
| N6  | Pé-direito mínimo respeitado por tipo de cômodo (seção 7.1) | FAIL                |

### 19.7 Conforto Ambiental

| #   | Verificação                                                                                  | Resultado se falhar |
| --- | -------------------------------------------------------------------------------------------- | ------------------- |
| A1  | Dormitório principal não está na fachada Oeste sem proteção solar indicada                   | WARN                |
| A2  | Ao menos um cômodo de permanência prolongada tem ventilação cruzada (aberturas em 2 paredes) | WARN                |
| A3  | Nenhum cômodo habitável está completamente cercado por outros cômodos (sem parede externa)   | WARN                |

---

## Apêndice A — Tabela de Adjacências Recomendadas

Pontuação de afinidade para guiar o algoritmo de posicionamento (−5 = evitar; +10 = altamente desejável):

| Par de cômodos                       | Score | Justificativa                             |
| ------------------------------------ | ----- | ----------------------------------------- |
| Cozinha ↔ Sala de jantar             | +10   | Fluxo de serviço direto                   |
| Suíte ↔ Banheiro de suíte            | +10   | Acesso privativo obrigatório              |
| Cozinha ↔ Área de serviço            | +10   | Instalações hidráulicas compartilhadas    |
| Sala de jantar ↔ Sala de estar       | +9    | Espaço social integrado                   |
| Sala de estar ↔ Varanda              | +8    | Extensão do espaço social                 |
| Dormitório ↔ Banheiro social         | +8    | Proximidade funcional noturna             |
| Sala de estar ↔ Cozinha              | +7    | Integração open plan                      |
| Cozinha ↔ Lavanderia                 | +7    | Instalações compartilhadas                |
| Garagem ↔ Área de serviço            | +6    | Entrada de mantimentos, acesso secundário |
| Escritório ↔ Sala de estar           | +5    | Zona social compatível                    |
| Dormitório ↔ Dormitório              | +3    | Pode compartilhar parece para acústica    |
| Lavanderia ↔ Dormitório              | −4    | Ruído e umidade incompatíveis             |
| Cozinha ↔ Dormitório                 | −4    | Odores e ruído incompatíveis              |
| Garagem ↔ Dormitório                 | −5    | Ruído, gases e vibração                   |
| Banheiro de suíte ↔ Corredor externo | −5    | Viola privacidade da suíte                |

---

## Apêndice B — Glossário de Termos

| Termo                                  | Definição                                                                                        |
| -------------------------------------- | ------------------------------------------------------------------------------------------------ |
| **Área útil**                          | Área interna do cômodo medida entre faces internas das paredes                                   |
| **Área construída**                    | Área útil + espessura de paredes + varandas cobertas                                             |
| **Taxa de Ocupação (TO)**              | Percentual da área do terreno coberta pela projeção da edificação                                |
| **Coeficiente de Aproveitamento (CA)** | Relação entre área total construída e área do terreno                                            |
| **Pé-direito**                         | Altura livre entre o piso acabado e o teto (ou laje)                                             |
| **Recuo**                              | Distância mínima obrigatória entre a edificação e a divisa do terreno                            |
| **Shaft**                              | Coluna técnica vertical para passagem de tubulações (esgoto, elétrica, telefonia)                |
| **Ventilação cruzada**                 | Circulação de ar natural entre aberturas em paredes opostas ou perpendiculares                   |
| **Back-to-back**                       | Configuração em que dois cômodos úmidos compartilham a mesma parede hidráulica                   |
| **BSP (Binary Space Partitioning)**    | Algoritmo de subdivisão recursiva de espaço para geração de layouts                              |
| **Triângulo de trabalho**              | Relação funcional entre pia, fogão e geladeira na cozinha                                        |
| **Hall**                               | Ambiente de distribuição e circulação sem função habitacional primária                           |
| **Suíte**                              | Dormitório com banheiro privativo de acesso exclusivo                                            |
| **Peitoril**                           | Altura do piso até a base da abertura da janela                                                  |
| **Verga**                              | Elemento construtivo acima de uma abertura (porta ou janela); também: altura do topo da abertura |

---

_Este documento foi elaborado com base nas melhores práticas arquitetônicas residenciais brasileiras e nas normas técnicas vigentes (ABNT NBR 15575:2013, NBR 9050:2020, NBR 6118:2014) e serve como referência primária para a implementação e validação do algoritmo de geração de plantas baixas do sistema MakeBuild._
