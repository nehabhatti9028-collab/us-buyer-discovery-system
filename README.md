# 🇺🇸 US Buyer Discovery System

An AI-powered buyer discovery platform designed to help businesses identify potential US importers, distributors, wholesalers, and relevant companies.

The system combines web search, AI-based classification, buyer scoring, and database management in one professional dashboard.

## 🚀 Project Overview

Finding the right buyers in international markets can be time-consuming. The **US Buyer Discovery System** simplifies this process by helping users discover potential US buyers, analyze their business relevance, and organize them for future business opportunities.

## ✨ Key Features

- **Buyer Discovery:** Search for potential US importers, distributors, wholesalers, and companies.
- **AI Classification:** Use Gemini AI to analyze and classify discovered companies.
- **Buyer Scoring:** Evaluate potential buyers based on their relevance.
- **Buyer Database:** Save, search, and manage discovered buyer records.
- **Trade Pipeline:** Track buyer progress through different pipeline stages.
- **Campaign Reports:** Review buyer and campaign-related information.
- **Email Campaign:** Generate professional email drafts for potential buyers.
- **CSV Export:** Export buyer data for further analysis.
- **Dashboard:** View important business information through a centralized Streamlit interface.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive web dashboard |
| Serper API | Web search and company discovery |
| Google Gemini AI | AI-based buyer classification |
| SQLite | Local database management |
| Pandas | Data processing and analysis |
| Requests | API communication |
| Python Dotenv | Environment variable management |

## 📂 Project Structure

```text
US_Buyer_Discovery_System/
│
├── app.py
├── requirements.txt
├── .env
├── .gitignore
├── buyers.db
│
└── README.md
```

*Note: `.env` and `buyers.db` are local runtime files and should not be uploaded to GitHub.*

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/nehabhatti9028-collab/us-buyer-discovery-system.git
```

### 2. Open the Project Folder

```bash
cd us-buyer-discovery-system
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure API Keys

Create a `.env` file in the project root directory:

```env
SERPER_API_KEY=your_serper_api_key
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholders with your own API keys. Never publish your API keys on GitHub.

### 6. Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser, usually at:

```text
http://localhost:8501
```

## 🔄 Application Workflow

1. Open the dashboard.
2. Navigate to Buyer Discovery.
3. Search for relevant US companies.
4. Analyze discovered companies using AI classification.
5. Save relevant buyers to the database.
6. Manage buyer records and pipeline stages.
7. Generate campaign reports and email drafts.
8. Export buyer data when required.

## 🔐 Security

- API keys are stored in environment variables.
- Sensitive configuration files should be excluded from version control.
- Local database files are not required in the public repository.

## 🎯 Project Objective

The objective of this project is to demonstrate how Python, web search APIs, AI integration, and database management can work together to build a practical business intelligence and buyer discovery solution.

## 👩‍💻 Developer

**Neha Bhatti**


---

⭐ If you find this project useful, feel free to explore the repository.
