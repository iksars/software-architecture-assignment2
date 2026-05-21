package com.example.addagent.agent;

import com.example.addagent.log.ConversationLogger;
import com.example.addagent.prompt.SystemPromptBuilder;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.ai.chat.messages.AssistantMessage;
import org.springframework.ai.chat.messages.Message;
import org.springframework.ai.chat.messages.SystemMessage;
import org.springframework.ai.chat.messages.UserMessage;
import org.springframework.ai.chat.metadata.Usage;
import org.springframework.ai.chat.model.ChatModel;
import org.springframework.ai.chat.model.ChatResponse;
import org.springframework.ai.chat.prompt.Prompt;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.util.ArrayList;
import java.util.List;

/**
 * 单 Agent 实现：负责针对每个 ADD Step 执行 "draft → critique → revise" 的自反思流程。
 * 同一次 run() 内复用一个会话历史，跨 run() 之间也保留历史以便后续迭代引用前序产物。
 */
@Component
public class AddSingleAgent {

    private static final Logger log = LoggerFactory.getLogger(AddSingleAgent.class);

    private final ChatModel chatModel;
    private final SystemPromptBuilder systemPromptBuilder;
    private final ConversationLogger conversationLogger;

    @Value("${add-agent.reflection.enabled:true}")
    private boolean reflectionEnabled;

    @Value("${add-agent.reflection.max-revise-rounds:1}")
    private int maxReviseRounds;

    private final List<Message> history = new ArrayList<>();

    public AddSingleAgent(ChatModel chatModel,
                          SystemPromptBuilder systemPromptBuilder,
                          ConversationLogger conversationLogger) {
        this.chatModel = chatModel;
        this.systemPromptBuilder = systemPromptBuilder;
        this.conversationLogger = conversationLogger;
    }

    /**
     * 针对一个 ADD Step 运行完整的 draft → critique → revise 流程。
     *
     * @param iteration   当前迭代号 (1..4)
     * @param step        当前 ADD step (1..7)
     * @param instruction Orchestrator 给 Agent 的具体步骤指令
     * @return 该 Step 的最终产物
     */
    public String runStep(int iteration, int step, String instruction) {
        log.info("[iter {} / step {}] >>> START", iteration, step);

        String draft = chat(iteration, step, "draft", instruction);

        if (!reflectionEnabled) {
            return draft;
        }

        String critiquePrompt = """
                Now perform self-reflection on the assistant message you just produced for ADD Step %d in Iteration %d.
                Apply the Self-Reflection Protocol defined in your role prompt.
                If the output is fully acceptable, reply with exactly the token: NO_ISSUE
                Otherwise list the issues as a numbered list. Do NOT rewrite the answer in this turn.
                """.formatted(step, iteration);
        String critique = chat(iteration, step, "critique", critiquePrompt);

        String finalAnswer = draft;
        int rounds = 0;
        while (!critique.contains("NO_ISSUE") && rounds < maxReviseRounds) {
            rounds++;
            String revisePrompt = """
                    Revise your previous answer for ADD Step %d in Iteration %d so that ALL issues you just listed are fixed.
                    Keep all other content that was correct.
                    Output the full revised answer in the same structure as the original (do NOT only output a diff).
                    """.formatted(step, iteration);
            finalAnswer = chat(iteration, step, "revise-" + rounds, revisePrompt);

            if (rounds < maxReviseRounds) {
                critique = chat(iteration, step, "critique-" + rounds, critiquePrompt);
            }
        }

        log.info("[iter {} / step {}] <<< DONE (revise rounds={})", iteration, step, rounds);
        return finalAnswer;
    }

    private String chat(int iteration, int step, String phase, String userContent) {
        conversationLogger.nextTurn();
        conversationLogger.record(iteration, step, phase, "user", userContent, null, null);

        List<Message> messages = new ArrayList<>();
        messages.add(new SystemMessage(systemPromptBuilder.build()));
        messages.addAll(history);
        UserMessage um = new UserMessage(userContent);
        messages.add(um);

        ChatResponse response = chatModel.call(new Prompt(messages));
        String assistantText = response.getResult().getOutput().getContent();

        Long promptTokens = null;
        Long completionTokens = null;
        if (response.getMetadata() != null && response.getMetadata().getUsage() != null) {
            Usage usage = response.getMetadata().getUsage();
            promptTokens = toLong(usage.getPromptTokens());
            completionTokens = toLong(usage.getGenerationTokens());
        }
        conversationLogger.record(iteration, step, phase, "assistant", assistantText, promptTokens, completionTokens);

        history.add(um);
        history.add(new AssistantMessage(assistantText));
        return assistantText;
    }

    private static Long toLong(Object n) {
        if (n == null) return null;
        if (n instanceof Number num) return num.longValue();
        try {
            return Long.parseLong(n.toString());
        } catch (NumberFormatException e) {
            return null;
        }
    }
}
