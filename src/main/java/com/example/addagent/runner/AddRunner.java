package com.example.addagent.runner;

import com.example.addagent.workflow.IterationOrchestrator;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.stereotype.Component;

@Component
public class AddRunner implements CommandLineRunner {

    private static final Logger log = LoggerFactory.getLogger(AddRunner.class);

    private final IterationOrchestrator orchestrator;

    public AddRunner(IterationOrchestrator orchestrator) {
        this.orchestrator = orchestrator;
    }

    @Override
    public void run(String... args) throws Exception {
        log.info("Starting ADD 3.0 single-agent run for the Hotel Pricing System...");
        orchestrator.runAll();
        log.info("ADD 3.0 single-agent run finished.");
    }
}
