package com.example.addagent.prompt;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.Resource;
import org.springframework.stereotype.Component;
import org.springframework.util.StreamUtils;

import java.io.IOException;
import java.nio.charset.StandardCharsets;

@Component
public class SystemPromptBuilder {

    @Value("classpath:prompts/add_method.md")
    private Resource addMethodResource;

    @Value("classpath:prompts/case_hotel_pricing.md")
    private Resource caseResource;

    @Value("classpath:prompts/role_prompt.md")
    private Resource roleResource;

    private String cached;

    public synchronized String build() {
        if (cached != null) {
            return cached;
        }
        try {
            String addMethod = read(addMethodResource);
            String caseStudy = read(caseResource);
            String role = read(roleResource);

            cached = """
                    # SYSTEM INSTRUCTIONS FOR THE ADD 3.0 SINGLE-AGENT

                    The following sections are the ONLY prior knowledge you may use. Anything not stated here is considered "external knowledge" and is forbidden.

                    ============================================================
                    PART 1 — ROLE PROMPT
                    ============================================================
                    %s

                    ============================================================
                    PART 2 — PRIOR KNOWLEDGE: ADD 3.0 METHOD
                    ============================================================
                    %s

                    ============================================================
                    PART 3 — PRIOR KNOWLEDGE: HOTEL PRICING SYSTEM (CASE STUDY)
                    ============================================================
                    %s

                    ============================================================
                    END OF SYSTEM INSTRUCTIONS
                    ============================================================
                    """.formatted(role, addMethod, caseStudy);
            return cached;
        } catch (IOException e) {
            throw new IllegalStateException("Cannot load prior-knowledge resources", e);
        }
    }

    private static String read(Resource r) throws IOException {
        try (var in = r.getInputStream()) {
            return StreamUtils.copyToString(in, StandardCharsets.UTF_8);
        }
    }
}
