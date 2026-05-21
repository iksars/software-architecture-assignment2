package com.example.addagent.log;

import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.OffsetDateTime;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

@Component
public class ConversationLogger {

    private static final Logger log = LoggerFactory.getLogger(ConversationLogger.class);

    private final ObjectMapper mapper = new ObjectMapper()
            .registerModule(new JavaTimeModule())
            .setSerializationInclusion(JsonInclude.Include.NON_NULL)
            .disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);

    private final AtomicInteger turnCounter = new AtomicInteger(0);
    private final AtomicLong totalPromptTokens = new AtomicLong(0);
    private final AtomicLong totalCompletionTokens = new AtomicLong(0);
    private final OffsetDateTime startedAt = OffsetDateTime.now();

    private final Path logPath;

    public ConversationLogger(@Value("${add-agent.log-file:./output/conversation-log.jsonl}") String logFile) {
        this.logPath = Path.of(logFile);
        try {
            if (logPath.getParent() != null) {
                Files.createDirectories(logPath.getParent());
            }
            Files.writeString(logPath, "", StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING);
        } catch (IOException e) {
            throw new IllegalStateException("Cannot init log file: " + logPath, e);
        }
    }

    public int nextTurn() {
        return turnCounter.incrementAndGet();
    }

    public synchronized void record(int iteration, int step, String phase, String role,
                                    String content, Long promptTokens, Long completionTokens) {
        Map<String, Object> entry = new LinkedHashMap<>();
        entry.put("ts", OffsetDateTime.now().toString());
        entry.put("turn", turnCounter.get());
        entry.put("iter", iteration);
        entry.put("step", step);
        entry.put("phase", phase);
        entry.put("role", role);
        entry.put("content", content);
        if (promptTokens != null || completionTokens != null) {
            Map<String, Long> usage = new LinkedHashMap<>();
            usage.put("prompt", promptTokens == null ? 0 : promptTokens);
            usage.put("completion", completionTokens == null ? 0 : completionTokens);
            entry.put("usage", usage);
            if (promptTokens != null) totalPromptTokens.addAndGet(promptTokens);
            if (completionTokens != null) totalCompletionTokens.addAndGet(completionTokens);
        }
        try {
            String line = mapper.writeValueAsString(entry) + System.lineSeparator();
            Files.writeString(logPath, line, StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException e) {
            log.warn("Failed to append log entry", e);
        }
    }

    public void writeSummary(Path summaryPath) {
        OffsetDateTime endedAt = OffsetDateTime.now();
        long durationMin = java.time.Duration.between(startedAt, endedAt).toMinutes();
        String summary = """
                # Interaction Cost Summary

                | Metric | Value |
                | --- | --- |
                | Number of Human Interactions (turns) | %d |
                | Token Consumption — prompt (K tokens) | %.2f |
                | Token Consumption — completion (K tokens) | %.2f |
                | Token Consumption — total (K tokens) | %.2f |
                | Started At | %s |
                | Ended At | %s |
                | Time Cost (min) | %d |
                """.formatted(
                turnCounter.get(),
                totalPromptTokens.get() / 1000.0,
                totalCompletionTokens.get() / 1000.0,
                (totalPromptTokens.get() + totalCompletionTokens.get()) / 1000.0,
                startedAt, endedAt, durationMin);
        try {
            if (summaryPath.getParent() != null) {
                Files.createDirectories(summaryPath.getParent());
            }
            Files.writeString(summaryPath, summary, StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.TRUNCATE_EXISTING);
        } catch (IOException e) {
            log.warn("Failed to write summary", e);
        }
    }
}
