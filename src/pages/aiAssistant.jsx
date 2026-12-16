
import { useState, useRef, useEffect } from "react";
import {
  Bot,
  Send,
  Plus,
  Sparkles,
  User,
  Trash2,
  MessageCircle,
  Droplet
} from "lucide-react";

const suggestions = [
  "Which blood groups are running low?",
  "Summarize the upcoming blood demand forecast.",
  "Which blood units are approaching expiry?",
  "Explain how SHAP predictions work."
];

const initialMessage = {
  role: "assistant",
  text: "Hello! I'm HemoMW AI Assistant. I can help you understand blood inventory, emergency requests, demand forecasts and donor screening information. How can I help you today?"
};

export default function AIAssistant() {
  const [messages, setMessages] = useState([initialMessage]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = (text = input) => {
    const question = text.trim();

    if (!question || loading) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", text: question }
    ]);

    setInput("");
    setLoading(true);

    // Temporary frontend demonstration response.
    setTimeout(() => {
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          text: "I'm currently running in demonstration mode. Once connected to the HemoMW backend and AI service, I'll be able to answer this question using authorized blood-bank data. Please verify important inventory and donor information with the relevant staff records."
        }
      ]);
      setLoading(false);
    }, 900);
  };

  const clearChat = () => {
    setMessages([initialMessage]);
    setInput("");
    setLoading(false);
  };

  return (
    <div className="page-container ai-assistant-page">

      <div className="page-header">
        <div>
          <h1>AI Assistant</h1>
          <p>Your intelligent assistant for blood-bank operations.</p>
        </div>
      </div>

      <div className="chat-container">

        <div className="chat-header">
          <div className="chat-brand">
            <div className="chat-brand-icon">
              <Bot size={24} />
            </div>
            <div>
              <h3>HemoMW Assistant</h3>
              <span>
                <span className="online-dot"></span>
                Ready to assist
              </span>
            </div>
          </div>

          <button
            className="clear-chat-button"
            onClick={clearChat}
            title="Clear conversation"
          >
            <Trash2 size={17} />
            <span>Clear Chat</span>
          </button>
        </div>

        <div className="chat-messages">

          {messages.length === 1 && (
            <div className="chat-welcome">
              <div className="welcome-bot-icon">
                <Sparkles size={30} />
              </div>

              <h2>How can I help you today?</h2>
              <p>
                Ask me about inventory, donor screening,
                emergency requests or demand forecasting.
              </p>

              <div className="suggestion-grid">
                {suggestions.map((suggestion, index) => (
                  <button
                    key={index}
                    className="suggestion-button"
                    onClick={() => sendMessage(suggestion)}
                  >
                    <MessageCircle size={16} />
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`chat-message ${message.role}`}
            >
              <div className="message-avatar">
                {message.role === "assistant" ? (
                  <Bot size={18} />
                ) : (
                  <User size={18} />
                )}
              </div>

              <div className="message-content">
                <span className="message-sender">
                  {message.role === "assistant"
                    ? "HemoMW Assistant"
                    : "You"}
                </span>
                <p>{message.text}</p>
              </div>
            </div>
          ))}

          {loading && (
            <div className="chat-message assistant">
              <div className="message-avatar">
                <Bot size={18} />
              </div>
              <div className="message-content">
                <span className="message-sender">
                  HemoMW Assistant
                </span>
                <p className="typing-text">Preparing response...</p>
              </div>
            </div>
          )}

          <div ref={bottomRef} />
        </div>

        <div className="chat-input-area">
          <div className="chat-input-wrapper">
            <input
              type="text"
              placeholder="Ask HemoMW Assistant something..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Enter") sendMessage();
              }}
            />

            <button
              className="send-message-button"
              onClick={() => sendMessage()}
              disabled={!input.trim() || loading}
              title="Send message"
            >
              <Send size={19} />
            </button>
          </div>

          <p className="chat-footer-note">
            <Droplet size={13} />
            AI responses are for staff assistance and do not replace
            professional medical decisions.
          </p>
        </div>

      </div>
    </div>
  );
}
