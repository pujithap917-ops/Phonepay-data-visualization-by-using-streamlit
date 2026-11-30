# 📱 PhonePe Pulse Data Visualization and Exploration

## 📌 Project Overview

The PhonePe Pulse Data Visualization and Exploration project focuses on analyzing digital payment transactions across India.

The project explores transaction patterns, state-wise performance, quarterly trends, user engagement, and regional payment activities.

An interactive dashboard is developed using Python and Streamlit to present meaningful insights through charts, KPI cards, and filters.

## 🎯 Project Objectives

- Analyze digital payment transaction patterns.
- Identify top-performing states and districts.
- Understand year-wise and quarterly transaction trends.
- Analyze different transaction categories.
- Explore user registration and mobile brand information.
- Develop an interactive dashboard.
- Generate business insights and recommendations.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming |
| Pandas | Data cleaning and manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| Plotly | Interactive charts |
| Streamlit | Dashboard development |
| Jupyter Notebook | Exploratory Data Analysis |
| SQL | Database querying, where implemented |

## 📂 Project Structure

```text
PhonePe_Pulse_Analysis/
│
├── app.py
├── phonepe_analysis.ipynb
├── README.md
├── requirements.txt
│
└── data/
    └── cleaned/
        ├── aggregated_transaction.csv
        ├── aggregated_user.csv
        ├── map_transaction.csv
        ├── map_user.csv
        ├── top_transaction.csv
        └── top_user.csv
```

## 📊 Dataset Description

The project uses six major PhonePe Pulse datasets:

1. Aggregated Transaction
2. Aggregated User
3. Map Transaction
4. Map User
5. Top Transaction
6. Top User

Important transaction columns include:

- State
- Year
- Quarter
- Transaction Type
- Transaction Count
- Transaction Amount

## 🔍 Exploratory Data Analysis

The following analysis is performed:

- State-wise transaction analysis
- Transaction category analysis
- Year-wise transaction trends
- Quarter-wise transaction analysis
- District-wise transaction analysis
- User and mobile brand analysis

## 📈 Dashboard Features

The Streamlit dashboard includes:

- KPI Cards
- Total Transaction Analysis
- Total Transaction Amount
- Average Transaction Value
- State-wise Analysis
- Transaction Type Analysis
- Year-wise Growth Analysis
- Quarterly Analysis
- Interactive Sidebar Filters
- User Analysis
- District Analysis
- Business Recommendations
- CSV Download Option

## 💡 Business Insights

The project helps identify:

- States with higher transaction activity.
- Popular digital payment categories.
- Changes in transaction trends over time.
- Regional differences in digital payment adoption.
- Opportunities to improve customer engagement.

## 🚀 How to Run the Project

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Folder

```bash
cd PhonePe_Pulse_Analysis
```

### Step 3: Install Required Libraries

```bash
pip install -r requirements.txt
```

### Step 4: Run J
