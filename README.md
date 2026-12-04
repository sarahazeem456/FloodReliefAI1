# FloodReliefAI1
AI-powered flood relief planning system using Python, Streamlit, and Google Gemini.
# FloodRelief AI – Smart Flood Relief Management System

## Overview
FloodRelief AI is an AI-powered flood relief management system built using Python and Streamlit. It uses Google Gemini to understand incoming relief-related messages and assist in planning and managing flood relief operations.

The system helps relief teams make better decisions by organizing information about affected families, shelters, food supplies, medical resources, transportation, budgets, and volunteers.

## Key Features

- **AI Message Processing:** Uses Google Gemini to extract important information from incoming messages.
- **Shelter Management:** Organizes affected families and available shelter capacity.
- **Food Planning:** Calculates food and ration requirements for affected families.
- **Transport Planning:** Checks vehicle capacity, transport availability, and route restrictions.
- **Medical Planning:** Helps organize medical resources and requirements.
- **Budget Management:** Tracks available funds and estimated relief expenses.
- **Volunteer Scheduling:** Organizes volunteer shifts and working hours.
- **Conflict Detection:** Identifies planning issues and resource limitations.
- **Live Updates:** Processes new messages and recalculates the relief plan.

## Technologies Used

- Python
- Streamlit
- Google Gemini API
- Pandas
- Python dotenv

## Project Structure

```text
FloodReliefAI/
│
├── app.py
├── relief/
│   ├── llm_reader.py
│   ├── merge.py
│   ├── planner.py
│   ├── validator.py
│   └── storage.py
│
├── sample_messages.txt
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/FloodReliefAI.git
cd FloodReliefAI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project folder and add your Google Gemini API configuration:

```env
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_API_KEY=your_api_key_here
LLM_MODEL=gemini-3.1-flash-lite
LLM_TIMEOUT_SECONDS=35
```

Replace `your_api_key_here` with your own API key. Never upload your actual `.env` file to GitHub.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## Purpose

The purpose of FloodRelief AI is to support flood relief teams by turning unstructured messages into organized information and helping them plan resources more effectively. It aims to reduce manual work, identify operational conflicts, and support informed decisions during disaster response.

## Author

Developed as a project for exploring Artificial Intelligence and real-world disaster management solutions.
