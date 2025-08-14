import React, { useState } from "react";
import "./App.css";
import { callLlm } from "./utils/llm";
import { v4 as uuidv4 } from "uuid";

function App() {
  const [messages, setMessages] = useState([
    { sender: "bot", text: "Hello! How can I help you today?" },
  ]);
  const [input, setInput] = useState("");
  const [user_id] = useState(uuidv4());

  const handleSend = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    setMessages([
      ...messages,
      { sender: "user", text: input },
      { sender: "bot", text: "Loading..." },
    ]);
    // Simulate bot reply
    const content = await callLlm(input, user_id);

    setMessages((msgs) => [
      ...msgs.filter(
        (msg) => !(msg.sender === "bot" && msg.text === "Loading...")
      ),
      { sender: "bot", text: content },
    ]);
    setInput("");
  };

  return (
    <div style={{ display: "flex", height: "100vh" }}>
      <div style={{ flex: 1, borderRight: "1px solid #eee" }}>
        <iframe
          title="Preview"
          src="https://example.com"
          style={{ width: "100%", height: "100%", border: "none" }}
        />
      </div>

      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          background: "#f9f9f9",
        }}
      >
        <div style={{ flex: 1, overflowY: "auto", padding: 16 }}>
          {messages.map((msg, idx) => (
            <div
              key={idx}
              style={{
                textAlign: msg.sender === "user" ? "right" : "left",
                margin: "8px 0",
              }}
            >
              <span
                style={{
                  display: "inline-block",
                  background: msg.sender === "user" ? "#007bff" : "#e5e5ea",
                  color: msg.sender === "user" ? "#fff" : "#222",
                  borderRadius: 16,
                  padding: "8px 16px",
                  maxWidth: "70%",
                  wordBreak: "break-word",
                }}
              >
                {msg.text}
              </span>
            </div>
          ))}
        </div>

        <form
          onSubmit={handleSend}
          style={{ display: "flex", padding: 16, borderTop: "1px solid #eee" }}
        >
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Type your message..."
            style={{
              flex: 1,
              padding: 8,
              borderRadius: 8,
              border: "1px solid #ccc",
            }}
          />

          <button
            type="submit"
            style={{
              marginLeft: 8,
              padding: "8px 16px",
              borderRadius: 8,
              border: "none",
              background: "#007bff",
              color: "#fff",
            }}
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;
