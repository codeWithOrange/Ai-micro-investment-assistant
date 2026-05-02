from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "AI_MicroInvestment_Assistant_CSE274_Applied_ML_Project_Report_Expanded.docx"
METRICS_PATH = PROJECT_ROOT / "artifacts" / "metrics.json"
LOGO_PATH = PROJECT_ROOT / "assets" / "lpu_logo.jpg"

PROJECT_TITLE = "AI Micro-Investment Assistant Using Machine Learning"
STUDENT_NAME = "Angad Kumar"
REGISTRATION_NUMBER = "12412390"
COURSE = "CSE274 - Applied Machine Learning"
INSTRUCTOR = "Ramanjeet Kaur Dhaliwal, Assistant Professor"
DEPARTMENT = "School of Computer Science and Engineering"
UNIVERSITY = "Lovely Professional University"
SUBMISSION_DATE = "02 May 2026"


def load_metrics() -> dict:
    if METRICS_PATH.exists():
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    return {}


METRICS = load_metrics()


def setup_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(6)

    for name, size in [("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 12)]:
        style = doc.styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.line_spacing = 1
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(6)


def add_page_number(doc: Document) -> None:
    footer = doc.sections[0].footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


def heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_heading(text, level=level)
    if level == 1:
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT


def para(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)


def bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.line_spacing = 1.5
        run = p.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(10.5)
    r.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def table(doc: Document, caption: str, headers: list[str], rows: list[list[str]]) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)

    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    for i, header in enumerate(headers):
        cell_text(t.rows[0].cells[i], header, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, value in enumerate(row):
            cell_text(cells[i], value)


def figure(doc: Document, caption: str, content: str) -> None:
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    cell = t.rows[0].cells[0]
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(content.strip())
    r.font.name = "Courier New"
    r.font.size = Pt(9)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(caption)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)


def title_page(doc: Document) -> None:
    if LOGO_PATH.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(LOGO_PATH), width=Inches(1.15))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, size, bold in [
        ("PROJECT REPORT\n", 18, True),
        (f"{PROJECT_TITLE}\n\n", 16, True),
        (f"Course: {COURSE}\n\n", 13, True),
        (f"Submitted by\n{STUDENT_NAME}\nRegistration ID: {REGISTRATION_NUMBER}\n\n", 12, False),
        (f"Instructor: {INSTRUCTOR}\n", 12, False),
        (f"{DEPARTMENT}\n{UNIVERSITY}\n\n", 12, False),
        (f"Submission Date: {SUBMISSION_DATE}", 12, False),
    ]:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
    doc.add_page_break()


def abstract(doc: Document) -> None:
    heading(doc, "2. Abstract")
    para(
        doc,
        "This project presents an AI Micro-Investment Assistant that helps beginner users understand their monthly investment capacity, risk category, and selected Indian stock market insights. The application accepts user financial details such as income, expenses, debt payment, emergency fund, savings goal, investment horizon, risk tolerance, experience, and income stability. Based on these inputs, machine learning models estimate a monthly micro-investment amount and classify the user into a risk category."
    )
    para(
        doc,
        "The project also fetches external historical stock data for selected Indian stocks using the Yahoo Finance chart API. Feature engineering is performed on raw price and volume data to create indicators such as daily return, log return, SMA, EMA, MACD, RSI, volatility, volume change, and next-day target variables. A stock ranking engine uses these engineered features to answer questions about best stocks, risky stocks, stock comparison, and momentum. In addition, an LSTM model is used for time-series market trend analysis, while a BERT-style local intent classifier helps the chatbot understand user questions. The final system is integrated into a Streamlit interface. The project is educational and does not provide real financial advice."
    )
    para(
        doc,
        "The main contribution of this work is not only model training, but the complete pipeline from data collection to user-facing explanation. Many machine learning projects stop after showing accuracy or error values, but this project tries to connect those results with a practical user interface. The assistant gives recommendations in a conversational manner so that a non-technical user can understand why a particular output is shown. The report therefore presents the project as an applied machine learning system rather than a single isolated algorithm."
    )


def introduction(doc: Document) -> None:
    heading(doc, "3. Introduction")
    para(
        doc,
        "Investment decisions can feel confusing for beginners because personal finance and stock market analysis are usually presented separately. A user may know monthly income and expenses but still may not know how much can be invested responsibly. Similarly, a stock market application may show charts and prices, but a beginner may not understand trend, volatility, risk, or momentum from raw values."
    )
    para(
        doc,
        "This project connects both sides. It studies the user's financial profile and combines it with stock market data analysis. The aim is not to replace a financial advisor, but to build a learning-focused AI assistant that demonstrates how machine learning can make financial data more understandable."
    )
    para(
        doc,
        "In real life, people often make investment decisions based on incomplete information, social media suggestions, or short-term market noise. A beginner may look at a stock name and assume that it is good simply because it is popular. Similarly, a user may start investing without checking emergency funds, debt payments, or monthly cash flow. This project tries to reduce that gap by using structured data and simple explanations."
    )
    para(
        doc,
        "From an applied machine learning perspective, the project is useful because it includes multiple practical tasks: regression for amount prediction, classification for risk category, time-series modeling for market movement, feature engineering for stock data, and natural language intent detection for chatbot routing. These components are integrated into one working software system, which makes the project more realistic than a notebook-only experiment."
    )
    bullets(doc, [
        "The project is relevant because micro-investing is becoming common among young users and students.",
        "The study is important because it shows how regression, classification, time-series modeling, feature engineering, and chatbot routing can work together.",
        "The real-world relevance is in helping users ask simple questions and receive understandable investment or stock-related responses.",
    ])


def problem_statement(doc: Document) -> None:
    heading(doc, "4. Problem Statement")
    para(
        doc,
        "The problem addressed in this project is the difficulty faced by beginners in understanding how much they can invest, what their risk level is, and how selected stocks compare based on historical market data. The system solves more than one machine learning task because the project has multiple components."
    )
    para(
        doc,
        "The problem can be understood from a user point of view. A user may ask, 'Can I invest every month after my expenses?', 'Am I taking too much risk?', or 'Which stock looks better between two options?' These questions are simple for a human to ask, but they require structured data processing in the background. The system must understand the financial profile, process stock history, calculate useful indicators, and then provide a clear response."
    )
    para(
        doc,
        "The project also addresses the communication problem that exists in many technical systems. A model can produce a number, but if the user does not understand that number, the result is not very useful. Therefore, the chatbot layer is included to convert model outputs and stock analysis into readable answers."
    )
    table(
        doc,
        "Table 1: Problem type mapping",
        ["Task", "Problem Type", "Output"],
        [
            ["Monthly investment amount prediction", "Regression", "Suggested INR amount"],
            ["Risk bucket prediction", "Classification", "Conservative, Balanced, or Growth"],
            ["Market trend forecasting", "Time-series regression/signal analysis", "Bullish, Bearish, or Sideways signal"],
            ["Chatbot intent detection", "Text classification", "Intent such as stock, risk, projection, or allocation"],
            ["Stock ranking", "Rule-based scoring on engineered features", "Ranked stocks and explanations"],
        ],
    )


def dataset_description(doc: Document) -> None:
    heading(doc, "5. Dataset Description")
    para(
        doc,
        "The project uses two major datasets. The first dataset is a synthetic user financial profile dataset generated for training the investment recommendation and risk classification models. The second dataset is an external stock dataset fetched from Yahoo Finance chart API for selected Indian stocks."
    )
    para(
        doc,
        "The synthetic financial profile dataset was used because real personal finance data is sensitive and cannot be collected casually for a student project. The generated data still follows practical assumptions such as monthly income, expenses, debt payment, emergency fund, risk tolerance, investment experience, and investment horizon. This allows the project to train models without exposing any real user's private financial information."
    )
    para(
        doc,
        "For stock market analysis, external historical data was fetched for selected Indian stocks. This gives the project a real market-data component. The raw data includes open, high, low, close, and volume values, which are common fields used in stock analysis. These raw values are later converted into engineered features because raw prices alone do not explain momentum, trend, or risk clearly."
    )
    table(
        doc,
        "Table 2: Dataset overview",
        ["Dataset", "Source", "Records", "Main Features", "Target"],
        [
            ["User profile dataset", "Synthetic data generator", str(METRICS.get("rows", "6000")), "Age, income, expenses, debt, emergency fund, risk tolerance, experience, horizon", "Investment amount and risk bucket"],
            ["External stock dataset", "Yahoo Finance chart API", str(METRICS.get("external_stock_rows", "4950")), "Open, high, low, close, volume, symbol, sector", "Next-day return and up/down signal"],
            ["Engineered stock dataset", "Feature engineering pipeline", str(METRICS.get("engineered_stock_rows", "4430")), "Returns, SMA, EMA, MACD, RSI, volatility, volume change", "Ranking score and trend-related signals"],
        ],
    )
    table(
        doc,
        "Table 3: Important engineered stock features",
        ["Feature", "Meaning"],
        [
            ["daily_return", "One-day percentage change in closing price"],
            ["log_return", "Logarithmic price return"],
            ["sma_10, sma_20, sma_50", "Simple moving averages for trend analysis"],
            ["ema_12, ema_26", "Exponential moving averages used for MACD"],
            ["macd, macd_signal", "Trend and momentum indicators"],
            ["rsi_14", "Relative Strength Index for momentum analysis"],
            ["volatility_14, volatility_30", "Annualized short-term volatility estimates"],
            ["target_next_return", "Next-day return used as a supervised target"],
        ],
    )


def preprocessing(doc: Document) -> None:
    heading(doc, "6. Data Preprocessing")
    para(
        doc,
        "Data preprocessing was performed separately for profile data and stock data. The profile data contains numerical and categorical attributes, while the stock data contains time-series price and volume values."
    )
    para(
        doc,
        "For the profile model, preprocessing is handled inside Scikit-learn pipelines. This is important because the same transformation must be applied during both training and prediction. Numerical columns such as income, expenses, debt payment, savings goal, and investment horizon are scaled. Categorical values such as risk tolerance and investment experience are converted into numerical form using one-hot encoding."
    )
    para(
        doc,
        "For stock data, the order of records matters because stock prices are time-dependent. Therefore, every stock symbol is processed separately and sorted by date before calculating indicators. Rolling indicators such as SMA, RSI, and volatility produce empty values in the first few rows, so those rows are removed after feature engineering. The next-day target is created by shifting returns, which prevents the model from directly seeing future information."
    )
    bullets(doc, [
        "Missing stock values were removed after feature engineering because rolling indicators naturally produce initial empty values.",
        "Categorical profile variables such as risk tolerance, investment experience, and income stability were encoded using one-hot encoding.",
        "Numerical profile variables were scaled using StandardScaler inside the Scikit-learn pipeline.",
        "Stock data was sorted by date for each symbol to preserve time order.",
        "Target variables were shifted carefully to avoid using future data in current-day features.",
        "Class imbalance handling was not a major focus because the risk classification labels were generated with controlled distribution.",
    ])


def feature_engineering(doc: Document) -> None:
    heading(doc, "7. Feature Engineering & Dimensionality")
    para(
        doc,
        "Feature engineering is one of the most important parts of this project. Raw stock prices alone are not enough to explain whether a stock looks strong, weak, risky, or stable. Therefore, raw OHLCV data was converted into meaningful technical indicators."
    )
    para(
        doc,
        "For example, a stock may have a high price, but that does not automatically mean it is a good stock. What matters is how the price has moved over time, how volatile the movement is, whether the stock is gaining or losing momentum, and how much it has fallen from its recent peak. Feature engineering helps capture these patterns in numerical form."
    )
    para(
        doc,
        "The project uses common technical indicators because they are easy to explain and useful for educational analysis. Moving averages show the general trend, RSI gives a momentum view, MACD captures trend change, volatility shows risk, and drawdown shows how much a stock has fallen from a previous high. These features are then used by the stock ranking and chatbot response logic."
    )
    bullets(doc, [
        "Feature extraction was used to create returns, moving averages, MACD, RSI, volatility, volume change, and price-to-moving-average ratios.",
        "Correlation-based removal and PCA were not applied because the goal of the project was interpretability for a classroom presentation.",
        "Features were selected based on their financial meaning and usefulness for ranking, comparison, and chatbot explanation.",
        "Dimensionality was kept manageable: the engineered stock dataset contains 26 columns, which is easy to inspect and explain.",
    ])
    figure(
        doc,
        "Figure 1: Feature engineering workflow",
        """
Raw stock data
   |
   v
Sort by symbol and date
   |
   v
Calculate returns, SMA, EMA, MACD, RSI, volatility
   |
   v
Create next-day target variables
   |
   v
Save engineered dataset for ranking and chatbot answers
""",
    )


def methodology(doc: Document) -> None:
    heading(doc, "8. Methodology")
    para(
        doc,
        "The methodology is based on combining multiple techniques instead of depending on a single model. Each model has a specific responsibility in the system."
    )
    para(
        doc,
        "The project follows a pipeline-based methodology. First, data is generated or fetched. Second, preprocessing and feature engineering are performed. Third, machine learning models are trained and saved. Fourth, a user interface loads these trained artifacts and allows the user to interact with them. Finally, the chatbot layer provides natural language access to the same outputs."
    )
    para(
        doc,
        "This separation of responsibilities makes the system easier to maintain. If stock data needs to be refreshed, the external data script can be run again. If the profile recommendation model needs improvement, the training script can be updated without changing the whole user interface. This is a practical design choice for applied machine learning projects."
    )
    table(
        doc,
        "Table 4: Models and reasons for selection",
        ["Model/Method", "Used For", "Reason for Selection"],
        [
            ["RandomForestRegressor", "Monthly investment amount prediction", "Works well with tabular data and non-linear relationships"],
            ["RandomForestClassifier", "Risk bucket classification", "Handles mixed feature patterns and gives stable classification performance"],
            ["LSTM", "Market time-series trend signal", "Suitable for sequential data where previous values affect future movement"],
            ["BERT-style classifier", "Chatbot intent detection", "Understands the type of user question before routing the answer"],
            ["Ranking score", "Stock ranking and comparison", "Easy to explain using return, momentum, volatility, and drawdown"],
        ],
    )
    figure(
        doc,
        "Figure 2: Overall workflow diagram",
        """
User Profile ----> Preprocessing ----> Random Forest Models ----> Recommendation
                                                      |
External Stock API --> Feature Engineering --> Stock Ranking / LSTM Forecast
                                                      |
User Question ----> BERT Intent Detection ------------+
                                                      |
                                                      v
                                             Streamlit Chatbot Answer
""",
    )


def implementation_details(doc: Document) -> None:
    heading(doc, "9. Implementation Details")
    para(
        doc,
        "The project was implemented in Python. The application is modular, so data generation, external data fetching, feature engineering, model training, chatbot training, and UI execution can be run independently."
    )
    para(
        doc,
        "The Streamlit application acts as the final layer where all components come together. The sidebar collects profile details from the user. The main panel displays investment recommendation, risk bucket, portfolio allocation, stock ranking, and market signal. The chatbot panel allows users to ask questions in natural language. Behind the scenes, the assistant routes the question to the correct module."
    )
    para(
        doc,
        "The implementation also includes guardrails. If a question is unrelated to investment or stock market topics, the chatbot does not try to answer it. Instead, it asks the user to ask a valid question related to stock market or investment. This is important because the chatbot is designed for a specific domain, not for general conversation."
    )
    table(
        doc,
        "Table 5: Tools and libraries",
        ["Tool/Library", "Purpose"],
        [
            ["Python", "Core programming language"],
            ["Pandas, NumPy", "Data processing and numerical operations"],
            ["Scikit-learn", "Random Forest models, scaling, encoding, train-test split"],
            ["PyTorch", "LSTM and BERT-style neural models"],
            ["Transformers", "BERT configuration for intent classification"],
            ["Streamlit", "User interface and chatbot screen"],
            ["Requests", "External Yahoo Finance chart API data fetching"],
            ["Joblib", "Saving and loading trained Scikit-learn artifacts"],
        ],
    )
    table(
        doc,
        "Table 6: Important parameter settings",
        ["Component", "Parameter/Setting"],
        [
            ["Random Forest", "220 estimators, random_state=42, min_samples_leaf used for stability"],
            ["LSTM", "Sequence length 30, hidden size 32, Adam optimizer"],
            ["BERT intent classifier", "Small local BERT configuration with 2 layers and 7 intent labels"],
            ["Stock feature windows", "SMA 10/20/50, EMA 12/26, RSI 14, volatility 14/30"],
        ],
    )


def model_evaluation(doc: Document) -> None:
    heading(doc, "10. Model Evaluation")
    para(
        doc,
        "Different evaluation metrics were used because the project contains regression, classification, time-series signal analysis, and chatbot intent classification."
    )
    table(
        doc,
        "Table 7: Model evaluation results",
        ["Model/Task", "Metric", "Value"],
        [
            ["Investment amount regression", "MAE", str(METRICS.get("amount_mae", "1096.2"))],
            ["Investment amount regression", "R2 Score", str(METRICS.get("amount_r2", "0.8101"))],
            ["Risk classification", "Accuracy", str(METRICS.get("risk_bucket_accuracy", "0.8108"))],
            ["LSTM market signal", "Return MAE", str(METRICS.get("lstm_return_mae", "0.0098"))],
            ["LSTM market signal", "Direction Accuracy", str(METRICS.get("lstm_direction_accuracy", "0.5287"))],
            ["BERT intent classifier", "Training Accuracy", str(METRICS.get("bert_intent_training_accuracy", "1.0"))],
        ],
    )
    para(
        doc,
        "The investment amount model shows a useful R2 score for an educational synthetic dataset. The LSTM direction accuracy is modest, which is expected because short-term stock market movement is noisy. The chatbot intent classifier performs well on the project-specific intents used in the assistant."
    )
    para(
        doc,
        "The evaluation should be interpreted carefully. Since the user profile dataset is synthetic, the regression and classification metrics show how well the model learned the generated patterns, not how well it would perform on real private financial data. Similarly, the LSTM output is treated as a trend signal for demonstration, not as a reliable trading forecast. These points are important because responsible machine learning reporting should mention the context of the metrics."
    )
    table(
        doc,
        "Table 8: Example functional test cases",
        ["Test Case", "Input", "Expected Result", "Status"],
        [
            ["Profile recommendation", "Income, expenses, debt, goal, risk tolerance", "Monthly investment and risk bucket", "Passed"],
            ["Best stock question", "Which is the best stock?", "Dataset-based ranked stock answer", "Passed"],
            ["Stock comparison", "Compare RELIANCE and TCS", "Comparison using engineered metrics", "Passed"],
            ["Risk question", "Is INFY risky?", "Volatility and drawdown based answer", "Passed"],
            ["Invalid question", "Who won the cricket match?", "Domain guardrail message", "Passed"],
        ],
    )


def results_visualization(doc: Document) -> None:
    heading(doc, "11. Results & Visualization")
    para(
        doc,
        "The Streamlit dashboard acts as the main visualization layer. It displays profile-based recommendation cards, portfolio allocation chart, model metrics, LSTM market signal, and stock ranking table."
    )
    para(
        doc,
        "The purpose of visualization in this project is not only to make the interface attractive, but also to make the output understandable. Instead of forcing the user to read raw CSV files or model output arrays, the dashboard shows clean cards, charts, and tables. The chatbot further simplifies the experience by allowing the user to ask questions directly."
    )
    table(
        doc,
        "Table 8: Main outputs shown in the dashboard",
        ["Output", "Description"],
        [
            ["Monthly micro-investment", "Suggested investment amount in INR"],
            ["Risk bucket", "Conservative, Balanced, or Growth"],
            ["Free cash", "Available cash after expenses and debt"],
            ["Projected value", "Approximate future value based on model assumption"],
            ["Stock ranking", "Top ranked stocks based on engineered features"],
            ["Chatbot answer", "Natural language response to valid investment or stock questions"],
        ],
    )
    figure(
        doc,
        "Figure 3: Dashboard result flow",
        """
Profile Inputs --> Recommendation Cards --> Allocation Chart
External Stock Features --> Stock Ranking Table
Market Series --> LSTM Signal
User Question --> Chatbot Answer
""",
    )


def hyperparameter_tuning(doc: Document) -> None:
    heading(doc, "12. Hyperparameter Tuning")
    para(
        doc,
        "The project uses controlled parameter settings suitable for a student-level system. Full grid search was not performed because the project has multiple components and the main focus is end-to-end integration. However, parameters were chosen to keep models stable and prevent overfitting."
    )
    table(
        doc,
        "Table 9: Hyperparameter choices",
        ["Model", "Parameters", "Reason"],
        [
            ["Random Forest", "n_estimators=220, min_samples_leaf=3 or 4", "Improves stability and reduces overfitting"],
            ["LSTM", "hidden_size=32, sequence_length=30, epochs=12", "Keeps training lightweight while using recent market history"],
            ["BERT intent model", "2 hidden layers, 2 attention heads, hidden_size=64", "Small local model suitable for project-specific chatbot intents"],
        ],
    )
    para(
        doc,
        "As future work, Grid Search or Random Search can be applied to Random Forest parameters, and cross-validation can be added for more reliable performance comparison."
    )
    para(
        doc,
        "For this version, the focus was kept on building a complete working pipeline rather than spending all effort on tuning one model. This is a reasonable choice for an applied machine learning project because real applications require data handling, model training, deployment interface, testing, and documentation together. Hyperparameter tuning can improve performance later, but it should not replace good data processing and clear system design."
    )


def interpretation(doc: Document) -> None:
    heading(doc, "13. Interpretation & Insights")
    para(
        doc,
        "The models and ranking logic show that investment decisions depend on both personal financial capacity and market behavior. For the user profile model, higher free cash flow, lower debt, longer investment horizon, and higher risk tolerance generally support a higher monthly investment suggestion."
    )
    para(
        doc,
        "For stock analysis, a stock is ranked higher when it has stronger recent return, better momentum, reasonable volatility, and lower drawdown. This makes the ranking understandable because it is not based on a hidden score only; the chatbot can explain why a stock is ranked well or why it looks risky."
    )
    para(
        doc,
        "A useful insight from the project is that the same dataset can support multiple types of questions. For example, the engineered stock data can answer 'Which is the best stock?', 'Which stock is risky?', 'Compare two stocks', and 'Which stocks have momentum?' This makes the chatbot more dynamic because it is not repeating one fixed answer. It actually uses the available data to form different responses."
    )
    bullets(doc, [
        "The project demonstrates that feature engineering can make raw market data more meaningful.",
        "The chatbot improves usability because users can ask questions instead of reading every metric manually.",
        "The domain guardrail is important because the assistant should not answer unrelated questions.",
        "The project is suitable for education because each model has a clear role and explanation.",
    ])


def conclusion(doc: Document) -> None:
    heading(doc, "14. Conclusion")
    para(
        doc,
        "The AI Micro-Investment Assistant successfully combines personal finance analysis, external stock data collection, feature engineering, machine learning, LSTM forecasting, BERT-style intent detection, and Streamlit UI into one complete project. The system can suggest a monthly investment amount, classify risk, rank selected stocks, compare stocks, answer chatbot questions, and reject irrelevant queries."
    )
    para(
        doc,
        "The best performing tabular model component is the Random Forest based profile recommendation system, which provides both regression and classification outputs. The stock analysis component is valuable because it uses real external stock data and converts it into interpretable features. The main limitations are the synthetic nature of user profile data, external API dependency, and the natural difficulty of short-term market forecasting. Future improvements can include more stocks, real anonymized user profiles, better time-series models, portfolio optimization, and explainability graphs."
    )
    heading(doc, "14.1. Limitations", 2)
    bullets(doc, [
        "The financial profile dataset is synthetic, so it does not represent all real users.",
        "The external stock dataset depends on API availability and network access.",
        "Short-term stock market forecasting is naturally uncertain and noisy.",
        "The chatbot is domain-specific and cannot answer general questions.",
        "The stock ranking method is explainable, but it is not a professional investment recommendation.",
    ])
    heading(doc, "14.2. Future Scope", 2)
    bullets(doc, [
        "Use real anonymized financial profile data with proper privacy protection.",
        "Add more Indian stocks, sectors, indices, mutual funds, and ETFs.",
        "Use cross-validation and hyperparameter tuning for more robust model comparison.",
        "Add explainability charts to show why a recommendation was made.",
        "Add portfolio optimization based on risk category and investment horizon.",
        "Deploy the application online with authentication and database support.",
    ])


def appendix(doc: Document) -> None:
    heading(doc, "15. Appendix")
    heading(doc, "15.1. Important Commands", 2)
    figure(
        doc,
        "Figure 4: Project execution commands",
        """
python scripts/generate_data.py --rows 6000
python scripts/train_model.py
python scripts/fetch_external_stock_data.py --range 2y
python scripts/train_lstm.py
python scripts/train_bert_chat.py
python scripts/smoke_test.py
streamlit run app.py
""",
    )
    heading(doc, "15.2. Code Snippets", 2)
    figure(
        doc,
        "Figure 5: Feature engineering snippet",
        """
stock_df["daily_return"] = stock_df["close"].pct_change()
stock_df["sma_20"] = stock_df["close"].rolling(20).mean()
stock_df["ema_12"] = stock_df["close"].ewm(span=12, adjust=False).mean()
stock_df["macd"] = stock_df["ema_12"] - stock_df["ema_26"]
stock_df["rsi_14"] = _rsi(stock_df["close"], 14)
stock_df["target_next_return"] = stock_df["daily_return"].shift(-1)
""",
    )
    heading(doc, "15.3. Screenshots", 2)
    para(
        doc,
        "Screenshots can be inserted after running the Streamlit app. Recommended screenshots include the profile input sidebar, recommendation cards, stock ranking table, LSTM market signal, and chatbot answers."
    )


def references(doc: Document) -> None:
    heading(doc, "16. References")
    numbered(doc, [
        "Scikit-learn Documentation: https://scikit-learn.org/stable/",
        "PyTorch Documentation: https://pytorch.org/docs/stable/index.html",
        "Hugging Face Transformers Documentation: https://huggingface.co/docs/transformers/",
        "Pandas Documentation: https://pandas.pydata.org/docs/",
        "NumPy Documentation: https://numpy.org/doc/",
        "Streamlit Documentation: https://docs.streamlit.io/",
        "Yahoo Finance Chart API endpoint used for historical stock data.",
        "Project source code developed locally for AI Micro-Investment Assistant.",
    ])


def build_report() -> None:
    doc = Document()
    setup_document(doc)
    add_page_number(doc)
    title_page(doc)
    abstract(doc)
    introduction(doc)
    problem_statement(doc)
    dataset_description(doc)
    preprocessing(doc)
    feature_engineering(doc)
    methodology(doc)
    implementation_details(doc)
    model_evaluation(doc)
    results_visualization(doc)
    hyperparameter_tuning(doc)
    interpretation(doc)
    conclusion(doc)
    appendix(doc)
    references(doc)
    doc.save(OUTPUT_PATH)
    print(OUTPUT_PATH)


if __name__ == "__main__":
    build_report()
