package com.example.addagent.workflow;

import com.example.addagent.agent.AddSingleAgent;
import com.example.addagent.log.ConversationLogger;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * 4 轮迭代 × 7 个 Step 的工作流编排。
 * Iteration 1 跑 Step 1..7；Iteration 2/3/4 跑 Step 2..7（按 ADD 3.0）。
 */
@Component
public class IterationOrchestrator {

    private static final Logger log = LoggerFactory.getLogger(IterationOrchestrator.class);

    private static final List<String> ITERATION_TITLES = List.of(
            "Establishing an Overall System Structure",
            "Identifying Structures to Support Primary Functionality",
            "Addressing Reliability and Availability Quality Attributes",
            "Addressing Development and Operations"
    );

    private final AddSingleAgent agent;
    private final ConversationLogger conversationLogger;

    @Value("${add-agent.output-dir:./output}")
    private String outputDir;

    public IterationOrchestrator(AddSingleAgent agent, ConversationLogger conversationLogger) {
        this.agent = agent;
        this.conversationLogger = conversationLogger;
    }

    public void runAll() throws IOException {
        Path dir = Path.of(outputDir);
        Files.createDirectories(dir);

        for (int iter = 1; iter <= 4; iter++) {
            runIteration(iter, dir);
        }

        conversationLogger.writeSummary(dir.resolve("interaction-cost-summary.md"));
        log.info("All iterations finished. Outputs written to {}", dir.toAbsolutePath());
    }

    private void runIteration(int iter, Path dir) throws IOException {
        String title = ITERATION_TITLES.get(iter - 1);
        log.info("===== ITERATION {} : {} =====", iter, title);

        Map<Integer, String> stepOutputs = new LinkedHashMap<>();

        if (iter == 1) {
            stepOutputs.put(1, agent.runStep(iter, 1, step1Instruction()));
        }
        stepOutputs.put(2, agent.runStep(iter, 2, step2Instruction(iter, title)));
        stepOutputs.put(3, agent.runStep(iter, 3, step3Instruction(iter)));
        stepOutputs.put(4, agent.runStep(iter, 4, step4Instruction(iter)));
        stepOutputs.put(5, agent.runStep(iter, 5, step5Instruction(iter)));
        stepOutputs.put(6, agent.runStep(iter, 6, step6Instruction(iter)));
        stepOutputs.put(7, agent.runStep(iter, 7, step7Instruction(iter, title)));

        writeIterationFile(dir, iter, title, stepOutputs);
    }

    private void writeIterationFile(Path dir, int iter, String title,
                                    Map<Integer, String> stepOutputs) throws IOException {
        StringBuilder sb = new StringBuilder();
        sb.append("# Iteration ").append(iter).append(": ").append(title).append("\n\n");
        for (Map.Entry<Integer, String> e : stepOutputs.entrySet()) {
            sb.append("## ADD Step ").append(e.getKey()).append("\n\n");
            sb.append(e.getValue()).append("\n\n");
        }
        Path file = dir.resolve("iteration-" + iter + ".md");
        Files.writeString(file, sb.toString(), StandardCharsets.UTF_8,
                StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING);
        log.info("Iteration {} output written to {}", iter, file);
    }

    // ---------- Step instructions ---------- //

    private String step1Instruction() {
        return """
                Execute ADD 3.0 Step 1: Review Inputs.

                Review the prior knowledge (Hotel Pricing System case study) and identify which
                items will be considered as architectural drivers. Cite each driver by its ID
                (HPS-x / QA-x / CRN-x / CON-x).

                Required output structure:
                1. Selected Architectural Drivers
                   - Primary functionality drivers (table: ID | Why it is a driver)
                   - Quality attribute drivers (table: ID | Why it is a driver)
                   - Architectural concerns (table: ID | Why it is a driver)
                   - Constraints (table: ID | Why it is a driver)
                2. Items NOT selected as drivers (with brief justification)
                3. A short note on inputs that may evolve in later iterations.
                """;
    }

    private String step2Instruction(int iter, String iterTitle) {
        return """
                Execute ADD 3.0 Step 2 for Iteration %d: "%s".

                Establish the iteration goal and select the SUBSET of drivers (already identified
                in Iteration 1 / Step 1, or implicitly from the prior knowledge if this is iteration 1)
                that this iteration will address.

                Required output structure:
                1. Iteration goal (one paragraph).
                2. Selected drivers for this iteration (table: ID | Type | Why selected for this iteration).
                3. Drivers explicitly deferred to later iterations and the rationale.
                """.formatted(iter, iterTitle);
    }

    private String step3Instruction(int iter) {
        return """
                Execute ADD 3.0 Step 3 for Iteration %d: Choose One or More Elements of the System to Refine.

                Required output structure:
                1. Element(s) selected for refinement.
                2. For each element: whether it is the system itself (greenfield context), an element
                   from a previous iteration, or a newly introduced one. Cite the previous iteration
                   if applicable.
                3. Justification grounded in the drivers selected in Step 2.
                """.formatted(iter);
    }

    private String step4Instruction(int iter) {
        return """
                Execute ADD 3.0 Step 4 for Iteration %d: Choose One or More Design Concepts.

                Required output structure:
                1. Candidate design concepts considered (at least 2 alternatives where reasonable).
                   For each candidate: name, brief description, and how it could satisfy the selected drivers.
                2. The selected design concept(s) for this iteration.
                3. Rationale for the selection, citing the drivers and constraints from prior knowledge.
                4. Alternatives rejected and why.

                Reminder: do NOT introduce technologies, products, or patterns that are not derivable
                from the prior knowledge.
                """.formatted(iter);
    }

    private String step5Instruction(int iter) {
        return """
                Execute ADD 3.0 Step 5 for Iteration %d: Instantiate Architectural Elements,
                Allocate Responsibilities, and Define Interfaces.

                Required output structure:
                1. Instantiated elements (table: Element | Responsibilities | Driver IDs satisfied).
                2. Interfaces / collaborations between elements (table: From | To | Interface | Purpose).
                3. Any data/control flow notes needed to understand how the elements collaborate.
                """.formatted(iter);
    }

    private String step6Instruction(int iter) {
        return """
                Execute ADD 3.0 Step 6 for Iteration %d: Sketch Views and Record Design Decisions.

                Required output structure:
                1. One or more architectural views as Mermaid or PlantUML code blocks
                   (use ```mermaid ... ``` or ```plantuml ... ```). Explain any non-standard symbols.
                2. Recorded design decisions, each as:
                   - Decision: ...
                   - Rationale: ... (cite driver IDs)
                   - Alternatives considered: ...
                """.formatted(iter);
    }

    private String step7Instruction(int iter, String iterTitle) {
        return """
                Execute ADD 3.0 Step 7 for Iteration %d ("%s"): Perform Analysis of Current Design
                and Review Iteration Goal and Achievement of Design Purpose.

                Required output structure:
                1. Coverage check: for each driver selected in Step 2 of this iteration, indicate
                   whether it is fully addressed, partially addressed, or deferred, with justification.
                2. Risks / open issues introduced by this iteration's decisions.
                3. Recommendation on whether further iterations are needed and what they should focus on.
                """.formatted(iter, iterTitle);
    }
}
