# Iteration 3: Addressing Reliability and Availability Quality Attributes

## ADD Step 2

1. Iteration goal  
The goal of Iteration 3 is to enhance the current architectural design to explicitly satisfy the reliability and availability quality attributes, ensuring that price changes are consistently and successfully published (**QA-2**) and that the pricing query service maintains high uptime (**QA-3**). This involves refining error handling, introducing resilience mechanisms (e.g., retries, fallbacks, health monitoring), and ensuring the system can recover from failures without data loss or extended downtime, while remaining aligned with the cloud-native deployment model.

2. Selected drivers for this iteration

| ID     | Type        | Why selected for this iteration |
|--------|-------------|----------------------------------|
| QA-2   | Quality Attribute | Requires 100% successful publication of price changes to the Channel Management System; demands durable, retryable, and idempotent workflows. |
| QA-3   | Quality Attribute | Mandates 99.9% uptime for pricing queries; necessitates redundancy, health checks, and failover capabilities. |
| QA-8   | Quality Attribute | Requires full observability of price publication performance and reliability; informs instrumentation and logging design. |
| CON-6  | Constraint  | Cloud-native approach enables use of managed services (e.g., load balancers, health probes) to support availability and resilience. |
| CRN-2  | Concern     | Kafka may be leveraged to provide durable event buffering for reliable price publication, aligning with team expertise. |
| QA-1   | Quality Attribute | Performance (<100 ms) must not be compromised by added reliability mechanisms (e.g., retries should be asynchronous). |

3. Drivers explicitly deferred to later iterations and the rationale  

- **QA-4 (Scalability)**: While related to availability, scalability under load is primarily a throughput concern and will be addressed in operational tuning during Iteration 4.  
- **QA-6 (Modifiability)**, **QA-7 (Deployability)**, **QA-9 (Testability)**: These development and operations concerns are better handled after reliability mechanisms are stable; they do not directly impact fault tolerance or uptime.  
- **All HPS-x functionality drivers**: Already structurally addressed in Iteration 2; no further functional decomposition is needed to achieve reliability/availability goals.  
- **CRN-5 (Continuous deployment)**: Deployment pipeline design is deferred to Iteration 4, where operational concerns are centralized.

## ADD Step 3

1. Element(s) selected for refinement  
- **Price Publication Workflow**  
- **Backend API** (as a whole, for availability concerns)  
- **External Integrations Adapter**

2. For each element  
- **Price Publication Workflow**: Introduced in Iteration 2 (Step 5) as part of the Hotel Pricing Core to handle finalization and pushing of price changes.  
- **Backend API**: Introduced in Iteration 1 (Step 5) and refined in Iteration 2; now being enhanced for high availability and health monitoring.  
- **External Integrations Adapter**: Introduced in Iteration 1 (Step 5) to abstract calls to external systems; now requires reliability enhancements for Channel Management System interactions.

3. Justification grounded in the drivers selected in Step 2  
- **QA-2 (Reliability)** centers on ensuring 100% successful price publication. The **Price Publication Workflow** is the focal point for this requirement, as it orchestrates the push to the Channel Management System. It must be refined to support durability, retries, and idempotency. The **External Integrations Adapter** must also be hardened to handle transient failures gracefully.  
- **QA-3 (Availability)** requires the entire query path (handled by the **Backend API**) to remain responsive and recoverable. This demands health endpoints, stateless design validation, and integration with cloud-native load balancing—justifying refinement of the Backend API’s operational interface.  
- **QA-8 (Monitorability)** requires that every price publication attempt be instrumented; this will be implemented within the **Price Publication Workflow** and **External Integrations Adapter** to emit metrics and logs.  
- **CRN-2 (Kafka)** and **CON-6 (cloud-native)** suggest that durable messaging (via Kafka) could be introduced here to decouple price finalization from external system availability, directly supporting **QA-2** without blocking the user flow—making the **Price Publication Workflow** the logical insertion point.  

These elements are the minimal set needed to address the reliability and availability goals without overhauling already stable functional modules.

## ADD Step 4

1. Candidate design concepts considered

| Name | Brief Description | How it Satisfies Selected Drivers |
|------|-------------------|----------------------------------|
| **Transactional Outbox with Polling Publisher** | After price calculation is confirmed, the Price Publication Workflow writes the price change to a local “outbox” table in the same database transaction as the price update. A separate background process polls this table and pushes entries to the Channel Management System, then marks them as sent. | - Ensures durability: price changes survive system crashes (**QA-2**).<br>- Decouples user response from external push (preserves **QA-1** latency).<br>- Supports retries and idempotency.<br>- Works within monolith without new infrastructure. |
| **Kafka-Based Event Publishing** | Upon price confirmation, the Price Publication Workflow publishes a “PriceUpdate” event to a Kafka topic. A dedicated consumer (within the same monolith or separate) reads events and pushes to the Channel Management System. Kafka provides persistence and replayability. | - Leverages team’s Kafka knowledge (**CRN-2**).<br>- Provides durable, ordered event log for reliable delivery (**QA-2**).<br>- Enables monitoring of publication lag (**QA-8**).<br>- Aligns with cloud-native messaging (**CON-6**). |

2. The selected design concept(s) for this iteration  
- **Kafka-Based Event Publishing**

3. Rationale for the selection, citing the drivers and constraints from prior knowledge  
The **Kafka-Based Event Publishing** approach is selected because it directly leverages stated team expertise (**CRN-2**) and aligns with the cloud-native mandate (**CON-6**), while providing strong reliability guarantees needed for **QA-2**. Specifically:  
- Kafka’s persistent log ensures that price updates are not lost even if the system crashes after user confirmation, satisfying the “100% published” requirement of **QA-2**.  
- Publishing to Kafka is fast and local (within cloud network), so the user-facing latency remains under 100 ms (**QA-1**).  
- The decoupled consumer can implement robust retry logic, dead-letter handling, and idempotent pushes—critical for reliability.  
- Kafka topics are inherently monitorable (e.g., lag, throughput), enabling full observability for **QA-8**.  
- As a managed service in most clouds, Kafka integrates cleanly with **CON-6** and avoids building custom polling infrastructure (which would incur technical debt per **CRN-4**).

4. Alternatives rejected and why  
- **Transactional Outbox with Polling Publisher**: While viable and infrastructure-light, it requires managing a background polling thread, custom retry state, and database schema extensions—all of which increase implementation complexity and testing burden within the MVP timeline (**CON-4**). It also offers less operational visibility than Kafka, weakening **QA-8** support. Given that **CRN-2** explicitly lists Kafka as a known technology, using it is lower-risk and more aligned with long-term maintainability (**CRN-4**).  
- **Synchronous Retry with Exponential Backoff (in current workflow)**: Already partially designed in Iteration 2 but insufficient for **QA-2**—if the monolith restarts during retries, updates are lost. Rejected because it cannot guarantee 100% delivery.

## ADD Step 5

1. Instantiated elements

| Element | Responsibilities | Driver IDs satisfied |
|--------|------------------|----------------------|
| **Price Publication Workflow** (refined) | - On user confirmation of price change, serialize price update and publish to Kafka topic `price-updates`<br>- Ensure idempotent event generation (e.g., using version/timestamp)<br>- Emit metrics for publication attempts (**QA-8**) | QA-2, QA-1, QA-8 |
| **Kafka Price Publisher Consumer** (new) | - Consume events from `price-updates` topic<br>- Push prices to Channel Management System via External Integrations Adapter<br>- Implement retry logic with exponential backoff<br>- Handle failures (e.g., dead-letter logging)<br>- Acknowledge successful delivery | QA-2, QA-8 |
| **External Integrations Adapter** (refined) | - Provide idempotent `pushPrices(hotelId, prices, eventId)` method<br>- Include timeout and circuit-breaker patterns for external calls<br>- Log request/response for audit and debugging | QA-2, QA-8 |
| **Backend API Health Endpoint** (new) | - Expose `/health` endpoint returning status of internal components (database, Kafka producer, etc.)<br>- Integrate with cloud load balancer health checks | QA-3 |
| **Observability Instrumentation** (cross-cutting) | - Inject metrics (counters, timers) into Price Publication Workflow and Kafka Consumer<br>- Log structured events for every price publication attempt and outcome | QA-8 |

> All elements remain within the same monolithic deployable unit, consistent with prior iterations.

2. Interfaces / collaborations between elements

| From | To | Interface | Purpose |
|------|----|----------|--------|
| Price Publication Workflow | Kafka Cluster | `publish(topic="price-updates", event)` | Durable, asynchronous handoff of price changes |
| Kafka Price Publisher Consumer | External Integrations Adapter | `pushPrices(hotelId, prices, eventId)` | Idempotent push to Channel Management System |
| External Integrations Adapter | Channel Management System | REST POST with idempotency key (`eventId`) | Ensure duplicate-safe external updates |
| Backend API Health Endpoint | Internal Components | `checkHealth()` calls | Aggregate health status for uptime monitoring |
| Observability Instrumentation | Metrics/Logging System | Structured log emit, metric increment | Enable 100% measurement collection per **QA-8** |

3. Any data/control flow notes needed to understand how the elements collaborate  

- **Price Change Finalization Flow**:  
  1. User confirms simulated prices in UI.  
  2. Backend API invokes refined **Price Publication Workflow**.  
  3. Workflow persists final prices (if not already done) and publishes a `PriceUpdate` event to Kafka’s `price-updates` topic, including a unique `eventId`. This step is fast (<10 ms), preserving **QA-1**.  
  4. Kafka acknowledges write; user receives success response immediately.  
  5. Separately, the **Kafka Price Publisher Consumer** (running in the same process) polls the topic, processes each event, and calls the **External Integrations Adapter**.  
  6. Adapter uses `eventId` as an idempotency key when calling the Channel Management System, preventing duplicates if retries occur.  
  7. Success/failure is logged, and metrics (e.g., `publication_latency`, `delivery_success`) are recorded for **QA-8**.  

- **Availability Support**:  
  - The **Backend API Health Endpoint** returns “unhealthy” if Kafka producer is down or database is unreachable, allowing cloud load balancers to route traffic away—supporting **QA-3** (99.9% uptime).  
  - The system remains stateless; any instance can process requests or consume Kafka events, enabling horizontal scaling in the cloud (**CON-6**).  

- **Failure Handling**:  
  - If the Channel Management System is unavailable, the consumer retries up to N times, then logs to a dead-letter store (e.g., cloud storage). Operators can replay failed events later, ensuring **QA-2** (100% eventual delivery).  
  - Kafka’s persistence guarantees that events survive monolith restarts.

## ADD Step 6

1. Architectural views

The following diagram shows the refined reliability and availability mechanisms, including Kafka integration and health monitoring.

```mermaid
graph TD
    subgraph "Hotel Pricing System (Monolith)"
        direction TB
        
        PPW[Price Publication Workflow]
        KPC[Kafka Price Publisher Consumer]
        EIA[External Integrations Adapter]
        HE[Backend API Health Endpoint]
        OI[Observability Instrumentation]
    end

    PPW -->|publish to topic: price-updates| KAFKA[Kafka Cluster]
    KAFKA -->|consume| KPC
    KPC -->|pushPrices(eventId, ...)| EIA
    EIA -->|REST + idempotency key| CMS[Channel Management System]
    HE -->|check| PPW
    HE -->|check| KPC
    HE -->|check| EIA
    OI -->|metrics/logs| METRICS[Metrics & Logging System]

    classDef external fill:#d3d3d3,stroke:#333;
    class KAFKA,CMS,METRICS external;
```

> **Explanation of non-standard symbols**:  
> - The **Kafka Cluster**, **Channel Management System**, and **Metrics & Logging System** are shaded gray to indicate they are external to the HPS boundary.  
> - The arrow `PPW -->|publish to topic: price-updates| KAFKA` represents asynchronous, durable event publishing.  
> - The **Health Endpoint** aggregates status from internal components (dashed implicit checks) to support cloud load balancer integration for **QA-3**.  
> - **Observability Instrumentation** is shown as a cross-cutting concern feeding into an external monitoring backend.

2. Recorded design decisions

- **Decision**: Introduce Kafka as a durable message buffer between price confirmation and external publication, with a dedicated consumer within the monolith.  
  - **Rationale**: Ensures 100% reliable delivery of price changes (**QA-2**) by persisting events before user acknowledgment, leverages team’s Kafka expertise (**CRN-2**), supports full observability (**QA-8**), and maintains low user-facing latency (**QA-1**). Aligns with cloud-native principles (**CON-6**) via managed Kafka services.  
  - **Alternatives considered**: Transactional outbox with polling publisher—rejected due to higher implementation complexity and weaker operational visibility compared to Kafka.

- **Decision**: Enforce idempotency in external pushes using a unique `eventId` as an idempotency key.  
  - **Rationale**: Prevents duplicate price updates during retries, which is essential for correctness and **QA-2** (reliability). Supported by REST-based external systems that can honor idempotency keys (implied by **CON-5** allowing REST APIs).  
  - **Alternatives considered**: Relying on Channel Management System deduplication—rejected because external system behavior is not guaranteed per prior knowledge; idempotency must be enforced by HPS.

- **Decision**: Add a `/health` endpoint that reports on internal component status (Kafka producer, database, external adapter).  
  - **Rationale**: Enables cloud load balancers to exclude unhealthy instances, directly supporting the 99.9% uptime SLA (**QA-3**) and cloud-native deployment (**CON-6**).  
  - **Alternatives considered**: No explicit health endpoint—rejected because it would prevent automated failover, violating **QA-3**.

- **Decision**: Keep the Kafka consumer within the same monolithic process (not a separate service).  
  - **Rationale**: Simplifies deployment and monitoring for the MVP (**CON-4**), avoids inter-service coordination, and is sufficient given current scale. Maintains alignment with the monolithic structure while gaining Kafka’s reliability benefits.  
  - **Alternatives considered**: Deploying consumer as a separate microservice—rejected as unnecessary complexity at this stage and inconsistent with Iteration 1’s monolith decision.

## ADD Step 7

1. Coverage check

| Driver ID | Coverage Status | Justification |
|----------|------------------|--------------|
| QA-2 | **Fully addressed** | Kafka-based durable event publishing, idempotent pushes, and retry logic ensure 100% eventual delivery of price changes, satisfying the reliability requirement. |
| QA-3 | **Fully addressed** | Health endpoint enables cloud load balancer integration for automatic failover; stateless monolith design supports redundancy—sufficient to meet 99.9% uptime SLA in cloud environments. |
| QA-8 | **Fully addressed** | Structured metrics and logs are emitted at every stage of price publication (event publish, consume, push, success/failure), enabling 100% measurement collection as required. |
| CON-6 | **Partially addressed** | Cloud-native patterns (managed Kafka, health probes) are used, but full operationalization (e.g., auto-scaling policies, managed database) depends on infrastructure setup outside architecture scope. |
| CRN-2 | **Fully addressed** | Kafka is explicitly integrated per team expertise, fulfilling the concern about leveraging known technologies. |
| QA-1 | **Fully addressed** | User-facing latency remains low (<100 ms) because Kafka publish is fast and external push is asynchronous; performance is decoupled from reliability mechanisms. |

2. Risks / open issues introduced by this iteration's decisions  

- **Kafka operational dependency**: Introducing Kafka adds a new external dependency; if Kafka is unavailable during price confirmation, the system cannot publish events, potentially blocking user workflows unless fallbacks are added (not currently designed).  
- **Consumer lag under load**: If the Kafka consumer falls behind during traffic spikes, price updates may be delayed—violating business expectations even if technically “eventually consistent.” No backpressure or scaling mechanism for the consumer is specified.  
- **Dead-letter handling ambiguity**: Failed events are logged, but no automated replay mechanism is defined, placing operational burden on staff to recover from persistent failures—could erode **QA-2** in practice.  
- **Monolith resource contention**: Running the Kafka consumer in the same process as the API may lead to thread pool exhaustion or GC pressure under high load, affecting both query latency (**QA-1**) and publication throughput.

3. Recommendation on whether further iterations are needed and what they should focus on  

**Yes, one final iteration is needed.**  

- **Iteration 4** should focus on **development and operations concerns**, specifically:  
  - Externalizing configuration for environment portability (**QA-7**, **CON-4**).  
  - Formalizing testability via dependency injection and mockable interfaces (**QA-9**).  
  - Preparing for alternate protocols (e.g., gRPC) by abstracting the query API layer (**QA-6**, **CON-5**).  
  - Documenting deployment runbooks and integrating with CI/CD pipelines (**CRN-5**).  
  - Addressing the above risks through operational safeguards (e.g., consumer scaling, dead-letter replay).  

This will ensure the architecture is not only functionally and operationally sound but also maintainable and evolvable beyond the initial release.

