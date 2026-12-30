
# 💻 PriceWise AI
### Intelligent Used Laptop Price Estimation and Deal Analysis

PriceWise AI is an AI-powered browser extension that helps users evaluate used laptop prices in the Bangladeshi market. It extracts laptop information from supported product pages, estimates a reasonable market price using Machine Learning, and analyzes whether the listed price represents a good deal.

The system combines **Machine Learning, FastAPI, Gemini AI, and a Chrome/Edge browser extension** to provide an intelligent and convenient laptop price analysis experience.

---

## 📌 Project Overview

Buying a used laptop can be challenging because prices vary depending on specifications, brand, model, condition, and market demand. Buyers may struggle to determine whether a seller's asking price is reasonable.

PriceWise AI addresses this problem by providing:

- Machine Learning-based used laptop price estimation.
- Asking price comparison with the estimated market price.
- Deal classification to identify potentially good deals.
- AI-powered laptop analysis using Google's Gemini API.
- Interactive AI chat for additional questions.
- Browser extension integration for analyzing supported product pages.

The main objective is to make used laptop price evaluation easier, faster, and more informative for buyers in Bangladesh.

---

## ✨ Key Features

### 1. Automated Laptop Information Extraction
- Extracts available laptop information from supported product pages.
- Collects relevant laptop specifications for price analysis.
- Reduces the need for manual data entry.

### 2. Machine Learning-Based Price Estimation
- Predicts an estimated used laptop price in Bangladeshi Taka (BDT).
- Uses laptop attributes as input features.
- Helps users compare the asking price against an estimated market value.

### 3. Deal Analysis

Compares the seller's asking price with the estimated market price.

- **Good Deal:** The asking price may be lower than the estimated market price.
- **Fair Price:** The asking price may be close to the estimated market price.
- **Overpriced:** The asking price may be higher than the estimated market price.

### 4. Gemini AI-Powered Analysis
- Generates AI-powered laptop insights.
- Helps users understand laptop specifications.
- Provides additional analysis beyond numerical price estimation.

### 5. Interactive AI Chat
- Allows users to ask questions about a laptop.
- Provides conversational assistance through the Gemini API.
- Helps users make more informed purchasing decisions.

### 6. Browser Extension
- Built for Chromium-based browsers.
- Provides an accessible popup interface.
- Includes separate Analyze and AI Chat sections.
- Connects the browser interface to the backend API.

---

## 🛠️ Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Machine Learning | Scikit-learn, Pandas |
| Backend Framework | FastAPI |
| AI Service | Google Gemini API |
| Browser Extension | Chrome Extension, Manifest V3 |
| Frontend Interface | HTML, CSS, JavaScript |
| API Communication | REST API |
| Development Environment | Visual Studio Code |

---

## 🧠 Machine Learning Approach

PriceWise AI uses a supervised regression approach to estimate used laptop prices.

### Dataset Overview

| Parameter | Value |
|---|---:|
| Total Records | 99 |
| Input Features | 11 |
| Unique Laptop Models | 65 |
| Target Variable | `asking_price_bdt` |
| Prediction Type | Regression |
| Currency | BDT |

### Evaluated Regression Models

Four regression algorithms were evaluated:

1. Dummy Regressor
2. Ridge Regression
3. Decision Tree Regressor
4. Random Forest Regressor

### Model Evaluation Strategy

The project uses **5-Fold GroupKFold Cross-Validation**, grouping records by `model_name`.

This approach helps prevent records belonging to the same laptop model from appearing in both training and validation groups within a fold.

### Model Comparison Results

| Model | MAE (BDT) | RMSE (BDT) | R² |
|---|---:|---:|---:|
| Random Forest | 4,609.63 | 6,846.62 | 0.6654 |
| Ridge Regression | 4,741.20 | 6,904.24 | 0.6449 |
| Decision Tree | 6,400.22 | 9,030.83 | 0.4029 |
| Dummy Regressor | 10,005.11 | 12,782.64 | -0.0504 |

**Best Evaluated Model: Random Forest Regressor**

The Random Forest model achieved the lowest MAE and RMSE and the highest R² among the four evaluated algorithms.

> **Note:** These are cross-validation results from the current evaluation dataset. They should not be interpreted as results from an independent test dataset or as a guarantee of real-world prediction accuracy.

---

## 📂 Project Structure

The project is organized into two main components: the browser extension and the Python backend.

```text
pricewise-ai/
│
├── extension/
│   ├── manifest.json
│   ├── popup.html
│   ├── popup.css
│   ├── popup.js
│   ├── content.js
│   ├── background.js
│   └── assets/
│       └── icons/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/
│   │   ├── services/
│   │   └── ...
│   │
│   ├── ml/
│   │   ├── data/
│   │   ├── models/
│   │   ├── scripts/
│   │   │   └── evaluate_models.py
│   │   └── reports/
│   │
│   ├── requirements.txt
│   └── ...
│
├── .gitignore
└── README.md
```

> This is an illustrative structure. Update the directory and file names to match the actual repository.

---

## ⚙️ Installation and Setup

Follow the steps below to run PriceWise AI locally.

### Prerequisites

Make sure you have installed:

- Python 3.10 or later (use a version supported by your dependencies).
- Google Chrome or Microsoft Edge.
- Visual Studio Code (recommended).
- Git (optional).

### Step 1: Clone the Repository

```bash
git clone YOUR_REPOSITORY_URL
```

Navigate to the project directory:

```bash
cd pricewise-ai
```

### Step 2: Set Up the Backend

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

**Windows (PowerShell):**

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, you can use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### Step 3: Install Dependencies

Install the required Python packages:

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the backend directory if your application uses environment-based configuration.

Example:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your own Gemini API key.

**Important:** Never commit your `.env` file or expose API keys in a public repository.

### Step 5: Start the Backend Server

If the FastAPI instance is defined in `app/main.py` as `app`, run:

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

If your actual application entry point has a different module path, adjust the command accordingly.

The backend should be accessible at:

```text
http://127.0.0.1:8000
```

FastAPI interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 🧩 Browser Extension Setup

After starting the backend, follow these steps to install the browser extension.

### Step 1: Open the Extension Manager

For Google Chrome:

```text
chrome://extensions/
```

For Microsoft Edge:

```text
edge://extensions/
```

### Step 2: Enable Developer Mode

1. Open the extension management page.
2. Enable **Developer mode**.
3. Click **Load unpacked**.

### Step 3: Select the Extension Folder

Select the `extension` directory from the cloned project.

### Step 4: Open PriceWise AI

1. Pin the PriceWise AI extension to the browser toolbar.
2. Open a supported laptop product page.
3. Click the PriceWise AI extension icon.
4. Use the Analyze tab to evaluate the laptop.
5. Explore the AI Chat tab to ask additional questions.

**Important:** Keep the backend server running while using the extension.

The extension communicates with the local API at:

```text
http://127.0.0.1:8000/api/v1/bd-ml
```

---

## 🔌 API Information

The backend provides API services for laptop deal analysis and AI-powered insights.

**Base URL:**

```text
http://127.0.0.1:8000/api/v1/bd-ml
```

### Main API Endpoint Groups

| Endpoint | Purpose |
|---|---|
| `/analyze-deals` | Laptop price estimation and deal analysis |
| `/gemini-analysis` | Gemini-powered laptop analysis and AI assistance |

For exact request methods, parameters, and response structures, refer to the FastAPI documentation:

```text
http://127.0.0.1:8000/docs
```

---

## 📊 Model Evaluation

To reproduce the machine learning model comparison, navigate to the project root and activate the Python environment.

Run:

```powershell
python .\ml\scripts\evaluate_models.py
```

The evaluation script compares the regression algorithms using GroupKFold cross-validation.

The generated reports are saved in:

```text
ml/reports/
```

Expected report files:

```text
model_comparison.csv
model_fold_results.csv
```

These reports contain model-level comparison results and individual fold evaluation results.

---

## 🔄 Application Workflow

The overall workflow of PriceWise AI is:

1. The user opens a supported laptop product page.
2. The browser extension extracts available laptop information.
3. The extracted information is sent to the backend API.
4. The Machine Learning service estimates the laptop's market price.
5. The system compares the asking price with the estimated price.
6. The application presents the deal analysis to the user.
7. Gemini AI provides additional insights and conversational assistance when requested.

---

## 🔐 Security Considerations

- API keys should be stored in environment variables.
- Never upload `.env` files to public repositories.
- Keep sensitive credentials outside the browser extension source code.
- Use appropriate API access controls when deploying the application publicly.

---

## 🚧 Current Limitations

- The processed dataset currently contains a relatively small number of records.
- Price estimates depend on the quality and coverage of the available dataset.
- Predictions may vary depending on laptop specifications, condition, and market changes.
- Automated extraction depends on supported product-page structures.
- Gemini AI responses depend on external API availability and configured API access.

---

## 🚀 Future Improvements

Potential future enhancements include:

- Expanding the used laptop dataset.
- Adding more supported laptop marketplaces.
- Improving feature engineering and model performance.
- Evaluating additional regression algorithms.
- Adding more detailed laptop condition analysis.
- Improving price estimation with updated market data.
- Adding historical price trends and comparison features.
- Enhancing the browser extension interface and user experience.

---

## 🎯 Project Objective

PriceWise AI aims to make used laptop purchasing decisions more transparent and convenient by combining Machine Learning-based price estimation with AI-powered analysis.

It demonstrates how Machine Learning, backend API development, browser extension technologies, and generative AI can work together to solve a practical real-world problem.

---

## 👨‍💻 Team Member

**Waliullah** || **Shakib Hasan**

Computer Science and Engineering Student  
Green University of Bangladesh

---

## 📄 License

This project is developed for academic and educational purposes. Add an appropriate open-source license if you intend to distribute the project publicly.
