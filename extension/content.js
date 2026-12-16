(() => {
  "use strict";

  if (window.__PRICEWISE_AI_LOADED__) return;
  window.__PRICEWISE_AI_LOADED__ = true;

  chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
    if (message.type === "PRICEWISE_GET_LAPTOP") {
      sendResponse({
        success: Boolean(window.__PRICEWISE_AI_DATA__),
        laptop: window.__PRICEWISE_AI_DATA__ || null,
      });
    }
  });

  const cleanText = (value) => (value || "").replace(/\s+/g, " ").trim();

  function getPageText() {
    return cleanText(document.body?.innerText || "");
  }

  // Read a value from a short element containing a label.
  function extractLabeledValue(labels) {
    const elements = document.querySelectorAll("tr, li, p, dt, dd, span, div");

    for (const element of elements) {
      const text = cleanText(element.innerText);

      if (!text || text.length > 100) continue;

      for (const label of labels) {
        const escaped = label.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        const match = text.match(
          new RegExp("^" + escaped + "\\s*:?\\s*(.+)$", "i"),
        );

        if (match?.[1]) {
          return cleanText(match[1]);
        }
      }
    }

    return null;
  }

  function parsePrice(value) {
    if (!value) return null;

    const match = String(value).match(/[\d,]+(?:\.\d{1,2})?/);
    if (!match) return null;

    const price = Number(match[0].replace(/,/g, ""));

    return Number.isFinite(price) && price > 0 ? price : null;
  }

  // Prefer sale/current price over old or crossed-out price.
  function extractPrice() {
    const selectors = [
      "meta[property='product:price:amount']",
      "meta[itemprop='price']",
      "[itemprop='price']",
      ".price ins .amount",
      ".price ins",
      "ins .amount",
      "ins",
      ".special-price",
      ".product-price",
      ".current-price",
      ".sale-price",
      "p.price",
    ];

    for (const selector of selectors) {
      const elements = document.querySelectorAll(selector);

      for (const element of elements) {
        const value =
          element.getAttribute("content") ||
          element.getAttribute("data-price") ||
          element.innerText;

        const price = parsePrice(value);

        if (price) return price;
      }
    }

    // Fallback: use currency-labelled prices only.
    const text = getPageText();
    const patterns = [
      /(?:৳|Tk\.?|BDT)\s*([\d,]+)/gi,
      /([\d,]+)\s*(?:৳|BDT|Tk\.?)/gi,
    ];

    const candidates = [];

    for (const pattern of patterns) {
      for (const match of text.matchAll(pattern)) {
        const price = parsePrice(match[1]);
        if (price) candidates.push(price);
      }
    }

    // Avoid silently selecting an arbitrary number if multiple
    // currency values appear on the page.
    const unique = [...new Set(candidates)];

    return unique.length === 1 ? unique[0] : null;
  }

  function detectBrand(title) {
    const brands = [
      "Dell",
      "HP",
      "Lenovo",
      "Microsoft",
      "Sony",
      "Asus",
      "Acer",
      "Apple",
      "MSI",
    ];

    return (
      brands.find((brand) =>
        new RegExp("\\b" + brand + "\\b", "i").test(title),
      ) || null
    );
  }

  function extractProcessor() {
    const text = getPageText();

    const match = text.match(
      /\b((?:Intel\s+)?Core\s+i[3579]\s*[-]?\s*[A-Z0-9-]+|Intel\s+Core\s+Ultra\s+[579]\s*[-]?\s*[A-Z0-9-]+|AMD\s+Ryzen\s+[3579](?:\s+Pro)?\s*[-]?\s*[A-Z0-9-]+)\b/i,
    );

    if (match) return cleanText(match[1]);

    const fallback = text.match(
      /\b(Intel\s+Core\s+i[3579]|AMD\s+Ryzen\s+[3579](?:\s+Pro)?)\b/i,
    );

    return fallback ? cleanText(fallback[1]) : null;
  }

  function extractProcessorManufacturer(processor) {
    const text = `${processor || ""} ${getPageText()}`;

    if (/\b(intel|core\s+i[3579]|core\s+ultra)\b/i.test(text)) {
      return "Intel";
    }

    if (/\b(amd|ryzen)\b/i.test(text)) {
      return "AMD";
    }

    return null;
  }

  function extractProcessorFamily(processor) {
    if (!processor) return null;

    const intel = processor.match(/\bCore\s+(i[3579])\b/i);
    if (intel) return "Core " + intel[1].toLowerCase();

    const amd = processor.match(/\bRyzen\s+([3579](?:\s+Pro)?)\b/i);
    if (amd) return "Ryzen " + amd[1];

    return null;
  }

  function extractProcessorGeneration(processor) {
    const text = `${processor || ""} ${getPageText()}`;

    const ordinal = text.match(
      /\b(\d{1,2})(?:st|nd|rd|th)\s*Gen(?:eration)?\b/i,
    );

    if (ordinal) return Number(ordinal[1]);

    const cpuNumber = text.match(/\bi[3579]\s*-?\s*(\d{4,5})\b/i);

    if (cpuNumber) {
      const number = cpuNumber[1];
      const generation =
        number.length === 5 ? Number(number.slice(0, 2)) : Number(number[0]);

      return generation >= 7 ? generation : null;
    }

    return null;
  }

  function extractNumber(value) {
    if (!value) return null;

    const match = String(value).match(/[\d.]+/);
    return match ? Number(match[0]) : null;
  }

  function extractRam() {
    const text = getPageText();
    const match = text.match(/\b(\d{1,3})\s*GB\s*(?:DDR[345]|LPDDR[345X]?)\b/i);

    return match ? Number(match[1]) : null;
  }

  function extractStorage() {
    const text = getPageText();

    const match = text.match(
      /\b(\d+(?:\.\d+)?)\s*(GB|TB)\s*(?:M\.2|NVMe|SATA|SSD)\b/i,
    );

    if (!match) return null;

    const value = Number(match[1]);

    return match[2].toUpperCase() === "TB" ? value * 1024 : value;
  }

  function extractCondition() {
    const value = extractLabeledValue(["Condition"]);

    const source = value || getPageText();

    if (/\b(refurbished|renewed)\b/i.test(source)) {
      return "refurbished";
    }

    if (/\b(pre[- ]owned|preowned)\b/i.test(source)) {
      return "pre_owned";
    }

    if (/\bused\b/i.test(source)) {
      return "used";
    }

    return "used";
  }

  function extractDisplaySize() {
    const text = getPageText();

    const match = text.match(/\b(\d{1,2}(?:\.\d+)?)\s*(?:inch|inches|")/i);

    return match ? Number(match[1]) : null;
  }

  function extractTouchscreen() {
    const text = getPageText();

    if (/\bnon[- ]touch(?:screen)?\b/i.test(text)) return false;
    if (/\bno touchscreen\b/i.test(text)) return false;

    if (/\btouchscreen\b|\btouch screen\b/i.test(text)) {
      return true;
    }

    return null;
  }

  function detectSourceName() {
    const hostname = window.location.hostname.toLowerCase();

    if (hostname.includes("megabuybd.com")) {
      return "Mega Buy BD";
    }

    if (hostname.includes("bmcomputersbd.com")) {
      return "BM Computers";
    }

    if (hostname.includes("laptopvillage.bd")) {
      return "Laptop Village";
    }

    return hostname;
  }

  function extractLaptop() {
    const title = cleanText(document.querySelector("h1")?.innerText);

    if (!title) {
      throw new Error("Laptop product title not found.");
    }

    const processor = extractProcessor();

    return {
      brand: detectBrand(title),
      model_name: title,

      processor_manufacturer: extractProcessorManufacturer(processor),

      processor_family: extractProcessorFamily(processor),

      processor_model: processor,

      processor_generation: extractProcessorGeneration(processor),

      ram_gb: extractRam(),

      storage_gb: extractStorage(),

      condition: extractCondition(),

      display_size_inches: extractDisplaySize(),

      display_touchscreen: extractTouchscreen(),

      asking_price_bdt: extractPrice(),

      source_name: detectSourceName(),

      source_url: window.location.href,

      extracted_at: new Date().toISOString(),
    };
  }

  try {
    const laptop = extractLaptop();

    window.__PRICEWISE_AI_DATA__ = laptop;

    console.log("PriceWise AI - Extracted laptop:", laptop);

    window.dispatchEvent(
      new CustomEvent("pricewise:laptop-extracted", {
        detail: laptop,
      }),
    );
  } catch (error) {
    console.error("PriceWise AI extraction error:", error);
  }
})();
