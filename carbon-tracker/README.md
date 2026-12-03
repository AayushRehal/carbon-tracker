# 🌿 Live Carbon Emission Tracker

A real-time Streamlit web app that detects your current device type from the browser and shows live CO₂ emissions, yearly forecasts, environmental consequences, and reduction tips.

## Features

- **Auto device detection** — reads your browser's user-agent to identify desktop, laptop, mobile, or tablet
- **Live emission counter** — updates every second with current CO₂ rate and session total
- **Yearly forecast** — projects your annual carbon footprint based on 8 hrs/day usage
- **Device comparison chart** — see how your device stacks up against others
- **Consequence equivalents** — CO₂ in terms of trees needed and car kilometres driven
- **Reduction tips** — actionable steps to lower your carbon footprint

## Run Locally

```bash
# 1. Clone / navigate to this folder
cd carbon-tracker

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Deploy to Streamlit Community Cloud

1. Push this repository to GitHub (the `carbon-tracker/` folder must be at the repo root or note its path).
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repo, set the **Main file path** to `carbon-tracker/app.py`.
4. Click **Deploy** — no secrets or environment variables required.

## Emission Factors

| Source | Value |
|---|---|
| Grid carbon intensity | 0.475 kg CO₂/kWh (IEA world average) |
| Desktop power | 150 W |
| Laptop power | 45 W |
| Tablet power | 6 W |
| Mobile power | 3 W |
| Tree absorption | 21 kg CO₂/tree/year (US Forest Service) |
| Car emission | 0.21 kg CO₂/km |

## Tech Stack

- [Streamlit](https://streamlit.io) — UI framework
- [Plotly](https://plotly.com/python/) — interactive charts
- Vanilla JS (via `st.components.v1.html`) — browser UA detection
