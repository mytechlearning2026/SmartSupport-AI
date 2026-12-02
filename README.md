# 🎁 AI Smart Support – AR FASHIONS & GIFTS

### Multi-Agent AI Customer Support & Enquiry Management System

An intelligent customer support application built using **CrewAI, OpenAI and Streamlit** to manage customer enquiries for AR FASHIONS & GIFTS.

The system uses three specialized AI agents working together through a sequential workflow to answer customer questions, research the official business website and save customer enquiry records.

## 🚀 Project Overview

AI Smart Support is designed to simplify customer support for AR FASHIONS & GIFTS, an online business specializing in traditional gifts, return gifts, handcrafted products, devotional items and accessories.

The application collects customer details, processes enquiries using three AI agents and saves the complete enquiry information into a text file.

## 🤖 Three AI Agents

### 1. 🛍️ AR Customer Care Assistant
- Answers customer questions using approved business information.
- Provides product-related assistance.
- Handles return gift and bulk order enquiries.
- Explains MOQ and engraving information when available.
- Avoids inventing prices or product availability.

### 2. 🌐 Official Website Research Assistant
- Searches only the official AR FASHIONS & GIFTS website.
- Uses Serper API with domain-restricted search.
- Retrieves relevant product and business information.
- Provides official website source URLs.
- Does not search competitor websites or other external domains.

**Official Website:** https://www.arfashionsgifts.com

### 3. 📋 Customer Enquiry Manager
- Collects customer enquiry details.
- Organizes both AI agent responses.
- Saves customer records automatically.
- Maintains enquiry history in `customer_enquiries.txt`.

## ⚙️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Programming language |
| CrewAI | Multi-agent orchestration |
| OpenAI GPT-4.1-mini | AI language model |
| Serper API | Official website search |
| Streamlit | Web application interface |
| Python-dotenv | Environment variable management |

## ✨ Key Features

- Three-agent AI customer support system.
- Sequential agent execution.
- Customer name collection.
- Mobile number collection.
- Email ID collection.
- Product enquiry management.
- Quantity-based enquiries.
- Official website-only research.
- Automatic enquiry record saving.
- Source URL references.
- Input validation.
- Detailed execution logs using verbose mode.
- CrewAI tracing enabled.

## 🖥️ Application Workflow

1. Customer enters contact information.
2. Customer submits a product-related question.
3. Agent 1 generates a direct customer support answer.
4. Agent 2 researches the official business website only.
5. Agent 3 collects both answers and saves the enquiry.
6. Streamlit displays the three agent responses.

## 📂 Project Structure

```text
AI Smart Support/
│
├── app.py
├── .env
├── .gitignore
├── README.md
├── requirements.txt
├── customer_enquiries.txt
└── venv/
```

## 🔧 Installation and Setup

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Folder

```bash
cd "AI Smart Support"
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 5: Install Dependencies

```bash
pip install crewai crewai-tools streamlit python-dotenv requests
```

### Step 6: Configure API Keys

Create a `.env` file in the project root directory.

```env
OPENAI_API_KEY=your_openai_api_key
SERPER_API_KEY=your_serper_api_key
```

Replace the placeholders with your own API keys.

**Important:** Never upload your `.env` file or expose your API keys on GitHub.

### Step 7: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔐 Security

- API keys are stored in environment variables.
- `.env` should be excluded from GitHub.
- Customer contact details are saved locally in the enquiry record file.
- Avoid committing real customer personal information to a public repository.

## 📊 Expected Output

The Streamlit dashboard displays:

- Customer contact information.
- Product details and requested quantity.
- Original customer question.
- Agent 1 customer care response.
- Agent 2 official website research response.
- Agent 3 enquiry management confirmation.

Customer enquiry records are saved in:

```text
customer_enquiries.txt
```

## 🎯 Project Objective

The main objective is to demonstrate how multiple AI agents can collaborate to automate customer support and enquiry management for a small business.

This project demonstrates practical applications of:

- Multi-Agent AI Systems
- CrewAI Agent Orchestration
- Sequential Task Execution
- LLM Integration
- Tool Calling
- Website-Restricted Research
- Streamlit Application Development
- Automated Record Management

## 👩‍💻 Developed For

**AR FASHIONS & GIFTS**

