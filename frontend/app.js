const { useCallback, useEffect, useMemo, useRef, useState } = React;

const SpeechRecognitionApi =
  window.SpeechRecognition || window.webkitSpeechRecognition || null;

const quickActions = [
  ["Lockdown", "lock screen"],
  ["Battery", "what is battery status"],
  ["System Info", "what is system information"],
  ["Diagnostic", "help"],
  ["Web Search", "search latest AI news"],
  ["Screenshot", "take a screenshot"],
];

const examples = [
  "what is generative AI?",
  "what is retrieval augmented generation?",
  "remember my favorite IDE is VS Code",
  "what is my favorite IDE",
  "create a folder named Projects",
];

const gestureCommands = {
  up: "take a screenshot",
  down: "help",
  left: "open chrome",
  right: "search latest AI news",
  double: "listen",
};

function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      name: "Assistant",
      text: "Ready. Say hey assistant, type a command, or use a gesture on my face.",
    },
  ]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [status, setStatus] = useState({ aiMode: "Loading", safety: "On" });
  const [memory, setMemory] = useState([]);
  const [lastIntent, setLastIntent] = useState("No command yet");
  const [commandCount, setCommandCount] = useState(0);
  const [listening, setListening] = useState(false);
  const [wakeMode, setWakeMode] = useState(false);
  const [speakReplies, setSpeakReplies] = useState(true);
  const [autoStartup, setAutoStartup] = useState(true);
  const [transcript, setTranscript] = useState("");
  const [robotMood, setRobotMood] = useState("idle");
  const chatRef = useRef(null);
  const recognitionRef = useRef(null);
  const listenModeRef = useRef("command");

  const voiceSupported = Boolean(SpeechRecognitionApi);

  useEffect(() => {
    fetch("/api/status")
      .then((response) => response.json())
      .then((payload) => {
        setStatus(payload.status || status);
        setMemory(payload.memory || []);
      })
      .catch(() => setError("Could not connect to the assistant server."));
  }, []);

  useEffect(() => {
    if (chatRef.current) {
      chatRef.current.scrollTop = chatRef.current.scrollHeight;
    }
  }, [messages]);

  useEffect(() => {
    setRobotMood(busy ? "thinking" : listening ? "listening" : "idle");
  }, [busy, listening]);

  useEffect(() => {
    if (!voiceSupported) return;

    const recognition = new SpeechRecognitionApi();
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.lang = "en-US";

    recognition.onstart = () => {
      setListening(true);
      setError("");
      setTranscript(listenModeRef.current === "wake" ? "Waiting for hey assistant..." : "Listening...");
    };

    recognition.onresult = (event) => {
      let interim = "";
      let finalText = "";
      for (let index = event.resultIndex; index < event.results.length; index += 1) {
        const phrase = event.results[index][0].transcript.trim();
        if (event.results[index].isFinal) finalText += `${phrase} `;
        else interim += `${phrase} `;
      }
      setTranscript((finalText || interim).trim());
      if (finalText.trim()) {
        handleVoiceResult(finalText.trim());
      }
    };

    recognition.onerror = (event) => {
      setListening(false);
      setTranscript("");
      if (event.error !== "no-speech" && event.error !== "aborted") {
        setError(`Voice input failed: ${event.error}`);
      }
      restartWakeListener();
    };

    recognition.onend = () => {
      setListening(false);
      if (wakeMode && listenModeRef.current === "wake") {
        window.setTimeout(() => startWakeListening(), 250);
      }
    };

    recognitionRef.current = recognition;

    return () => {
      recognition.abort();
      recognitionRef.current = null;
    };
  }, [voiceSupported, wakeMode]);

  const metrics = useMemo(
    () => [
      ["AI Mode", status.aiMode || "Offline AI", "#0f766e"],
      ["Commands", String(commandCount), "#2563eb"],
      ["Memory", String(memory.length), "#ca8a04"],
      ["Safety", status.safety || "On", "#dc2626"],
    ],
    [status, commandCount, memory.length]
  );

  function speak(text) {
    if (!speakReplies || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.96;
    utterance.pitch = 0.9;
    utterance.onstart = () => setRobotMood("speaking");
    utterance.onend = () => setRobotMood("idle");
    window.speechSynthesis.speak(utterance);
  }

  async function sendCommand(text, source = "typed") {
    const command = text.trim();
    if (!command || busy) return;
    setInput("");
    setBusy(true);
    setError("");
    setTranscript("");
    setMessages((items) => [...items, { role: "user", name: source === "gesture" ? "Gesture" : "You", text: command }]);

    try {
      const response = await fetch("/api/command", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: command }),
      });
      const payload = await response.json();
      if (!response.ok) {
        throw new Error(payload.error || "Command failed.");
      }
      setMessages((items) => [
        ...items,
        { role: "assistant", name: "Assistant", text: payload.text },
      ]);
      setCommandCount((count) => count + 1);
      setMemory(payload.memory || []);
      setStatus(payload.status || status);
      speak(payload.text || "");
      if (payload.intent) {
        setLastIntent(`${payload.intent.type} | ${payload.intent.action} ${payload.intent.target || ""}`.trim());
      }
    } catch (err) {
      setError(err.message);
      setMessages((items) => [
        ...items,
        { role: "assistant", name: "Assistant", text: `Command failed: ${err.message}` },
      ]);
    } finally {
      setBusy(false);
    }
  }

  function submit(event) {
    event.preventDefault();
    sendCommand(input);
  }

  function normalizeHeardText(text) {
    return text.toLowerCase().replace(/[.,!?]/g, "").replace(/\s+/g, " ").trim();
  }

  function handleVoiceResult(text) {
    const heard = normalizeHeardText(text);
    if (listenModeRef.current === "wake") {
      const wakeWords = ["hey assistant", "hello assistant", "hi assistant", "hey ai", "hey jarvis", "hey"];
      const matchedWake = wakeWords.find((wake) => heard === wake || heard.startsWith(`${wake} `));
      if (!matchedWake) return;
      const command = heard.replace(matchedWake, "").trim();
      if (command) {
        sendCommand(command, "voice");
      } else {
        startCommandListening();
      }
      return;
    }
    sendCommand(text, "voice");
  }

  function startRecognition(mode) {
    if (!recognitionRef.current || busy) return;
    listenModeRef.current = mode;
    try {
      recognitionRef.current.abort();
      recognitionRef.current.start();
    } catch (_err) {
      window.setTimeout(() => {
        try {
          recognitionRef.current && recognitionRef.current.start();
        } catch (_retryErr) {
          setError("Voice recognizer is already starting. Try again in a moment.");
        }
      }, 200);
    }
  }

  function startCommandListening() {
    startRecognition("command");
  }

  function startWakeListening() {
    if (!wakeMode) return;
    startRecognition("wake");
  }

  function restartWakeListener() {
    if (wakeMode) {
      window.setTimeout(() => startWakeListening(), 400);
    }
  }

  function toggleWakeMode() {
    if (!voiceSupported) {
      setError("This browser does not support speech recognition. Try Chrome or Edge.");
      return;
    }
    setWakeMode((enabled) => {
      const next = !enabled;
      if (next) {
        window.setTimeout(() => startRecognition("wake"), 100);
      } else if (recognitionRef.current) {
        recognitionRef.current.abort();
        setTranscript("");
      }
      return next;
    });
  }

  const handleGesture = useCallback((gesture) => {
    const command = gestureCommands[gesture];
    if (!command) return;
    if (command === "listen") {
      startCommandListening();
      return;
    }
    sendCommand(command, "gesture");
  }, [busy]);

  return React.createElement(
    "div",
    { className: "app" },
    React.createElement(
      "main",
      { className: "main" },
      React.createElement(
        "section",
        { className: "jarvis-console" },
        React.createElement(
          "header",
          { className: "jarvis-topbar" },
          React.createElement("button", { className: "menu-chip", title: "Assistant menu" }, "<>"),
          React.createElement("h1", null, "Jarvix Personal AI"),
          React.createElement(
            "label",
            { className: "startup-toggle" },
            React.createElement("span", null, "Auto Startup"),
            React.createElement("input", {
              type: "checkbox",
              checked: autoStartup,
              onChange: () => setAutoStartup((value) => !value),
            }),
            React.createElement("i", null)
          )
        ),
        React.createElement(
          "div",
          { className: "jarvis-grid" },
          React.createElement(ActionColumn, { side: "left", actions: quickActions.slice(0, 3), sendCommand }),
          React.createElement(
            "div",
            { className: "core-stage" },
            React.createElement(RobotFace, {
              mood: robotMood,
              listening,
              transcript,
              wakeMode,
              onGesture: handleGesture,
            }),
            React.createElement(VoicePanel, {
              voiceSupported,
              listening,
              wakeMode,
              speakReplies,
              transcript,
              onListen: startCommandListening,
              onWakeToggle: toggleWakeMode,
              onSpeakToggle: () => setSpeakReplies((value) => !value),
            })
          ),
          React.createElement(ActionColumn, { side: "right", actions: quickActions.slice(3), sendCommand })
        ),
        React.createElement(
          "div",
          { className: "mini-console" },
          React.createElement("span", { className: busy ? "dot active" : "dot" }),
          React.createElement("strong", null, busy ? "Processing" : listening ? "Listening" : "Stopped"),
          React.createElement("p", null, messages[messages.length - 1]?.text || "Ready")
        )
      ),
      React.createElement(
        "form",
        { className: "composer", onSubmit: submit },
        React.createElement("input", {
          value: input,
          onChange: (event) => setInput(event.target.value),
          placeholder: "Type a command, question, or confirmation...",
          autoFocus: true,
        }),
        React.createElement("button", { disabled: busy }, busy ? "Working" : "Send")
      ),
      error ? React.createElement("div", { className: "error" }, error) : null
    )
  );
}

function ActionColumn({ side, actions, sendCommand }) {
  return React.createElement(
    "div",
    { className: `action-column ${side}` },
    actions.map(([label, command]) =>
      React.createElement("button", { key: label, onClick: () => sendCommand(command) }, label)
    )
  );
}

function RobotFace({ mood, listening, transcript, wakeMode, onGesture }) {
  const startRef = useRef(null);

  function pointerDown(event) {
    startRef.current = { x: event.clientX, y: event.clientY, time: Date.now() };
  }

  function pointerUp(event) {
    if (!startRef.current) return;
    const dx = event.clientX - startRef.current.x;
    const dy = event.clientY - startRef.current.y;
    const distance = Math.max(Math.abs(dx), Math.abs(dy));
    startRef.current = null;
    if (distance < 36) return;
    if (Math.abs(dx) > Math.abs(dy)) {
      onGesture(dx > 0 ? "right" : "left");
    } else {
      onGesture(dy > 0 ? "down" : "up");
    }
  }

  return React.createElement(
    "div",
    {
      className: `robot-shell ${mood}`,
      onPointerDown: pointerDown,
      onPointerUp: pointerUp,
      onDoubleClick: () => onGesture("double"),
      title: "Swipe or double-click for gesture commands",
    },
    React.createElement(
      "div",
      { className: "robot-face" },
      React.createElement("img", {
        src: "/assets/assistant-face.jpeg",
        alt: "AI assistant face",
        draggable: false,
      }),
      React.createElement("div", { className: "face-scan" })
    ),
    React.createElement("div", { className: "reactor-core" }, "JARVIX"),
    React.createElement(
      "div",
      { className: "robot-status" },
      React.createElement("strong", null, listening ? "Ask me now" : mood === "thinking" ? "Thinking" : mood === "speaking" ? "Answering" : "Hey, I am listening"),
      React.createElement("span", null, transcript || (wakeMode ? "Say hey assistant" : "Click Mic or double tap my face"))
    )
  );
}

function VoicePanel({ voiceSupported, listening, wakeMode, speakReplies, transcript, onListen, onWakeToggle, onSpeakToggle }) {
  return React.createElement(
    "div",
    { className: "voice-panel" },
    React.createElement("h3", null, "Code Red"),
    React.createElement(
      "div",
      { className: "voice-actions" },
      React.createElement("button", { onClick: onListen, disabled: !voiceSupported || listening, className: "mic-orb" }, listening ? "Listening" : "Mic"),
      React.createElement("button", { onClick: onWakeToggle, disabled: !voiceSupported, className: wakeMode ? "active" : "" }, wakeMode ? "Wake On" : "Wake Off"),
      React.createElement("button", { onClick: onSpeakToggle, className: speakReplies ? "active" : "" }, speakReplies ? "Voice On" : "Voice Off")
    ),
    React.createElement(
      "div",
      { className: "voice-note" },
      voiceSupported
        ? transcript || "Allow microphone access, then speak after the face changes to listening."
        : "Speech recognition is not available in this browser. Chrome or Edge works best."
    )
  );
}

function ChatPanel({ messages, chatRef }) {
  return React.createElement(
    "div",
    { className: "panel chat-panel" },
    React.createElement(
      "div",
      { className: "panel-head" },
      React.createElement("h3", null, "Command History"),
      React.createElement("span", { className: "hint" }, "Live assistant responses")
    ),
    React.createElement(
      "div",
      { className: "chat", ref: chatRef },
      messages.map((message, index) =>
        React.createElement(
          "div",
          { className: `message ${message.role}`, key: `${message.role}-${index}` },
          React.createElement("div", { className: "message-name" }, message.name),
          React.createElement("div", { className: "bubble" }, message.text)
        )
      )
    )
  );
}

function SidePanel({ memory, lastIntent, sendCommand }) {
  return React.createElement(
    "div",
    { className: "panel side-panel" },
    React.createElement(
      "div",
      { className: "panel-head" },
      React.createElement("h3", null, "Assistant State")
    ),
    React.createElement("div", { className: "intent-box" }, lastIntent),
    React.createElement(
      "div",
      null,
      React.createElement(
        "div",
        { className: "panel-head" },
        React.createElement("h3", null, "Memory"),
        React.createElement("span", { className: "hint" }, `${memory.length} saved`)
      ),
      React.createElement(
        "div",
        { className: "memory-list" },
        memory.length
          ? memory.map((item) =>
              React.createElement(
                "div",
                { className: "memory-item", key: item.key },
                React.createElement("strong", null, item.key),
                React.createElement("span", null, item.value)
              )
            )
          : React.createElement("span", { className: "hint" }, "No saved memories yet")
      ),
      React.createElement(
        "div",
        { className: "panel-head" },
        React.createElement("h3", null, "Try These")
      ),
      React.createElement(
        "div",
        { className: "examples" },
        examples.map((command) =>
          React.createElement("button", { key: command, onClick: () => sendCommand(command) }, command)
        )
      )
    )
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(React.createElement(App));
