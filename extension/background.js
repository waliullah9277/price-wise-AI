"use strict";

const API_URL = "http://127.0.0.1:8000/api/v1/bd-ml/analyze-deals";

chrome.action.onClicked.addListener(async (tab) => {
  if (!tab.id) return;

  try {
    await chrome.action.setBadgeText({
      tabId: tab.id,
      text: "...",
    });

    // Request extracted laptop data from content.js
    const response = await chrome.tabs.sendMessage(tab.id, {
      type: "PRICEWISE_GET_LAPTOP",
    });

    if (!response?.success || !response.laptop) {
      throw new Error("Laptop data not found. Reload the product page.");
    }

    const laptop = response.laptop;

    if (!laptop.brand || !laptop.model_name) {
      throw new Error("Brand or laptop model is missing.");
    }

    if (!laptop.asking_price_bdt) {
      throw new Error("Laptop asking price could not be extracted.");
    }

    // Send only fields accepted by the backend API.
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

    const apiResponse = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify(payload),
    });

    const result = await apiResponse.json();

    if (!apiResponse.ok) {
      throw new Error(result.detail || "Backend API request failed.");
    }

    const deal = result.results?.[0]?.deal_analysis;

    if (!deal) {
      throw new Error("Deal analysis result not found.");
    }

    const badge = {
      "Good Deal": "GOOD",
      "Fair Price": "FAIR",
      Overpriced: "HIGH",
    };

    await chrome.action.setBadgeText({
      tabId: tab.id,
      text: badge[deal.category] || "DONE",
    });

    await chrome.action.setTitle({
      tabId: tab.id,
      title: `${deal.category} | Estimated: ৳${deal.predicted_price_bdt}`,
    });

    console.log("PRICEWISE AI - Backend Result:", result);
    console.log("PRICEWISE AI - Deal Analysis:", deal);
  } catch (error) {
    console.error("PRICEWISE AI ERROR:", error);

    await chrome.action.setBadgeText({
      tabId: tab.id,
      text: "ERR",
    });

    await chrome.action.setTitle({
      tabId: tab.id,
      title: error.message,
    });
  }
});
