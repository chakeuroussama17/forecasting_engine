# Multi-Scenario Business Forecasting Engine

A Streamlit app that simultaneously models **revenue, headcount, and inventory** across 4 user-defined scenarios, with side-by-side comparison charts, a summary table, and an AI-generated narrative powered by OpenAI GPT-4o.

---

## Project structure

```
forecasting_engine/
├── app.py                   # Main Streamlit app
├── forecast.py              # Pure forecasting logic (compound growth, CAGR, etc.)
├── requirements.txt
├── .gitignore
└── .streamlit/
    ├── config.toml          # Theme + server settings
    └── secrets.toml         # API keys — never commit this file
```

---

## Local setup

```bash
# 1. Clone your repo
git clone https://github.com/YOUR_USERNAME/forecasting-engine.git
cd forecasting-engine

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Add your OpenAI key
#    Edit .streamlit/secrets.toml and replace "sk-..." with your real key

# 5. Run the app
streamlit run app.py
```

---

## Deploy to Streamlit Cloud

1. Push this folder to a **GitHub repository** (public or private).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repo, branch (`main`), and set **Main file path** to `app.py`.
4. Under **Advanced settings → Secrets**, paste:
   ```toml
   OPENAI_API_KEY = "sk-your-real-key-here"
   ```
5. Click **Deploy**. Streamlit Cloud installs dependencies from `requirements.txt` automatically.

> **Important:** Never commit `.streamlit/secrets.toml` to GitHub. It is already listed in `.gitignore`.

---

## How it works

| Layer | What it does |
|---|---|
| **Sidebar inputs** | Name, starting values, and growth rates for 4 scenarios |
| **Horizon toggle** | Switch between 3, 5, and 10-year projections |
| **Charts (Plotly)** | Tabbed line charts for Revenue, Headcount, Inventory |
| **Comparison table** | Final-year values + revenue-per-employee efficiency signal |
| **AI narrative** | GPT-4o reads all 4 scenarios and writes a 4-sentence analyst summary |

### Forecasting model

All projections use **compound growth**:

```
value[y] = value[y-1] × (1 + growth_rate / 100)
```

The key efficiency metric is **revenue per employee** — a high number means the scenario scales revenue faster than it scales headcount, which signals better capital efficiency.
