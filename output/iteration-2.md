# Iteration 2: Identifying Structures to Support Primary Functionality

## ADD Step 2

1. Iteration goal  
The goal of Iteration 2 is to refine the initial system structure by decomposing key internal elements—particularly the Hotel Pricing Core and Backend API—to explicitly support the primary functionality defined in the HPS use cases (HPS-1 through HPS-6). This involves allocating detailed responsibilities for user authentication, authorization, hotel/rate management, price calculation, simulation, and publication, while ensuring alignment with foundational quality attributes such as security, performance, and reliability.

2. Selected drivers for this iteration

| ID     | Type        | Why selected for this iteration |
|--------|-------------|----------------------------------|
| HPS-1  | Functionality | Defines login and scoped access; requires concrete authentication and authorization mechanisms in the Backend API. |
| HPS-2  | Functionality | Central use case involving price simulation, calculation, and publication; drives internal logic decomposition in Hotel Pricing Core and integration flow. |
| HPS-3  | Functionality | Specifies price querying; informs data retrieval patterns and caching considerations in the core. |
| HPS-4  | Functionality | Requires management of hotel metadata (taxes, room types); shapes data model and update logic in Hotel Pricing Core. |
| HPS-5  | Functionality | Defines rate business rules; directly determines the design of the pricing engine within Hotel Pricing Core. |
| HPS-6  | Functionality | Governs user permission changes; necessitates a permissions model and admin interface in Backend API. |
| QA-5   | Quality Attribute | Security via identity validation and role-based access must be implemented concretely to support HPS-1 and HPS-6. |
| QA-1   | Quality Attribute | Performance requirement (<100 ms price publication) constrains how price calculations and external pushes are orchestrated in HPS-2. |
| QA-2   | Quality Attribute | Reliability of price change delivery must be designed into the publication workflow for HPS-2. |

3. Drivers explicitly deferred to later iterations and the rationale  

- **QA-3 (Availability)** and **QA-4 (Scalability)**: These depend on deployment topology, load handling, and operational resilience, which require infrastructure decisions beyond functional decomposition (deferred to Iteration 3).  
- **QA-6 (Modifiability for alternate protocols)**, **QA-7 (Deployability)**, **QA-8 (Monitorability)**, **QA-9 (Testability)**: These are cross-cutting concerns that become actionable once functional components and their interfaces are stable (Iterations 3–4).  
- **CRN-5 (Continuous deployment)** and **CON-4 (Timeline)**: Already addressed structurally in Iteration 1; no further architectural refinement needed now.  
- **CON-6 (Cloud-native)** and **CRN-2 (Kafka)**: Kafka may be introduced if asynchronous reliability patterns are needed for QA-2, but only after functional flows are clear.

## ADD Step 3

1. Element(s) selected for refinement  
- **Backend API**  
- **Hotel Pricing Core**

2. For each element  
- **Backend API**: An element introduced in Iteration 1 (Step 5) as part of the Layered Monolith. It handles authentication, authorization, and REST endpoint orchestration.  
- **Hotel Pricing Core**: An element introduced in Iteration 1 (Step 5) responsible for business logic related to hotels, rates, prices, and calculations.

3. Justification grounded in the drivers selected in Step 2  
The selected drivers (HPS-1 through HPS-6, QA-1, QA-2, QA-5) all require detailed functional decomposition within these two elements:  
- **HPS-1** and **HPS-6** demand concrete user authentication and fine-grained permission enforcement, which must be implemented in the **Backend API** to satisfy **QA-5**.  
- **HPS-2**, **HPS-3**, **HPS-4**, and **HPS-5** center on price calculation, simulation, hotel/rate management, and query handling—responsibilities assigned to the **Hotel Pricing Core** in Iteration 1. Refining this element is essential to meet **QA-1** (performance of price publication) and **QA-2** (reliability of price changes).  
- Both elements collaborate closely during price change workflows (**HPS-2**), so their interfaces and internal structure must be co-designed to ensure correctness, latency, and error handling.  

No other elements (e.g., Web Frontend, External Integrations Adapter) require functional refinement at this stage, as their roles are primarily I/O and delegation, already sufficiently defined in Iteration 1.

## ADD Step 4

1. Candidate design concepts considered

| Name | Brief Description | How it Satisfies Selected Drivers |
|------|-------------------|----------------------------------|
| **Modular Monolith with Domain Layers** | Decompose the Backend API and Hotel Pricing Core into cohesive, package-level modules (e.g., `auth`, `hotel-management`, `pricing-engine`, `user-permissions`). Each module encapsulates data, logic, and interfaces for one functional area. Communication is via direct method calls within the same process. | - Enables clear separation of HPS-1 through HPS-6 concerns.<br>- Supports **QA-5** via dedicated auth/permissions modules.<br>- Allows performance optimization for **QA-1** (in-process price calculation).<br>- Facilitates reliability (**QA-2**) through centralized error handling.<br>- Aligns with **CRN-2** (Java) which supports strong modularity. |
| **Internal Event-Driven Workflow** | Within the monolith, use an in-process event bus (or observer pattern) to decouple price calculation, simulation, and publication. For example, after a base rate change, the pricing engine emits a “PriceCalculated” event consumed by a publisher component that pushes to the Channel Management System. | - Improves modifiability and testability of price workflows.<br>- Supports **QA-2** by enabling retry logic on publication failure.<br>- Prepares for future Kafka integration (**CRN-2**) by mimicking event semantics.<br>- Keeps simulation and finalization paths distinct (**HPS-2**). |

2. The selected design concept(s) for this iteration  
- **Modular Monolith with Domain Layers** as the primary structure  
- **Internal Event-Driven Workflow** selectively applied within the Hotel Pricing Core for price publication (HPS-2)

3. Rationale for the selection, citing the drivers and constraints from prior knowledge  
The hybrid approach satisfies both functional clarity and key quality attributes:  
- **Modular Monolith** provides a maintainable, understandable structure for all six HPS use cases, directly supporting rapid development toward the MVP (**CON-4**) while leveraging Java’s modularity (**CRN-2**). It cleanly separates authentication (**HPS-1**, **QA-5**) from pricing logic (**HPS-2**, **HPS-5**) and hotel management (**HPS-4**).  
- **Internal Event-Driven Workflow** is introduced *only* for the price publication step in **HPS-2** to address **QA-2** (reliability): if pushing to the Channel Management System fails, the event can be retried or logged without losing the calculated prices. This also supports **QA-8** (monitorability) by making the publication step observable.  
- This combination avoids full external messaging (Kafka) now—preserving simplicity—but uses lightweight internal events where reliability and decoupling matter most, aligning with **CRN-4** (avoid technical debt) by not over-engineering.

4. Alternatives rejected and why  
- **Pure procedural orchestration (no modularity)**: Would entangle authentication, pricing, and management logic, violating **QA-5** (security boundaries) and making **HPS-4/HPS-5** changes risky—rejected due to **CRN-4** (technical debt).  
- **Full internal message queue (e.g., embedded Kafka-like broker)**: Not derivable from prior knowledge; **CRN-2** mentions Kafka but only as a known technology, not a requirement. Introducing complex infrastructure inside the monolith would delay MVP (**CON-4**) and is unnecessary when simple in-memory events suffice for decoupling.  
- **Separate microservices for pricing vs. hotel management**: Already rejected in Iteration 1; still incompatible with **CON-4** and adds distributed transaction complexity that threatens **QA-2**.

## ADD Step 5

1. Instantiated elements

| Element | Responsibilities | Driver IDs satisfied |
|--------|------------------|----------------------|
| **Authentication Module** (within Backend API) | - Validate user credentials via External Integrations Adapter<br>- Issue session tokens<br>- Enforce login flow per HPS-1 | HPS-1, QA-5 |
| **Authorization & Permissions Module** (within Backend API) | - Evaluate user permissions against hotel/rate scopes<br>- Restrict access to endpoints based on roles<br>- Support admin user permission edits (HPS-6) | HPS-1, HPS-6, QA-5 |
| **Hotel Management Module** (within Hotel Pricing Core) | - Store and manage hotel metadata: room types, tax rates, available rates<br>- Support CRUD operations for administrators (HPS-4) | HPS-4 |
| **Rate Rules Engine** (within Hotel Pricing Core) | - Store and apply business rules for rate derivation (e.g., base rate → seasonal rate)<br>- Support admin definition/modification of rules (HPS-5) | HPS-5 |
| **Price Calculation & Simulation Service** (within Hotel Pricing Core) | - Compute all derived prices from a base/fixed rate change<br>- Support “what-if” simulation without persistence (HPS-2)<br>- Return full price set for UI preview | HPS-2, QA-1 |
| **Price Publication Workflow** (within Hotel Pricing Core) | - Receive finalized price changes<br>- Emit internal “PricePublished” event<br>- Coordinate with External Integrations Adapter to push prices<br>- Implement retry logic on failure | HPS-2, QA-2, QA-8 |
| **Price Query Handler** (within Hotel Pricing Core) | - Retrieve current prices for a hotel/date range<br>- Serve queries from UI or external API (HPS-3) | HPS-3 |

> All modules remain within the single deployable Layered Monolith established in Iteration 1.

2. Interfaces / collaborations between elements

| From | To | Interface | Purpose |
|------|----|----------|--------|
| Authentication Module | External Integrations Adapter | `validateCredentials(username, password)` | Delegate credential check to cloud identity service |
| Authorization & Permissions Module | Hotel Management Module | `getAuthorizedHotels(userId)` | Determine which hotels a user can access |
| Price Calculation & Simulation Service | Rate Rules Engine | `applyRules(baseRate, date, hotelId)` | Derive all applicable rates using business rules |
| Price Calculation & Simulation Service | Hotel Management Module | `getRoomTypesAndTaxes(hotelId)` | Fetch hotel-specific data needed for pricing |
| Price Publication Workflow | External Integrations Adapter | `pushPrices(hotelId, prices)` | Send finalized prices to Channel Management System |
| Price Publication Workflow | Price Publication Workflow | Internal event: `onPriceCalculated → publish()` | Trigger publication after user confirms simulation |
| Price Query Handler | Hotel Management Module | `getHotelData(hotelId)` | Retrieve hotel configuration for query context |
| Price Query Handler | Rate Rules Engine | `getCurrentRates(hotelId, dateRange)` | Compute or fetch live prices for response |

3. Any data/control flow notes needed to understand how the elements collaborate  

- **Login Flow (HPS-1)**: Web Frontend → Backend API → Authentication Module → External Integrations Adapter → User Identity Service. On success, session is created; Authorization Module loads user’s hotel/rate permissions.  
- **Price Change (HPS-2)**:  
  1. User selects hotel/date and proposes base rate change.  
  2. Backend API routes to Price Calculation & Simulation Service.  
  3. Service fetches hotel data (room types, taxes) and applies rate rules to compute all prices.  
  4. Full result returned to UI for simulation preview (**no side effects**).  
  5. On confirmation, Backend API triggers Price Publication Workflow.  
  6. Workflow emits an internal event and calls External Integrations Adapter to push prices.  
  7. If push fails, retry logic (e.g., exponential backoff) is applied to satisfy **QA-2**.  
- **Query (HPS-3)**: Price Query Handler coordinates with Hotel Management Module and Rate Rules Engine to return current prices—optimized for low latency to support **QA-4** (scalability) foundation.  
- **Admin Functions (HPS-4, HPS-5, HPS-6)**: Each is handled by its respective module with authorization checks enforced by the Authorization & Permissions Module before any mutation.  

All internal communication uses direct method calls except the **internal event** in the Price Publication Workflow, which decouples calculation confirmation from external pushing while remaining in-process.

## ADD Step 6

1. Architectural views

The following diagram shows the refined internal structure of the **Backend API** and **Hotel Pricing Core**, highlighting modules and their collaborations. External systems are shown for context.

```mermaid
graph TD
    subgraph "Hotel Pricing System (Monolith)"
        direction TB
        
        subgraph "Backend API"
            AuthM[Authentication Module]
            AuthZ[Authorization & Permissions Module]
        end

        subgraph "Hotel Pricing Core"
            HM[Hotel Management Module]
            RRE[Rate Rules Engine]
            PCS[Price Calculation & Simulation Service]
            PPW[Price Publication Workflow]
            PQH[Price Query Handler]
        end

        AuthM -->|validateCredentials| EIA
        AuthZ -->|getAuthorizedHotels| HM
        PCS -->|getRoomTypesAndTaxes| HM
        PCS -->|applyRules| RRE
        PPW -->|pushPrices| EIA
        PQH -->|getHotelData| HM
        PQH -->|getCurrentRates| RRE
        PCS -->|on confirm → event| PPW
    end

    EIA[External Integrations Adapter] --> UIS[User Identity Service]
    EIA --> CMS[Channel Management System]

    classDef external fill:#d3d3d3,stroke:#333;
    class UIS,CMS external;
```

> **Explanation of non-standard symbols**:  
> - The `subgraph` blocks visually group modules under **Backend API** and **Hotel Pricing Core** to reflect logical packaging within the monolith.  
> - The dashed arrow `PCS -->|on confirm → event| PPW` represents an **internal event-driven trigger** (not a direct method call), implemented as an in-process observer or callback. This is a lightweight decoupling mechanism, not a message queue.  
> - Gray boxes (`external` class) denote systems outside the HPS boundary, consistent with Iteration 1.

2. Recorded design decisions

- **Decision**: Decompose the Backend API into Authentication and Authorization & Permissions modules; decompose the Hotel Pricing Core into five functional modules (Hotel Management, Rate Rules Engine, Price Calculation & Simulation Service, Price Publication Workflow, Price Query Handler).  
  - **Rationale**: Enables clear separation of concerns for all HPS use cases (**HPS-1** through **HPS-6**), supports fine-grained security (**QA-5**), and allows targeted optimization for price calculation latency (**QA-1**) and reliability (**QA-2**). Aligns with Java’s modularity (**CRN-2**) and avoids entanglement that would incur technical debt (**CRN-4**).  
  - **Alternatives considered**: Keeping logic in fewer, broader components—rejected because it would blur responsibility boundaries and complicate testing and evolution.

- **Decision**: Use an internal event (in-process callback) to trigger price publication after user confirmation in HPS-2.  
  - **Rationale**: Decouples simulation from side-effecting publication, enabling retry logic and audit logging to satisfy **QA-2** (reliability) and **QA-8** (monitorability), while remaining simple enough for the MVP timeline (**CON-4**).  
  - **Alternatives considered**: Direct method call from simulation service to publisher—rejected because it would make error handling and retries harder to isolate; full Kafka integration—rejected as premature given **CON-4** and lack of need for inter-service messaging.

- **Decision**: Keep all modules within a single deployable unit (monolith), with no runtime process boundaries.  
  - **Rationale**: Maintains simplicity for development, testing, and deployment to meet the 2-month MVP deadline (**CON-4**), while still allowing logical modularity for future refactoring if needed (**QA-6**, **CRN-4**).  
  - **Alternatives considered**: Splitting into separate microservices—already rejected in Iteration 1; remains incompatible with timeline and introduces distributed reliability challenges that conflict with **QA-2**.

## ADD Step 7

1. Coverage check

| Driver ID | Coverage Status | Justification |
|----------|------------------|--------------|
| HPS-1 | **Fully addressed** | Authentication flow and scoped access are implemented via dedicated Authentication and Authorization modules, with integration to identity service. |
| HPS-2 | **Partially addressed** | Price simulation, calculation, and publication workflow are defined, including internal event triggering. However, actual performance (<100 ms) and guaranteed delivery depend on implementation details and external system behavior (deferred validation). |
| HPS-3 | **Partially addressed** | Price Query Handler is defined, but query optimization, caching, and scalability under load (**QA-4**) are not yet designed. |
| HPS-4 | **Fully addressed** | Hotel Management Module encapsulates all hotel metadata CRUD operations for administrators. |
| HPS-5 | **Fully addressed** | Rate Rules Engine explicitly manages business rules for rate derivation and supports admin modification. |
| HPS-6 | **Fully addressed** | User permission changes are handled by the Authorization & Permissions Module with admin interface support. |
| QA-5 | **Fully addressed** | Authentication and fine-grained authorization are structurally enforced at module boundaries, satisfying security requirements for all use cases. |
| QA-1 | **Partially addressed** | The in-process calculation design enables low-latency processing, but the 100 ms SLA depends on algorithmic efficiency, data access speed, and external push time—requires profiling and optimization later. |
| QA-2 | **Partially addressed** | Retry logic and decoupled publication are architected via internal events, but end-to-end reliability (including idempotency and failure recovery) needs detailed protocol design in next iteration. |

2. Risks / open issues introduced by this iteration's decisions  

- **Performance bottleneck in price calculation**: If the Rate Rules Engine or Hotel Management Module performs inefficiently (e.g., due to unindexed data), **QA-1** may be violated. No caching or async precomputation is currently designed.  
- **Reliability gap in external push**: While retry logic is planned, the absence of persistent queuing means price changes could be lost if the monolith crashes before successful publication—threatening **QA-2**.  
- **Tight coupling between modules via direct calls**: Despite modularity, direct method calls (e.g., from PCS to HM/RRE) may hinder independent testing or future extraction; **QA-9** (testability) relies on careful dependency injection not yet specified.  
- **Ambiguity in data consistency**: Concurrent edits to hotel/rate data (HPS-4/HPS-5) during price calculation could lead to inconsistent results; no concurrency control mechanism is defined.

3. Recommendation on whether further iterations are needed and what they should focus on  

**Yes, further iterations are required.**  

- **Iteration 3** should focus on **reliability and availability**, specifically:  
  - Implementing durable, retryable price publication (e.g., via persistent task queue or transactional outbox) to fully satisfy **QA-2**.  
  - Adding health checks, graceful degradation, and redundancy mechanisms to meet **QA-3** (99.9% uptime).  
  - Addressing data consistency and error recovery for concurrent operations.  

- **Iteration 4** should address **development and operations concerns**, including:  
  - Externalizing configuration for **QA-7** (deployability).  
  - Instrumenting modules for **QA-8** (monitorability) and **QA-9** (testability via mocks/stubs).  
  - Preparing for alternate protocols (**QA-6**) by formalizing API abstraction layers.

