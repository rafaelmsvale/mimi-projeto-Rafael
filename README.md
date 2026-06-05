# LogiTrack — Mini Projeto Arquiteto Decisor

Sistema de otimização dinâmica de rotas para operações de entrega, evoluído para uma arquitetura **Cloud Native**, com containers, microsserviços moderados, mensageria, cache, resiliência e decisões arquiteturais documentadas por ADRs.

| Campo | Informação |
|---|---|
| Aluno | Rafael Marcelo Sousa Vale |
| Matrícula | 2320459 |
| Disciplina | Arquitetura de Software |
| Professor | Prof. Carlos Gomes |
| Entrega | Fase 3 — Cloud, Microsserviços e ADRs |
| Estado documentado | Arquitetura da Fase 4 |
| Repositório base | https://github.com/rafaelmarcelosousavale-ctrl/diagrams |

---

## 1. Visão executiva do sistema

O **LogiTrack** resolve um problema comum em operações logísticas: rotas planejadas de forma estática não acompanham a realidade do dia operacional. Durante as entregas, podem ocorrer trânsito intenso, atraso de motorista, mudança de endereço, cancelamento, falha em provedor externo ou alteração de prioridade de entrega.

Sem uma arquitetura adequada, esses eventos geram atraso, aumento de custo, baixa previsibilidade e retrabalho manual para o operador logístico. A proposta do LogiTrack é transformar esse processo em uma operação **monitorada, escalável e resiliente**, capaz de receber eventos em tempo real, recalcular rotas e manter a operação funcionando mesmo em cenário de falha parcial.

Na **Fase 4**, o projeto evolui de uma arquitetura conceitual para um dossiê arquitetural completo em nuvem. A solução passa a considerar:

- implantação em **PaaS com containers gerenciados**;
- separação em containers e microsserviços moderados;
- comunicação síncrona por REST e assíncrona por mensageria;
- cache Redis para reduzir latência e apoiar modo degradado;
- Circuit Breaker, fallback e timeout para proteger chamadas externas;
- banco PostgreSQL gerenciado para dados transacionais;
- observabilidade com logs, métricas, tracing e alertas.

---

## 2. Problema de negócio

| Dor operacional | Impacto no negócio | Resposta arquitetural |
|---|---|---|
| Rotas ficam desatualizadas durante o dia | Atrasos e quebra de SLA | Route Engine independente |
| Picos de eventos GPS | Sobrecarga na API | Mensageria e workers assíncronos |
| Falha em API de mapas | Recálculo indisponível | Circuit Breaker + fallback + cache |
| Crescimento de frota e entregas | Perda de desempenho | Escala horizontal por containers |
| Operador sem visibilidade | Decisão lenta | API central + observabilidade |

---

## 3. Requisitos não funcionais priorizados

| ID | Atributo | Meta arquitetural | Decisão relacionada |
|---|---|---|---|
| RNF01 | Desempenho | Recalcular rotas em até 3 segundos em fluxo normal | Route Engine isolado + Redis |
| RNF02 | Escalabilidade | Suportar crescimento gradual de veículos, entregas e regiões | PaaS + containers + escala horizontal |
| RNF03 | Confiabilidade | Preservar dados críticos de entregas, rotas e eventos | PostgreSQL gerenciado + transações |
| RNF04 | Resiliência | Continuar operando diante de falhas parciais | Circuit Breaker + fallback + cache |
| RNF05 | Usabilidade | Oferecer respostas rápidas para operador e motorista | REST para fluxos interativos |
| RNF06 | Manutenibilidade | Evitar acoplamento do domínio com infraestrutura | Clean Architecture + Ports and Adapters |
| RNF07 | Observabilidade | Permitir diagnóstico de falhas e gargalos | Logs, métricas, tracing e SLOs |

---

## 4. Links dos documentos obrigatórios

| Documento | Link |
|---|---|
| ADR 0001 — Estratégia de Nuvem e Escalabilidade | [docs/adrs/0001-estrategia-nuvem.pdf](docs/adrs/0001-estrategia-nuvem.pdf) |
| ADR 0002 — Padrão de Resiliência | [docs/adrs/0002-padrao-resiliencia.pdf](docs/adrs/0002-padrao-resiliencia.pdf) |
| ADR 0003 — Modelo de Comunicação | [docs/adrs/0003-modelo-comunicacao.pdf](docs/adrs/0003-modelo-comunicacao.pdf) |
| SAD — Software Architecture Document | [docs/sad/sad-fase3.pdf](docs/sad/sad-fase3.pdf) |
| Diagramas complementares | [docs/diagrams](docs/diagrams) |
| Gold Plating | [gold-plating](gold-plating) |

---

## 5. Diagrama C4 de Containers em Mermaid

```mermaid
flowchart LR
    operador[Operador Logístico]
    motorista[Motorista]
    cliente[Cliente Corporativo]

    subgraph cloud[Ambiente Cloud - LogiTrack]
        web[Web App\nReact / TypeScript]
        gateway[API Gateway\nAuth + Rate Limit + Roteamento]
        api[API Backend\nFastAPI / REST]
        route[Route Engine\nServiço de Domínio]
        adapter[Map Provider Adapter\nCircuit Breaker + Fallback]
        worker[Event Worker\nProcessamento Assíncrono]
        broker[(Message Broker\nRabbitMQ / AMQP)]
        cache[(Route Cache\nRedis)]
        db[(Banco de Dados\nPostgreSQL)]
        obs[Observabilidade\nLogs + Métricas + Tracing]
    end

    maps[Google Maps API]
    osm[OpenStreetMap API]
    erp[ERP / Pedidos]
    notif[SMS / Push Provider]
    gps[Dispositivos GPS / IoT]

    operador -->|HTTPS| web
    motorista -->|HTTPS| web
    web -->|HTTPS| gateway
    gateway -->|REST interno| api
    api -->|HTTP interno| route
    route -->|porta IMapProvider| adapter
    adapter -->|provedor primário| maps
    adapter -->|fallback| osm
    adapter -->|leitura/escrita| cache
    api -->|SQL| db
    route -->|SQL| db
    gps -->|eventos GPS| broker
    broker -->|AMQP| worker
    worker -->|atualiza rota/status| api
    api -->|valida despacho| erp
    api -->|envia alertas| notif
    notif -->|notificação| cliente
    notif -->|notificação| motorista
    api --> obs
    route --> obs
    adapter --> obs
    worker --> obs
```

### Leitura do diagrama

O usuário acessa o sistema pelo Web App. As chamadas entram pelo **API Gateway**, que centraliza autenticação, rate limit, roteamento e proteção da borda. A **API Backend** coordena os casos de uso e chama o **Route Engine** para cálculo e recálculo de rotas.

O Route Engine não conhece detalhes de infraestrutura. Ele depende de uma porta de integração com mapas. A implementação concreta fica no **Map Provider Adapter**, que decide entre provedor primário, provedor secundário ou cache. Eventos de GPS entram pelo **Message Broker** e são processados por workers, evitando que picos de telemetria prejudiquem a API principal.

---

## 6. Decisões arquiteturais principais

| Decisão | Resumo | Justificativa |
|---|---|---|
| PaaS com containers gerenciados | Implantar API, Route Engine e Workers em containers escaláveis | Equilibra simplicidade operacional, custo e escalabilidade |
| Escalabilidade horizontal | Aumentar réplicas dos serviços mais exigidos | Melhor que escalar uma VM inteira |
| Circuit Breaker | Interromper chamadas a provedores instáveis | Evita falha em cascata e latência excessiva |
| Fallback de mapas | Usar OpenStreetMap ou cache quando o provedor principal falhar | Mantém operação em modo degradado |
| Comunicação híbrida | REST para fluxos imediatos e mensageria para eventos | Equilibra resposta rápida e absorção de picos |
| Clean Architecture | Domínio isolado de banco, mapas, fila e frameworks | Aumenta testabilidade e manutenibilidade |

---

## 7. Estratégia de nuvem

A decisão adotada foi usar **PaaS com containers gerenciados**, evitando uma implantação totalmente manual em IaaS e também evitando Kubernetes completo na fase atual. A equipe mantém portabilidade por meio de Docker, mas não assume a complexidade operacional de administrar cluster, nós, upgrades e service mesh.

| Componente | Serviço sugerido | Motivo |
|---|---|---|
| Web App | Static Web App / App Service | Deploy simples e baixo custo |
| API Backend | Cloud Run / App Runner / Container Apps | Escala horizontal automática |
| Route Engine | Container gerenciado separado | Escala independente do backend |
| Event Worker | Container gerenciado | Consome fila sem bloquear a API |
| PostgreSQL | Banco gerenciado | Backup, disponibilidade e menor esforço operacional |
| Redis | Cache gerenciado | Baixa latência e apoio ao fallback |
| RabbitMQ ou compatível | Broker gerenciado | Desacoplamento e absorção de picos |
| Observabilidade | Cloud Monitoring / CloudWatch / App Insights | Diagnóstico e evidência operacional |

---

## 8. Protótipo executável

A pasta `/src` contém um protótipo simples em **FastAPI**, criado para demonstrar o fluxo arquitetural principal:

- endpoint de saúde;
- recálculo de rota;
- consulta de rota;
- recebimento de evento GPS;
- métrica simples de rotas, eventos e fallback;
- simulação de Circuit Breaker, fallback e cache.

O protótipo não é a implementação completa do produto, mas serve como evidência técnica da arquitetura proposta.

---

## 9. Como executar localmente

### 9.1 Pré-requisitos

Instale:

- Python 3.11 ou superior;
- Git;
- VS Code;
- Docker, caso queira executar com `docker-compose`.

### 9.2 Clonar o repositório

```bash
git clone https://github.com/rafaelmarcelosousavale-ctrl/diagrams.git
cd diagrams
```

### 9.3 Rodar com Python

No Windows PowerShell:

```bash
cd src
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

No Linux ou macOS:

```bash
cd src
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse:

```text
http://127.0.0.1:8000/docs
```

### 9.4 Rodar com Docker Compose

Na raiz do repositório:

```bash
docker compose up --build
```

A API ficará disponível em:

```text
http://127.0.0.1:8000/docs
```

---

## 10. Endpoints principais

| Método | Endpoint | Função |
|---|---|---|
| GET | `/health` | Verifica se a API está online |
| POST | `/routes/recalculate` | Simula recálculo de rota |
| GET | `/routes/{delivery_id}` | Consulta rota calculada |
| POST | `/events/gps` | Recebe evento GPS simulado |
| GET | `/metrics` | Exibe métricas simples do protótipo |

Exemplo para `POST /routes/recalculate`:

```json
{
  "delivery_id": "ENT-1001",
  "origin": "Centro de Distribuição",
  "destination": "Cliente Corporativo A",
  "priority": "alta"
}
```

---

## 11. Como executar os testes

Na raiz do projeto:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r src/requirements.txt
pytest
```

No Linux/macOS, troque a ativação do ambiente por:

```bash
source .venv/bin/activate
```

---

## 12. Organização do repositório

```text
Mini_Projeto_LogiTrack_Fase3
├── src
│   ├── app
│   │   ├── application
│   │   ├── domain
│   │   ├── infrastructure
│   │   └── main.py
│   ├── Dockerfile
│   ├── README.pdf
│   └── requirements.txt
├── tests
│   └── test_api.py
├── docs
│   ├── adrs
│   │   ├── 0001-estrategia-nuvem.pdf
│   │   ├── 0002-padrao-resiliencia.pdf
│   │   └── 0003-modelo-comunicacao.pdf
│   ├── diagrams
│   └── sad
│       └── sad-fase3.pdf
├── gold-plating
├── .github
│   └── workflows
│       └── quality-gate.yml
├── docker-compose.yml
├── pytest.ini
├── README.md
└── .gitignore
```

---

## 13. Checklist da entrega

| Exigência | Status |
|---|---|
| README.md na raiz | Concluído |
| Visão executiva do sistema | Concluído |
| Estado atual na Fase 4 | Concluído |
| C4 Containers em Mermaid direto no README | Concluído |
| Links funcionais para os três ADRs | Concluído |
| SAD em `/docs/sad/` | Concluído |
| Instruções para executar localmente | Concluído |
| ADR 0001 — Nuvem e Escalabilidade | Concluído |
| ADR 0002 — Resiliência | Concluído |
| ADR 0003 — Comunicação | Concluído |
| Pasta `/gold-plating/` com artefatos extras | Concluído |
| Código/protótipo em `/src/` | Concluído |
| Testes automatizados | Concluído |
| Workflow de qualidade no GitHub Actions | Concluído |

---

## 14. Parecer técnico final

A arquitetura proposta é adequada porque responde diretamente ao risco central do LogiTrack: operar em tempo quase real dependendo de eventos, serviços externos e decisões rápidas. O uso de containers gerenciados permite escalar sem aumentar complexidade de infraestrutura. O Circuit Breaker protege a operação contra falhas externas. A mensageria absorve picos de eventos GPS. O cache reduz latência e permite funcionamento degradado. O domínio isolado preserva manutenibilidade e evita que banco, filas ou provedores de mapas contaminem as regras de negócio.

Assim, o LogiTrack deixa de ser apenas uma proposta de sistema e passa a ter uma arquitetura documentada, justificável e alinhada aos atributos de qualidade esperados para um cenário real de logística inteligente.

---

## 15. Referências

- BROWN, Simon. *The C4 Model for Visualising Software Architecture*.
- FOWLER, Martin. *Patterns of Enterprise Application Architecture*. Addison-Wesley, 2002.
- MARTIN, Robert C. *Clean Architecture: A Craftsman's Guide to Software Structure and Design*. Prentice Hall, 2017.
- NEWMAN, Sam. *Building Microservices*. O'Reilly Media, 2021.
- NYGARD, Michael T. *Release It!: Design and Deploy Production-Ready Software*. Pragmatic Bookshelf, 2018.
- PRESSMAN, Roger S.; MAXIM, Bruce R. *Software Engineering: A Practitioner's Approach*. McGraw-Hill, 2021.
- RICHARDS, Mark; FORD, Neal. *Fundamentals of Software Architecture: An Engineering Approach*. O'Reilly Media, 2020.
