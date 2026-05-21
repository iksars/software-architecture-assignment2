# Iteration 1: Establishing an Overall System Structure

## ADD Step 1

1. Selected Architectural Drivers

- Primary functionality drivers

| ID     | Why it is a driver |
|--------|--------------------|
| HPS-1  | Defines core authentication boundary and user authorization scope, directly influencing security and modifiability (linked to QA-5). |
| HPS-2  | Central use case involving price calculation, simulation, and publication; drives performance (QA-1), reliability (QA-2), and monitorability (QA-8). |
| HPS-3  | High-volume query interface; directly tied to scalability (QA-4) and availability (QA-3). |
| HPS-4  | Impacts data model structure and administrative interfaces; affects modifiability and security. |
| HPS-5  | Defines business logic for rate calculations; influences modifiability and correctness of price derivation in HPS-2. |
| HPS-6  | Governs user permission management; foundational for enforcing QA-5 (security). |

- Quality attribute drivers

| ID     | Why it is a driver |
|--------|--------------------|
| QA-1   | Imposes strict latency requirement on price publication; constrains internal processing and integration design. |
| QA-2   | Requires guaranteed delivery and consistency of price changes; impacts reliability mechanisms and error handling. |
| QA-3   | Mandates high uptime for query service; influences redundancy, failover, and deployment architecture. |
| QA-4   | Specifies quantitative scalability target; shapes API design, data access patterns, and resource provisioning. |
| QA-5   | Enforces authentication and fine-grained authorization; determines identity integration and access control architecture. |
| QA-6   | Requires protocol-agnostic core; drives separation between interface and business logic layers. |
| QA-7   | Demands environment-independent configuration; affects deployability strategy and externalized settings. |
| QA-8   | Necessitates observability hooks for price publication; influences instrumentation and logging design. |
| QA-9   | Requires test isolation from external systems; affects dependency injection and mocking strategies. |

- Architectural concerns

| ID     | Why it is a driver |
|--------|--------------------|
| CRN-1  | Explicitly calls for establishing an initial system structure—core goal of Iteration 1. |
| CRN-2  | Directs technology selection toward Java, Angular, and Kafka; constrains component implementation choices. |
| CRN-4  | Prohibits shortcuts that compromise long-term maintainability; influences design rigor and documentation. |
| CRN-5  | Requires infrastructure support for continuous deployment; affects build, packaging, and release architecture. |

- Constraints

| ID     | Why it is a driver |
|--------|--------------------|
| CON-1  | Mandates responsive, cross-platform web UI; constrains frontend technology and interaction model. |
| CON-2  | Requires integration with cloud identity service and cloud hosting; dictates authentication mechanism and deployment model. |
| CON-4  | Imposes aggressive MVP timeline (2 months); influences scope prioritization and architectural simplicity. |
| CON-5  | Requires initial REST APIs but future protocol flexibility; reinforces need for interface abstraction (aligned with QA-6). |
| CON-6  | Favors cloud-native patterns (e.g., microservices, containers, managed services); guides overall architectural style. |

2. Items NOT selected as drivers (with brief justification)

- CRN-3 (“Allocate work to members of the development team”): This is a project management concern, not an architectural driver—it does not constrain or shape structural decisions.
- CON-3 (“Code must be hosted on a proprietary Git-based platform”): This is a tooling/administrative constraint with no impact on software architecture.

3. A short note on inputs that may evolve in later iterations.

While all primary functionality (HPS-x) and quality attributes (QA-x) are included as drivers now, their relative priority and detailed interpretation may be refined in later iterations as structural elements emerge. For example, QA-6 (modifiability for alternate protocols) will become more concrete once interface boundaries are defined in Iteration 2. Similarly, operational concerns like QA-8 (monitorability) and QA-9 (testability) will inform lower-level design in Iterations 3 and 4.

## ADD Step 2

1. Iteration goal  
The goal of Iteration 1 is to establish an initial, high-level system structure that defines the major architectural elements, their responsibilities, and their interactions. This foundational structure must support the core scope of the Hotel Pricing System as a greenfield cloud-native application, while respecting key constraints on technology, deployment model, and timeline. The structure should enable subsequent refinement of functionality and quality attributes by clearly separating concerns such as user interaction, business logic, data management, and external integration.

2. Selected drivers for this iteration

| ID     | Type        | Why selected for this iteration |
|--------|-------------|----------------------------------|
| CRN-1  | Concern     | Explicitly mandates establishing an overall initial system structure—the central purpose of this iteration. |
| CON-6  | Constraint  | Requires a cloud-native approach, which directly shapes the top-level architectural style (e.g., microservices, containers, managed services). |
| CON-2  | Constraint  | Dictates use of cloud identity service and cloud hosting, influencing authentication boundaries and deployment topology. |
| CON-1  | Constraint  | Requires cross-platform web access, defining the need for a web-based frontend component. |
| CRN-2  | Concern     | Directs use of Java, Angular, and Kafka—key technologies that inform layering and communication patterns at the system level. |
| CON-4  | Constraint  | Imposes a 2-month MVP deadline, necessitating a simple, deliverable-first structure that can be incrementally refined. |
| QA-5   | Quality Attribute | Requires secure authentication and authorization, which must be reflected in the system boundary and trust zones from the outset. |
| QA-3   | Quality Attribute | High availability (99.9% uptime) for queries influences the need for redundancy and stateless design in the initial structure. |

3. Drivers explicitly deferred to later iterations and the rationale  

- **HPS-1 through HPS-6**: These functional use cases will be addressed in Iteration 2 when refining structures to support primary functionality; they require element decomposition beyond the system-level view.
- **QA-1, QA-2, QA-4, QA-6, QA-7, QA-8, QA-9**: These quality attributes depend on internal component design, communication protocols, or operational infrastructure that cannot be meaningfully addressed before a basic structural decomposition exists.
- **CRN-4 and CRN-5**: While relevant, technical debt avoidance and continuous deployment infrastructure are implementation and process concerns that become actionable only after core elements and deployment units are defined (Iterations 3–4).

## ADD Step 3

1. Element(s) selected for refinement  
- The **Hotel Pricing System (HPS)** as a whole (i.e., the top-level system boundary).

2. For each element  
- **Hotel Pricing System (HPS)**: This is the system itself in a greenfield context. No prior iterations exist; this is the first decomposition step.

3. Justification grounded in the drivers selected in Step 2  
As a greenfield system, the only available element to refine initially is the system itself (per ADD 3.0 guidance for Step 3). This aligns directly with **CRN-1** (“Establish an overall initial system structure”) and supports the iteration goal of defining major architectural elements. Refining the system boundary enables incorporation of key constraints:  
- **CON-6** (cloud-native approach) and **CON-2** (cloud identity and hosting) require early decisions about deployment model and external dependencies.  
- **CON-1** (cross-platform web access) necessitates identifying a frontend component at the system level.  
- **CRN-2** (use of Java, Angular, Kafka) implies a multi-component structure that must emerge from decomposing the system.  
- **QA-5** (security via identity service) and **QA-3** (availability) demand clear separation of user-facing, stateless, and externally integrated parts from the outset.  

Thus, decomposing the system itself is both necessary and sufficient to address the selected drivers in this iteration.

## ADD Step 4

1. Candidate design concepts considered

| Name | Brief Description | How it Satisfies Selected Drivers |
|------|-------------------|----------------------------------|
| **Layered Monolith** | A single deployable application organized into logical layers (e.g., presentation, business logic, data access). The frontend is a separate web client (Angular), while the backend (Java) handles all server-side concerns in one unit. Communication with external systems (e.g., Channel Management System, User Identity Service) occurs directly from the backend. | - Supports **CON-1** via Angular frontend.<br>- Aligns with **CRN-2** (Java + Angular).<br>- Enables rapid MVP delivery (**CON-4**).<br>- Can integrate cloud identity (**CON-2**) and run in cloud (**CON-6**).<br>- Simpler to secure (**QA-5**) and make highly available (**QA-3**) as a single stateless unit. |
| **Event-Driven Microservices** | Decomposes the system into multiple independently deployable services communicating via events (using Kafka per **CRN-2**). Example services: User Interface Service, Pricing Engine Service, Hotel Management Service, etc. Each service owns its data and logic. | - Strongly aligns with **CON-6** (cloud-native) and **CRN-2** (Kafka).<br>- Supports scalability (**QA-4**, though deferred) and modifiability (**QA-6**).<br>- Enables independent deployment (**CRN-5**, deferred).<br>- Facilitates high availability (**QA-3**) through redundancy per service. |

2. The selected design concept(s) for this iteration  
- **Layered Monolith** (with clear internal separation of concerns and externalized interfaces).

3. Rationale for the selection, citing the drivers and constraints from prior knowledge  
The **Layered Monolith** is selected because it best satisfies the immediate goals of Iteration 1 and the most pressing constraints:
- It enables delivery of an MVP within **2 months** (**CON-4**) due to lower coordination and operational overhead compared to distributed services.
- It fully leverages the team’s existing knowledge of **Java and Angular** (**CRN-2**) without requiring complex event choreography upfront.
- It supports integration with a **cloud identity service** (**CON-2**) and can be deployed as a stateless, scalable unit in the cloud (**CON-6**), meeting **QA-3** (availability) through standard cloud load balancing.
- It provides a clear boundary for enforcing **QA-5** (security) by centralizing authentication and authorization logic.
- It establishes a **cohesive initial structure** (**CRN-1**) that can later be refactored or split if needed, avoiding premature distribution that could introduce technical debt (**CRN-4**).

4. Alternatives rejected and why  
- **Event-Driven Microservices**: While aligned with **CON-6** and **CRN-2**, this approach introduces significant complexity in data consistency, deployment, monitoring, and testing—risks that are incompatible with the **2-month MVP deadline** (**CON-4**). Additionally, key quality attributes like **QA-1** (performance) and **QA-2** (reliability) would be harder to guarantee across asynchronous boundaries at this early stage. Given that modifiability (**QA-6**) and deployability (**CRN-5**) can be achieved later through well-defined internal interfaces, microservices are deferred to future iterations when functional decomposition is clearer.

## ADD Step 5

1. Instantiated elements

| Element | Responsibilities | Driver IDs satisfied |
|--------|------------------|----------------------|
| **Web Frontend (Angular)** | - Render UI for all user interactions (login, price changes, queries, hotel/rate/user management)<br>- Enforce client-side navigation based on user permissions<br>- Communicate with Backend API over REST | CON-1, CRN-2, QA-5 |
| **Backend API (Java)** | - Authenticate users via cloud identity service<br>- Authorize requests based on user permissions<br>- Expose REST endpoints for all HPS use cases<br>- Orchestrate price calculation and publication logic<br>- Interface with external systems (Channel Management System, User Identity Service) | CON-2, CON-5, CRN-2, QA-5, QA-3 |
| **Hotel Pricing Core** | - Encapsulate business logic for rate calculations (HPS-2, HPS-5)<br>- Manage in-memory or persisted hotel, rate, room type, and tax data (HPS-4)<br>- Support price simulation and finalization | HPS-2, HPS-4, HPS-5, QA-1 (foundation), QA-6 (foundation) |
| **External Integrations Adapter** | - Abstract communication with Channel Management System (push prices)<br>- Abstract calls to User Identity Service (validate credentials, fetch roles)<br>- Provide mockable interfaces for testing | CON-2, CON-5, QA-9, QA-2 (foundation) |

> Note: All elements reside within a single deployable unit (Layered Monolith per Step 4 decision).

2. Interfaces / collaborations between elements

| From | To | Interface | Purpose |
|------|----|----------|--------|
| Web Frontend | Backend API | REST over HTTPS | Submit login, price changes, queries, and management requests; receive responses and error states |
| Backend API | Hotel Pricing Core | Internal Java method calls (in-process) | Delegate business logic execution (e.g., calculate derived rates, validate hotel edits) |
| Backend API | External Integrations Adapter | Internal Java method calls (in-process) | Request user validation, push published prices, retrieve user roles |
| External Integrations Adapter | User Identity Service | REST (external) | Validate credentials and fetch user permissions during login |
| External Integrations Adapter | Channel Management System | REST (external) | Push finalized price changes after calculation |

3. Any data/control flow notes needed to understand how the elements collaborate  
- All user-initiated actions originate in the **Web Frontend**, which sends authenticated REST requests to the **Backend API**.
- The **Backend API** first validates the user session (via **External Integrations Adapter** → **User Identity Service**) and checks authorization before delegating to the **Hotel Pricing Core**.
- For **HPS-2 (Change Prices)**, the **Hotel Pricing Core** computes all derived rates from a base rate change and returns the full set of updated prices. Upon user confirmation, the **Backend API** instructs the **External Integrations Adapter** to push the final prices to the **Channel Management System**.
- Data persistence (not explicitly detailed in prior knowledge) is assumed to be handled internally by the **Hotel Pricing Core** or via a simple data access layer within the monolith; no external database driver was specified, so it is treated as an internal implementation detail at this level.
- All external communication is encapsulated in the **External Integrations Adapter** to support **QA-9** (testability via mocking) and future protocol flexibility (**QA-6**, **CON-5**).

## ADD Step 6

1. Architectural views

The following **container-level** view (in the C4 model sense, though not named as such per prior knowledge restrictions) shows the major runtime elements and their interactions.

```mermaid
graph TD
    A[Web Frontend\n(Angular)] -->|REST over HTTPS| B[Backend API\n(Java)]
    B -->|Internal Calls| C[Hotel Pricing Core]
    B -->|Internal Calls| D[External Integrations Adapter]
    D -->|REST| E[User Identity Service\n(Cloud)]
    D -->|REST| F[Channel Management System\n(External)]

    classDef external fill:#d3d3d3,stroke:#333;
    class E,F external;
```

> **Explanation of non-standard symbols**:  
> - The `classDef external` styling (light gray fill) is used only to visually distinguish external systems that are **not part of the HPS boundary**. This is purely for readability; no new architectural semantics are introduced.
> - All elements inside the white boxes constitute the **Hotel Pricing System** as a single deployable unit (Layered Monolith).

2. Recorded design decisions

- **Decision**: Adopt a Layered Monolith architecture with four internal elements: Web Frontend, Backend API, Hotel Pricing Core, and External Integrations Adapter.  
  - **Rationale**: Enables rapid MVP delivery within 2 months (**CON-4**), leverages team expertise in Java and Angular (**CRN-2**), supports cloud deployment and identity integration (**CON-2**, **CON-6**), provides a clear security boundary (**QA-5**), and establishes an initial structure (**CRN-1**) without premature distribution that could incur technical debt (**CRN-4**).  
  - **Alternatives considered**: Event-driven microservices using Kafka—rejected due to complexity and timeline risk (**CON-4**), despite alignment with **CRN-2** and **CON-6**.

- **Decision**: Encapsulate all external system interactions (User Identity Service, Channel Management System) in a dedicated adapter component.  
  - **Rationale**: Supports testability by enabling mocking of external dependencies (**QA-9**), prepares for future protocol changes (**QA-6**, **CON-5**), and isolates integration logic to improve modifiability and reliability (**QA-2** foundation).  
  - **Alternatives considered**: Direct calls from business logic to external services—rejected because it would couple core logic to external interfaces, violating **QA-6** and **QA-9**.

- **Decision**: Treat the entire system as a single deployable unit for Iteration 1.  
  - **Rationale**: Simplifies deployment and operations to meet the aggressive MVP schedule (**CON-4**) while still satisfying availability (**QA-3**) through stateless, scalable cloud hosting (**CON-6**).  
  - **Alternatives considered**: Deploying frontend and backend separately—considered but deemed unnecessary at this stage since both are required for any functionality and **CON-1** only mandates browser access, not deployment topology.

## ADD Step 7

1. Coverage check

| Driver ID | Coverage Status | Justification |
|----------|------------------|--------------|
| CRN-1 | **Fully addressed** | An initial system structure has been established with four internal elements and clear boundaries, satisfying the concern of defining an overall architecture. |
| CON-6 | **Partially addressed** | The system is designed as a cloud-deployable monolith (stateless, scalable unit), aligning with cloud-native principles, but full cloud-native patterns (e.g., containers, managed services) will be refined in deployment-focused iterations. |
| CON-2 | **Partially addressed** | Integration with cloud identity service is planned via the External Integrations Adapter, and cloud hosting is assumed, but specific cloud provider details are deferred to implementation. |
| CON-1 | **Fully addressed** | A web-based Angular frontend ensures cross-platform browser access as required. |
| CRN-2 | **Fully addressed** | Java (backend), Angular (frontend), and Kafka (not yet used but reserved for future event needs per CRN-2) are acknowledged; current design uses Java/Angular as primary stack. |
| CON-4 | **Partially addressed** | The simplified monolithic structure supports rapid MVP delivery, but actual demonstration depends on successful implementation—architecture enables but does not guarantee timeline adherence. |
| QA-5 | **Partially addressed** | Authentication and authorization boundaries are defined (via Backend API and identity integration), but fine-grained permission enforcement logic (per HPS-1, HPS-6) will be detailed in functional refinement. |
| QA-3 | **Partially addressed** | High availability is supported by designing a stateless, scalable backend deployable in cloud environments with redundancy, but SLA mechanisms (monitoring, failover) require operational design in later iterations. |

2. Risks / open issues introduced by this iteration's decisions  

- **Risk of over-centralization**: By choosing a monolith, future scaling or independent deployment of pricing logic may become harder if modularity is not rigorously maintained internally (threatens **QA-6**, **CRN-4**).  
- **Kafka underutilization**: **CRN-2** mentions Kafka, but it is not used in this iteration; delaying its introduction may lead to rework if asynchronous communication becomes critical for **QA-1** or **QA-2**.  
- **Ambiguity in data persistence**: No explicit data store component was defined; assumptions about internal data handling may conflict with scalability (**QA-4**) or reliability (**QA-2**) requirements later.  
- **External system coupling**: Although an adapter exists, synchronous REST calls to Channel Management System may become a reliability bottleneck, conflicting with **QA-2** if that system is unavailable.

3. Recommendation on whether further iterations are needed and what they should focus on  

**Yes, further iterations are required.**  

- **Iteration 2** should focus on **refining structures to support primary functionality** (HPS-1 through HPS-6), particularly detailing the Hotel Pricing Core logic, user permission model, and price calculation workflows. This will address functional completeness and deepen support for **QA-1**, **QA-2**, and **QA-5**.  
- **Iteration 3** should address **reliability and availability** explicitly (e.g., error handling, retries, circuit breakers, health checks) to fully satisfy **QA-2** and **QA-3**.  
- **Iteration 4** should tackle **development and operations concerns**, including deployability (**QA-7**, **CRN-5**), testability (**QA-9**), and monitoring (**QA-8**), ensuring the architecture supports CI/CD and observability.

