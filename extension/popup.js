"use strict";

const API_BASE_URL = "http://127.0.0.1:8000/api/v1/bd-ml";

const DEAL_API_URL = `${API_BASE_URL}/analyze-deals`;
const GEMINI_API_URL = `${API_BASE_URL}/gemini-analysis`;
const CHAT_API_URL = `${API_BASE_URL}/chat`;

const elements = {
  // Analyze panel
  welcome: document.getElementById("welcome"),
  loading: document.getElementById("loading"),
  error: document.getElementById("error"),
  result: document.getElementById("result"),

  errorMessage: document.getElementById("errorMessage"),

  analyzeBtn: document.getElementById("analyzeBtn"),
  retryBtn: document.getElementById("retryBtn"),
  reanalyzeBtn: document.getElementById("reanalyzeBtn"),

  // Gemini summary
  geminiLoading: document.getElementById("geminiLoading"),
  geminiError: document.getElementById("geminiError"),
  geminiErrorMessage: document.getElementById("geminiErrorMessage"),
  geminiResult: document.getElementById("geminiResult"),
  geminiSummary: document.getElementById("geminiSummary"),
  geminiModel: document.getElementById("geminiModel"),
  geminiRetryBtn: document.getElementById("geminiRetryBtn"),

  // Navigation
  tabButtons: document.querySelectorAll(".tab-btn"),
  tabPanels: document.querySelectorAll(".tab-panel"),

  // Chat
  chatContext: document.getElementById("chatContext"),
  chatContextText: document.getElementById("chatContextText"),
  chatMessages: document.getElementById("chatMessages"),
  chatLoading: document.getElementById("chatLoading"),
  chatError: document.getElementById("chatError"),
  chatForm: document.getElementById("chatForm"),
  chatInput: document.getElementById("chatInput"),
  chatSendBtn: document.getElementById("chatSendBtn"),
  clearChatBtn: document.getElementById("clearChatBtn"),
};

let lastGeminiAnalysisData = null;
let geminiRequestInProgress = false;

// Current analyzed laptop context for Gemini Chat.
let currentLaptopContext = null;

// Conversation history.
let chatHistory = [];
let chatRequestInProgress = false;

// ==========================================
// ANALYZE PANEL NAVIGATION
// ==========================================

function showSection(section) {
  ["welcome", "loading", "error", "result"].forEach((name) => {
    elements[name].classList.toggle("hidden", name !== section);
  });
}

function switchTab(tabId) {
  elements.tabPanels.forEach((panel) => {
    panel.classList.toggle("hidden", panel.id !== tabId);
  });

  elements.tabButtons.forEach((button) => {
    button.classList.toggle("active", button.dataset.tab === tabId);
  });
}

// ==========================================
// COMMON HELPERS
// ==========================================

function formatBDT(value) {
  return new Intl.NumberFormat("en-BD", {
    style: "currency",
    currency: "BDT",
    maximumFractionDigits: 0,
  }).format(value);
}

function getSpecs(laptop) {
  return [
    laptop.processor_model || laptop.processor_family,
    laptop.ram_gb ? `${laptop.ram_gb} GB RAM` : null,
    laptop.storage_gb ? `${laptop.storage_gb} GB Storage` : null,
    laptop.display_size_inches
      ? `${laptop.display_size_inches}" Display`
      : null,
    laptop.display_touchscreen ? "Touchscreen" : null,
    laptop.condition,
  ]
    .filter(Boolean)
    .join(" â€¢ ");
}

// ==========================================
// GET ACTIVE LAPTOP FROM EDGE
// ==========================================

async function getActiveLaptop() {
  const [tab] = await chrome.tabs.query({
    active: true,
    currentWindow: true,
  });

  if (!tab?.id) {
    throw new Error("Active browser tab not found.");
  }

  const supportedSites = [
    {
      name: "Laptop Village",
      pattern: /^https:\/\/laptopvillage\.bd\/product\//i,
    },
    {
      name: "BM Computers",
      pattern: /^https:\/\/www\.bmcomputersbd\.com\/product\//i,
    },
    {
      name: "Mega Buy BD",
      pattern: /^https:\/\/(www\.)?megabuybd\.com\/used-[^/?#]+/i,
    },
  ];

  const matchedSite = supportedSites.find((site) =>
    site.pattern.test(tab.url || ""),
  );

  if (!matchedSite) {
    throw new Error(
      "Please open a supported Laptop Village, BM Computers, or Mega Buy BD product page first.",
    );
  }

  const response = await chrome.tabs.sendMessage(tab.id, {
    type: "PRICEWISE_GET_LAPTOP",
  });

  if (!response?.success || !response.laptop) {
    throw new Error(
      "Laptop data not found. Reload the product page and try again.",
    );
  }

  const laptop = response.laptop;

  if (!laptop.brand || !laptop.model_name) {
    throw new Error("Required laptop information is missing.");
  }

  if (!laptop.asking_price_bdt) {
    throw new Error(
      "The asking price is unavailable on this listing. Price analysis requires a verified listed price.",
    );
  }

  return laptop;
}

// ==========================================
// LAPTOP ANALYSIS
// ==========================================

async function analyzeLaptop() {
  showSection("loading");

  lastGeminiAnalysisData = null;

  try {
    const laptop = await getActiveLaptop();

    const payload = {
      laptops: [
        {
          brand: laptop.brand,
          model_name: laptop.model_name,
          processor_manufacturer: laptop.processor_manufacturer,
          processor_family: laptop.processor_family,
          processor_model: laptop.processor_model,
          processor_generation: laptop.processor_generation,
          ram_gb: laptop.ram_gb,
          storage_gb: laptop.storage_gb,
          condition: laptop.condition,
          display_size_inches: laptop.display_size_inches,
          display_touchscreen: laptop.display_touchscreen,
          asking_price_bdt: laptop.asking_price_bdt,
        },
      ],
    };

    const apiResponse = await fetch(DEAL_API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const data = await apiResponse.json();

    if (!apiResponse.ok) {
      throw new Error(data.detail || "Backend API request failed.");
    }

    const item = data.results?.[0];

    if (!data.success || !item?.success || !item.deal_analysis) {
      throw new Error("No valid deal analysis was returned.");
    }

    // Display ML result immediately.
    displayResult(laptop, item);

    // Prepare grounded data for Gemini.
    lastGeminiAnalysisData = {
      laptop: item.laptop,
      deal_analysis: item.deal_analysis,
      model: item.model,
      dataset_note: data.note,
      currency: data.currency,
    };

    // Save current laptop context for conversational AI.
    currentLaptopContext = lastGeminiAnalysisData;

    // Start a fresh conversation for the newly analyzed laptop.
    resetChat();

    // Update context indicator.
    updateChatContext();

    // Gemini summary runs independently.
    requestGeminiAnalysis(lastGeminiAnalysisData);
  } catch (error) {
    console.error("PriceWise AI:", error);

    elements.errorMessage.textContent = error.message;

    showSection("error");
  }
}

// ==========================================
// DISPLAY ML RESULT
// ==========================================

function displayResult(laptop, item) {
  const deal = item.deal_analysis;

  document.getElementById("laptopName").textContent = laptop.model_name;

  document.getElementById("laptopSpecs").textContent = getSpecs(laptop);

  document.getElementById("askingPrice").textContent = formatBDT(
    deal.asking_price_bdt,
  );

  document.getElementById("predictedPrice").textContent = formatBDT(
    deal.predicted_price_bdt,
  );

  const difference = deal.difference_bdt;
  const percentage = deal.difference_percentage;

  const differencePrefix = difference > 0 ? "+" : "";

  document.getElementById("difference").textContent =
    `${differencePrefix}${formatBDT(difference)} (${differencePrefix}${percentage.toFixed(2)}%)`;

  document.getElementById("modelName").textContent =
    item.model?.name || "Random Forest";

  document.getElementById("trainingRecords").textContent =
    item.model?.training_records ?? "N/A";

  document.getElementById("dealCategory").textContent = deal.category;

  const card = document.getElementById("dealCard");

  card.className = "deal-card";

  if (deal.category === "Good Deal") {
    card.classList.add("good");

    document.getElementById("dealDescription").textContent =
      `The asking price is ${Math.abs(percentage).toFixed(2)}% below the model estimate.`;
  } else if (deal.category === "Fair Price") {
    card.classList.add("fair");

    document.getElementById("dealDescription").textContent =
      "The asking price is within the model's preliminary fair-price range.";
  } else {
    card.classList.add("overpriced");

    document.getElementById("dealDescription").textContent =
      `The asking price is ${percentage.toFixed(2)}% above the model estimate.`;
  }

  resetGeminiSection();

  showSection("result");
}

// ==========================================
// GEMINI DEAL SUMMARY
// ==========================================

function resetGeminiSection() {
  elements.geminiLoading.classList.remove("hidden");
  elements.geminiError.classList.add("hidden");
  elements.geminiResult.classList.add("hidden");

  elements.geminiSummary.textContent = "";
  elements.geminiModel.textContent = "Google Gemini";
}

async function requestGeminiAnalysis(analysisData) {
  if (geminiRequestInProgress) {
    return;
  }

  geminiRequestInProgress = true;

  elements.geminiLoading.classList.remove("hidden");
  elements.geminiError.classList.add("hidden");
  elements.geminiResult.classList.add("hidden");

  elements.geminiRetryBtn.disabled = true;

  try {
    const response = await fetch(GEMINI_API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        analysis_data: analysisData,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Gemini analysis is temporarily unavailable.",
      );
    }

    if (!data.success || !data.summary) {
      throw new Error("Gemini returned an invalid analysis.");
    }

    elements.geminiSummary.textContent = data.summary;

    elements.geminiModel.textContent =
      data.model || data.provider || "Google Gemini";

    elements.geminiLoading.classList.add("hidden");
    elements.geminiError.classList.add("hidden");
    elements.geminiResult.classList.remove("hidden");
  } catch (error) {
    console.error("Gemini Analysis:", error);

    elements.geminiLoading.classList.add("hidden");
    elements.geminiResult.classList.add("hidden");
    elements.geminiError.classList.remove("hidden");

    elements.geminiErrorMessage.textContent =
      error.message || "Gemini analysis is temporarily unavailable.";
  } finally {
    geminiRequestInProgress = false;
    elements.geminiRetryBtn.disabled = false;
  }
}

// ==========================================
// GEMINI CHAT - CONTEXT
// ==========================================

function updateChatContext() {
  if (currentLaptopContext?.laptop) {
    const laptop = currentLaptopContext.laptop;
    const deal = currentLaptopContext.deal_analysis;

    elements.chatContextText.textContent = `${laptop.model_name} | ${deal.category}`;

    elements.chatContext.classList.add("connected");
  } else {
    elements.chatContextText.textContent = "General laptop assistant";

    elements.chatContext.classList.remove("connected");
  }
}

// ==========================================
// GEMINI CHAT - MESSAGE DISPLAY
// ==========================================

function appendChatMessage(role, content) {
  const message = document.createElement("div");

  message.className =
    role === "user"
      ? "chat-message user-message"
      : "chat-message assistant-message";

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.textContent = role === "user" ? "U" : "AI";

  const messageContent = document.createElement("div");
  messageContent.className = "message-content";

  const sender = document.createElement("span");
  sender.className = "message-sender";
  sender.textContent = role === "user" ? "You" : "Gemini";

  const paragraph = document.createElement("p");
  paragraph.textContent = content;

  messageContent.appendChild(sender);
  messageContent.appendChild(paragraph);

  message.appendChild(avatar);
  message.appendChild(messageContent);

  elements.chatMessages.appendChild(message);

  elements.chatMessages.scrollTop = elements.chatMessages.scrollHeight;
}

// ==========================================
// GEMINI CHAT - RESET CONVERSATION
// ==========================================

function resetChat() {
  chatHistory = [];

  elements.chatMessages.replaceChildren();

  elements.chatError.classList.add("hidden");
  elements.chatLoading.classList.add("hidden");

  appendChatMessage(
    "model",
    currentLaptopContext
      ? `Hi! I'm your PriceWise AI laptop assistant. I've analyzed ${currentLaptopContext.laptop.model_name}. You can ask me about its estimated price, deal category, specifications, or buying considerations.`
      : "Hi! I'm your PriceWise AI laptop assistant. Ask me anything about laptops, specifications, pricing, or buying considerations.",
  );

  elements.chatInput.value = "";
}

// ==========================================
// GEMINI CHAT - SEND MESSAGE
// ==========================================

async function sendChatMessage(message) {
  const trimmedMessage = message.trim();

  if (!trimmedMessage || chatRequestInProgress) {
    return;
  }

  if (trimmedMessage.length > 1500) {
    elements.chatError.textContent =
      "Your message is too long. Please keep it within 1500 characters.";

    elements.chatError.classList.remove("hidden");
    return;
  }

  // Hide previous error.
  elements.chatError.classList.add("hidden");

  // Display user's message.
  appendChatMessage("user", trimmedMessage);

  // Keep the previous conversation as context.
  const historyForRequest = chatHistory.slice(-10);

  // Update UI state.
  chatRequestInProgress = true;

  elements.chatLoading.classList.remove("hidden");
  elements.chatSendBtn.disabled = true;
  elements.chatInput.disabled = true;

  try {
    const response = await fetch(CHAT_API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message: trimmedMessage,
        history: historyForRequest,
        laptop_context: currentLaptopContext,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Gemini chat is temporarily unavailable.");
    }

    if (!data.success || !data.answer) {
      throw new Error("Gemini returned an invalid chat response.");
    }

    // Display Gemini's answer.
    appendChatMessage("model", data.answer);

    // Save conversation history.
    chatHistory.push(
      {
        role: "user",
        content: trimmedMessage,
      },
      {
        role: "model",
        content: data.answer,
      },
    );

    // Keep only the latest 10 messages.
    chatHistory = chatHistory.slice(-10);

    elements.chatInput.value = "";
  } catch (error) {
    console.error("Gemini Chat:", error);

    elements.chatError.textContent =
      error.message || "Unable to connect to Gemini. Please try again.";

    elements.chatError.classList.remove("hidden");
  } finally {
    chatRequestInProgress = false;

    elements.chatLoading.classList.add("hidden");
    elements.chatSendBtn.disabled = false;
    elements.chatInput.disabled = false;

    elements.chatInput.focus();
  }
}

// ==========================================
// GEMINI CHAT - NEW CONVERSATION
// ==========================================

function clearChat() {
  if (chatRequestInProgress) {
    return;
  }

  resetChat();
}

// ==========================================
// EVENT LISTENERS
// ==========================================

// Analyze buttons
elements.analyzeBtn.addEventListener("click", analyzeLaptop);
elements.retryBtn.addEventListener("click", analyzeLaptop);
elements.reanalyzeBtn.addEventListener("click", analyzeLaptop);

// Gemini summary retry
elements.geminiRetryBtn.addEventListener("click", () => {
  if (lastGeminiAnalysisData) {
    requestGeminiAnalysis(lastGeminiAnalysisData);
  }
});

// Tab navigation
elements.tabButtons.forEach((button) => {
  button.addEventListener("click", () => {
    switchTab(button.dataset.tab);
  });
});

// Chat form submission
elements.chatForm.addEventListener("submit", (event) => {
  event.preventDefault();

  const message = elements.chatInput.value;

  sendChatMessage(message);
});

// Enter to send, Shift + Enter for a new line.
elements.chatInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();

    elements.chatForm.requestSubmit();
  }
});

// New Chat button
elements.clearChatBtn.addEventListener("click", clearChat);

// Quick prompt buttons
document.querySelectorAll("[data-prompt]").forEach((button) => {
  button.addEventListener("click", () => {
    const prompt = button.dataset.prompt;

    if (prompt) {
      sendChatMessage(prompt);
    }
  });
});

// ==========================================
// INITIALIZATION
// ==========================================

showSection("welcome");

switchTab("analyzePanel");

updateChatContext();

resetChat();
