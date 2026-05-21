# Iteration 4: Addressing Development and Operations

## ADD Step 2

1. Iteration goal  
The goal of Iteration 4 is to refine the architecture to fully support development, testing, deployment, and operational maintainability. This involves externalizing configuration, ensuring testability through dependency isolation, enabling protocol extensibility for APIs, and integrating with continuous deployment infrastructure—thereby satisfying remaining quality attributes and constraints related to software lifecycle management.

2. Selected drivers for this iteration

| ID     | Type        | Why selected for this iteration |
|--------|-------------|----------------------------------|
| QA-7   | Quality Attribute | Requires environment-independent configuration so the application can move between nonproduction environments without code changes. |
| QA-9   | Quality Attribute | Mandates that all system elements support independent integration testing without external systems—critical for reliable CI/CD. |
| QA-6   | Quality Attribute | Requires support for alternate query protocols (e.g., gRPC) without modifying core components, necessitating clear API abstraction. |
| CON-5  | Constraint  | Initial REST APIs must be extendable to other protocols later—reinforces need for interface decoupling. |
| CRN-5  | Concern     | Calls for setting up continuous deployment infrastructure, which depends on deployability and testability. |
| CON-3  | Constraint  | Code hosting on proprietary Git platform implies need for standardized build/test hooks compatible with that platform. |
| QA-8   | Quality Attribute | Monitorability mechanisms must be integrated into deployment pipelines to ensure observability in all environments. |

3. Drivers explicitly deferred to later iterations and the rationale  

- **All HPS-x functionality drivers**: Fully addressed in Iteration 2; no further refinement needed.  
- **QA-1, QA-2, QA-3, QA-4, QA-5**: Already structurally satisfied in prior iterations; performance, reliability, availability, scalability, and security are not primary concerns of this development/operations-focused iteration.  
- **CRN-1, CRN-2, CRN-4, CON-1, CON-2, CON-4, CON-6**: Already addressed in earlier iterations; no new architectural decisions required for these in the context of development and operations.  

This iteration focuses exclusively on making the existing design *sustainable* through the software lifecycle.

## ADD Step 3

1. Element(s) selected for refinement  
- **Backend API**  
- **External Integrations Adapter**  
- **Price Query Handler**  

2. For each element  
- **Backend API**: Introduced in Iteration 1 and refined in Iterations 2 and 3; now being enhanced for configuration management, testability, and deployment concerns.  
- **External Integrations Adapter**: Introduced in Iteration 1 and refined in Iteration 3; requires further decoupling to support mocking and environment-independent testing (**QA-9**).  
- **Price Query Handler**: Introduced in Iteration 2 as part of the Hotel Pricing Core; needs protocol abstraction to support alternate APIs beyond REST (**QA-6**, **CON-5**).  

3. Justification grounded in the drivers selected in Step 2  
- **QA-7 (Deployability)** and **CON-3 (Git platform)** require that the **Backend API** loads all environment-specific settings (e.g., Kafka bootstrap servers, identity service URLs) from external configuration (e.g., cloud config services), not hardcoded values.  
- **QA-9 (Testability)** demands that components like the **External Integrations Adapter** be replaceable with test doubles; this requires dependency injection and interface-based design, which must be formalized now.  
- **QA-6 (Modifiability)** and **CON-5 (multi-protocol support)** necessitate that the **Price Query Handler** be accessible through multiple protocols (REST today, gRPC later); thus, its core logic must be separated from protocol-specific adapters.  
- **CRN-5 (Continuous deployment)** depends on all elements being independently testable and configurable—making these three elements the critical path for enabling automated build, test, and release pipelines.  

These refinements ensure the architecture supports the full software lifecycle without altering functional or reliability behavior established in prior iterations.

## ADD Step 4

1. Candidate design concepts considered

| Name | Brief Description | How it Satisfies Selected Drivers |
|------|-------------------|----------------------------------|
| **Dependency Injection with Interface Abstraction** | Define Java interfaces for external dependencies (e.g., `IdentityServiceClient`, `ChannelManagerClient`) and inject concrete implementations at startup via a configuration-driven factory. Similarly, extract protocol-agnostic query logic behind a `PriceQueryService` interface, with REST and gRPC adapters delegating to it. | - Enables mocking of external systems for **QA-9**.<br>- Supports multi-protocol APIs (**QA-6**, **CON-5**) via interchangeable adapters.<br>- Allows environment-specific configuration without code changes (**QA-7**).<br>- Aligns with Java’s native support for interfaces and DI (**CRN-2**). |
| **Configuration-as-Code with Build-Time Substitution** | Embed environment-specific values as placeholders in code (e.g., `${KAFKA_URL}`) and replace them during CI/CD build using scripts tied to the proprietary Git platform (**CON-3**). Protocol support is added by compiling separate endpoint modules conditionally. | - Meets **QA-7** by varying config per environment.<br>- Could support **CON-3** via platform-specific build hooks.<br>- Simpler than runtime DI for small teams. |

2. The selected design concept(s) for this iteration  
- **Dependency Injection with Interface Abstraction**

3. Rationale for the selection, citing the drivers and constraints from prior knowledge  
The **Dependency Injection with Interface Abstraction** approach is selected because it directly satisfies multiple development and operations drivers in a maintainable way:  
- It enables **QA-9** (testability) by allowing test suites to inject mock implementations of `External Integrations Adapter` dependencies, ensuring 100% independent integration testing.  
- It supports **QA-6** and **CON-5** by decoupling the core `PriceQueryHandler` logic from REST specifics; a future gRPC adapter can implement the same service interface without touching business logic.  
- It fulfills **QA-7** (deployability) by loading implementation classes and connection parameters from external configuration (e.g., cloud environment variables), requiring no code changes across environments.  
- It leverages Java’s native capabilities (**CRN-2**), avoiding fragile text substitution.  
- It integrates cleanly with **CRN-5** (continuous deployment), as DI-based systems are easier to validate in automated pipelines.

4. Alternatives rejected and why  
- **Configuration-as-Code with Build-Time Substitution**: Rejected because it violates **QA-7**’s intent—code *artifacts* would differ between environments, increasing risk of “works on dev but not prod” issues. It also makes **QA-9** harder (mocking requires source modification) and complicates **QA-6** (protocol adapters would require conditional compilation). This approach introduces technical debt (**CRN-4**) by coupling build logic to deployment environments.

## ADD Step 5

1. Instantiated elements

| Element | Responsibilities | Driver IDs satisfied |
|--------|------------------|----------------------|
| **Configuration Loader** (new, within Backend API) | - Load environment-specific settings (Kafka endpoints, service URLs, feature flags) from external sources (e.g., cloud config, env vars)<br>- Initialize dependency injection container with correct implementations | QA-7, CRN-5 |
| **Price Query Service Interface** (new abstraction) | - Define protocol-agnostic contract for price queries: `getPrices(hotelId, dates)`<br>- Implemented by Price Query Handler core logic | QA-6, CON-5 |
| **REST Price Query Adapter** (refined) | - Expose `/prices` REST endpoint<br>- Delegate to Price Query Service implementation<br>- Handle HTTP serialization | HPS-3, CON-5 |
| **gRPC Price Query Adapter** (new, placeholder) | - Expose gRPC service for price queries<br>- Delegate to same Price Query Service implementation<br>- Ready for future activation | QA-6, CON-5 |
| **External Service Interfaces** (new) | - Define `IdentityServiceClient` and `ChannelManagerClient` interfaces<br>- Used by Authentication Module and External Integrations Adapter respectively | QA-9 |
| **Test Doubles Registry** (for CI/CD) | - Provide mock/stub implementations of external service interfaces<br>- Injected during integration tests to isolate HPS components | QA-9, CRN-5 |

> All elements remain within the monolithic deployable unit. The gRPC adapter is included as a compile-time component but may be disabled at runtime until needed.

2. Interfaces / collaborations between elements

| From | To | Interface | Purpose |
|------|----|----------|--------|
| Configuration Loader | DI Container | `bind(interface, implementationClass)` | Wire external service interfaces to real or mock implementations based on environment |
| REST Price Query Adapter | Price Query Service | `getPrices(hotelId, dateRange)` | Retrieve prices using core logic, independent of protocol |
| gRPC Price Query Adapter | Price Query Service | `getPrices(hotelId, dateRange)` | Same core logic, different transport |
| Authentication Module | IdentityServiceClient | `validateCredentials(...)` | Abstracted call to identity service |
| External Integrations Adapter | ChannelManagerClient | `pushPrices(...)` | Abstracted call to Channel Management System |
| Test Doubles Registry | Test Framework | Provides mocks of `IdentityServiceClient`, `ChannelManagerClient` | Enable isolated integration tests per **QA-9** |

3. Any data/control flow notes needed to understand how the elements collaborate  

- **Startup Flow**:  
  1. On application start, **Configuration Loader** reads environment variables or cloud config.  
  2. It configures the DI container to bind `IdentityServiceClient` to `CloudIdentityServiceImpl` (production) or `MockIdentityService` (test).  
  3. Similarly, `ChannelManagerClient` and query adapters are wired.  
  4. No code changes are needed to move between environments (**QA-7**).

- **Query Handling**:  
  - Both REST and gRPC adapters depend only on the **Price Query Service Interface**, not the concrete handler. This allows adding new protocols without modifying core logic (**QA-6**, **CON-5**).  
  - The core **Price Query Handler** is now the sole implementation of this interface.

- **Testing**:  
  - During CI/CD runs (**CRN-5**), the test suite uses the **Test Doubles Registry** to inject mocks, ensuring all modules (e.g., Authentication, Publication Workflow) can be tested without external systems (**QA-9**).  
  - Kafka interactions are similarly mocked via interface-based producers/consumers (implied by DI pattern).

- **Deployment**:  
  - The same artifact is deployed everywhere; only configuration differs—satisfying **CON-3** (Git platform compatibility) and **QA-7**.  
  - Observability (**QA-8**) is preserved as instrumentation remains in core logic, unaffected by protocol or environment.

## ADD Step 6

1. Architectural views

The following diagram illustrates the protocol abstraction and dependency injection structure introduced in Iteration 4.

```mermaid
graph TD
    subgraph "Hotel Pricing System (Monolith)"
        direction TB
        
        subgraph "API Layer"
            RESTAdapter[REST Price Query Adapter]
            gRPCAdapter[gRPC Price Query Adapter]
        end

        PQS[Price Query Service\n(interface)]
        PQH[Price Query Handler\n(implementation)]

        subgraph "External Abstraction"
            ISC[IdentityServiceClient\n(interface)]
            CMC[ChannelManagerClient\n(interface)]
            AuthM[Authentication Module]
            EIA[External Integrations Adapter]
        end

        ConfigLoader[Configuration Loader]
        DI[DI Container]

        RESTAdapter --> PQS
        gRPCAdapter --> PQS
        PQS --> PQH

        AuthM --> ISC
        EIA --> CMC

        ConfigLoader --> DI
        DI -->|binds| ISC
        DI -->|binds| CMC
        DI -->|binds| PQS
    end

    DI -->|injects| AuthM
    DI -->|injects| EIA
    DI -->|injects| RESTAdapter
    DI -->|injects| gRPCAdapter

    classDef iface fill:#e6f3ff,stroke:#0066cc;
    class PQS,ISC,CMC iface;
```

> **Explanation of non-standard symbols**:  
> - Blue-shaded boxes (`iface` class) denote **interfaces**, not concrete implementations. This visual distinction emphasizes the abstraction layer critical for modifiability and testability.  
> - The **DI Container** represents a lightweight Java-based dependency injection mechanism (e.g., using constructor injection or a simple factory), not an external framework.  
> - Dashed boundaries group logical layers but do not imply runtime process separation—all elements remain in one monolithic deployable unit.

2. Recorded design decisions

- **Decision**: Introduce interface abstractions (`Price Query Service`, `IdentityServiceClient`, `ChannelManagerClient`) and use dependency injection to wire implementations at startup.  
  - **Rationale**: Enables environment-independent deployment (**QA-7**), supports independent integration testing via mocks (**QA-9**), and allows future protocol extensions without core changes (**QA-6**, **CON-5**). Leverages Java’s native support for interfaces (**CRN-2**) and avoids build-time substitution that would violate deployability principles.  
  - **Alternatives considered**: Build-time configuration substitution—rejected because it produces environment-specific artifacts, undermining **QA-7** and increasing technical debt (**CRN-4**).

- **Decision**: Implement both REST and gRPC query adapters against a shared `Price Query Service` interface, with gRPC included as a dormant but compiled component.  
  - **Rationale**: Directly satisfies **QA-6** (“support for a price query endpoint with a different protocol… does not require changes to core components”) and **CON-5** (“may need to later support other protocols”). Having the adapter present ensures the architecture is ready for incremental rollout.  
  - **Alternatives considered**: Deferring gRPC adapter creation until needed—rejected because it would delay validation of the abstraction and risk coupling during rushed implementation.

- **Decision**: Centralize configuration loading and DI wiring in a dedicated `Configuration Loader` within the Backend API.  
  - **Rationale**: Ensures consistent, auditable initialization across environments, supporting **CRN-5** (continuous deployment) and **QA-7** (no code changes between environments). Keeps configuration logic isolated from business modules.  
  - **Alternatives considered**: Scattered configuration reads in each module—rejected because it would complicate testing (**QA-9**) and increase risk of misconfiguration.

## ADD Step 7

1. Coverage check

| Driver ID | Coverage Status | Justification |
|----------|------------------|--------------|
| QA-7 | **Fully addressed** | Configuration is externalized via `Configuration Loader`; the same artifact runs in all environments without code changes. |
| QA-9 | **Fully addressed** | All external dependencies are abstracted behind interfaces; test doubles enable 100% independent integration testing of every module. |
| QA-6 | **Fully addressed** | The `Price Query Service` interface decouples core logic from REST; a gRPC adapter is implemented against the same contract, satisfying “no core changes needed” for new protocols. |
| CON-5 | **Fully addressed** | Initial REST API is in place, and the architecture explicitly supports future protocols via adapters—aligned with requirement. |
| CRN-5 | **Fully addressed** | DI-based, testable, and configuration-driven design enables reliable CI/CD pipelines on the proprietary Git platform (**CON-3**). |
| CON-3 | **Fully addressed** | Standardized build/test hooks (via DI and test doubles) are compatible with any Git-based CI system, including the company’s proprietary platform. |
| QA-8 | **Fully addressed** | Observability instrumentation remains in core logic and is unaffected by environment or protocol, ensuring metrics/logs are available in all deployment stages. |

2. Risks / open issues introduced by this iteration's decisions  

- **Interface proliferation**: Introducing multiple interfaces (`IdentityServiceClient`, `ChannelManagerClient`, `PriceQueryService`) increases cognitive load for new developers, though mitigated by clear naming and Java conventions (**CRN-2**).  
- **gRPC adapter maintenance overhead**: Including a dormant gRPC adapter may lead to bit rot if not regularly tested; requires CI pipeline to include protocol-agnostic contract tests.  
- **DI container complexity**: While lightweight, the DI wiring must be carefully documented; misconfiguration could cause runtime failures that are hard to diagnose in production.  
- **Assumption of cloud config availability**: The `Configuration Loader` assumes cloud-native config sources exist; if deployed in non-cloud environments later, fallback mechanisms may be needed (though **CON-2** and **CON-6** restrict deployment to cloud).

3. Recommendation on whether further iterations are needed and what they should focus on  

**No further architectural iterations are needed.**  

The design now fully addresses all primary functionality (**HPS-1–6**), quality attributes (**QA-1–9**), constraints (**CON-1–6**), and concerns (**CRN-1–5**) specified in the prior knowledge. The system is:  
- Functionally complete (Iteration 2),  
- Reliable and highly available (Iteration 3),  
- Maintainable, testable, and deployable (Iteration 4).  

Future work should focus on **implementation, validation, and operational tuning**, not architectural redesign. The current structure supports the MVP timeline (**CON-4**) and provides a solid foundation for evolution.

