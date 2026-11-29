(function () {
    "use strict";

    var log = document.getElementById("chat-log");
    var form = document.getElementById("chat-form");
    var input = document.getElementById("chat-input");
    var escalateButton = document.getElementById("escalate");
    var newButton = document.getElementById("new-conversation");

    if (!log || !form) {
        return;
    }

    var wrapper = document.getElementById("chat-wrapper");
var conversationId = wrapper
    ? parseInt(wrapper.getAttribute("data-conversation-id"), 10)
    : null;

if (!conversationId) {
    return;
}
    var sending = false;

    function scrollToBottom() {
        log.scrollTop = log.scrollHeight;
    }

    function appendMessage(sender, content, meta) {
        var wrapper = document.createElement("div");
        wrapper.className = "msg msg-" + sender;

        var bubble = document.createElement("div");
        bubble.className = "bubble";
        bubble.textContent = content;
        wrapper.appendChild(bubble);

        if (meta) {
            var metaNode = document.createElement("div");
            metaNode.className = "meta";
            metaNode.textContent = meta;
            wrapper.appendChild(metaNode);
        }

        log.appendChild(wrapper);
        scrollToBottom();
    }

    async function postJSON(url, body) {
        var response = await fetch(url, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-Token": window.CSRF_TOKEN
            },
            body: JSON.stringify(body)
        });

        if (response.status === 401) {
            window.location.href = "/login";
            return null;
        }

        var data = await response.json().catch(function () {
            return { error: "Unexpected server response." };
        });

        if (!response.ok) {
            throw new Error(data.error || "Request failed.");
        }
        return data;
    }

    function metaFor(reply) {
        if (reply.confidence === null || reply.confidence === undefined) {
            return "";
        }
        var parts = ["confidence " + Number(reply.confidence).toFixed(2)];
        if (reply.intent_category) {
            parts.push(reply.intent_category);
        }
        return parts.join(" \u00b7 ");
    }

    form.addEventListener("submit", async function (event) {
        event.preventDefault();
        var text = input.value.trim();
        if (!text || sending) {
            return;
        }

        sending = true;
        appendMessage("user", text, "");
        input.value = "";

        try {
            var data = await postJSON("/api/chat/message", {
                conversation_id: conversationId,
                message: text
            });
            if (data) {
                appendMessage("bot", data.reply.content, metaFor(data.reply));
                if (data.fallback) {
                    appendMessage(
                        "bot",
                        "Select \"Talk to a human\" if you would like an agent to review this question.",
                        ""
                    );
                }
            }
        } catch (error) {
            appendMessage("bot", "Error: " + error.message, "");
        } finally {
            sending = false;
            input.focus();
        }
    });

    if (escalateButton) {
        escalateButton.addEventListener("click", async function () {
            try {
                var data = await postJSON("/api/chat/escalate", {
                    conversation_id: conversationId
                });
                if (data) {
                    appendMessage("bot", data.reply.content, metaFor(data.reply));
                }
            } catch (error) {
                appendMessage("bot", "Error: " + error.message, "");
            }
        });
    }

    if (newButton) {
        newButton.addEventListener("click", async function () {
            try {
                var data = await postJSON("/api/chat/new", {});
                if (data) {
                    conversationId = data.conversation_id;
                    log.innerHTML = "";
                    appendMessage("bot", "New conversation started. How can I help you?", "");
                }
            } catch (error) {
                appendMessage("bot", "Error: " + error.message, "");
            }
        });
    }

    scrollToBottom();
    input.focus();
})();