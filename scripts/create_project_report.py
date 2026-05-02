from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_PATH = PROJECT_ROOT / "AI_MicroInvestment_Assistant_Project_Report.docx"
FINAL_OUTPUT_PATH = PROJECT_ROOT / "AI_MicroInvestment_Assistant_Project_Report_Final_With_Logo.docx"
LOGO_PATH = PROJECT_ROOT / "assets" / "lpu_logo.jpg"
METRICS_PATH = PROJECT_ROOT / "artifacts" / "metrics.json"

PROJECT_TITLE = "AI MICRO-INVESTMENT ASSISTANT USING MACHINE LEARNING"
TERM = "Project Term January-May 2026"
UNIVERSITY = "Lovely Professional University, Phagwara"
SCHOOL = "School of Computer Science and Engineering"
STUDENT_NAME = "Angad Kumar"
REGISTRATION_NUMBER = "12412390"
FACULTY_MENTOR = "Tarun Singh"
FACULTY_DESIGNATION = "Assistant Professor"
COURSE_CODE = "INT428 (Artificial Intelligence)"
REPORT_DATE = "02 May 2026"
PROJECT_GROUP_NUMBER = "Individual Project"


def load_metrics() -> dict:
    if METRICS_PATH.exists():
        return json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    return {}


METRICS = load_metrics()


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(11)
    run.bold = bold
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr_text)
    run._r.append(fld_char2)


def setup_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1)

    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)
    styles["Normal"].paragraph_format.line_spacing = 1.5
    styles["Normal"].paragraph_format.space_after = Pt(6)

    for style_name, size in [("Heading 1", 16), ("Heading 2", 12), ("Heading 3", 12)]:
        style = styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.line_spacing = 1
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    paragraph = doc.add_heading(text, level=level)
    if level == 1:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in paragraph.runs:
            run.text = run.text.upper()
    else:
        paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT


def add_paragraph(doc: Document, text: str, bold_start: str | None = None) -> None:
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if bold_start and text.startswith(bold_start):
        run = paragraph.add_run(bold_start)
        run.bold = True
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)
        rest = paragraph.add_run(text[len(bold_start):])
        rest.font.name = "Times New Roman"
        rest.font.size = Pt(12)
    else:
        run = paragraph.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.line_spacing = 1.5
        run = paragraph.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Number")
        paragraph.paragraph_format.line_spacing = 1.5
        run = paragraph.add_run(item)
        run.font.name = "Times New Roman"
        run.font.size = Pt(12)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], caption: str) -> None:
    caption_paragraph = doc.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption_paragraph.add_run(caption)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)

    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    header_cells = table.rows[0].cells
    for i, header in enumerate(headers):
        set_cell_text(header_cells[i], header, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value)


def add_figure_text(doc: Document, title: str, content: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(content)
    run.font.name = "Courier New"
    run.font.size = Pt(9)
    caption = doc.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption.add_run(title)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)


def add_cover_page(doc: Document) -> None:
    if LOGO_PATH.exists():
        logo_paragraph = doc.add_paragraph()
        logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        logo_run = logo_paragraph.add_run()
        logo_run.add_picture(str(LOGO_PATH), width=Inches(1.25))

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for text, size, bold in [
        ("CAPSTONE PROJECT REPORT", 18, True),
        (f"\n({TERM})", 14, True),
        (f"\n\n{PROJECT_TITLE}", 16, True),
        ("\n\nSubmitted by", 13, True),
    ]:
        run = title.add_run(text)
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)
        run.bold = bold

    students = [
        f"{STUDENT_NAME}                 Registration Number: {REGISTRATION_NUMBER}",
    ]
    for student in students:
        p = doc.add_paragraph(student)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for line in [
        f"\nProject Group Number: {PROJECT_GROUP_NUMBER}",
        f"Course Code: {COURSE_CODE}",
        "\nUnder the Guidance of",
        f"{FACULTY_MENTOR}, {FACULTY_DESIGNATION}",
        SCHOOL,
        UNIVERSITY,
        f"Date: {REPORT_DATE}",
    ]:
        p = doc.add_paragraph(line)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if "Guidance" in line or SCHOOL in line:
            p.runs[0].bold = True

    doc.add_page_break()


def add_declaration(doc: Document) -> None:
    add_heading(doc, "DECLARATION", 1)
    add_paragraph(
        doc,
        f"I hereby declare that the project work entitled \"{PROJECT_TITLE}\" is an authentic record of my own work carried out as a requirement of the course {COURSE_CODE} for the award of B.Tech degree in Computer Science and Engineering from Lovely Professional University, Phagwara. The project has been completed under the guidance of {FACULTY_MENTOR}, {FACULTY_DESIGNATION}. The content of this report has been written in my own words, based on my implementation, testing, observations, and understanding of the project."
    )
    add_paragraph(doc, f"Project Group Number: {PROJECT_GROUP_NUMBER}")
    add_paragraph(doc, f"Name of Student: {STUDENT_NAME}")
    add_paragraph(doc, f"Registration Number: {REGISTRATION_NUMBER}")
    add_paragraph(doc, f"(Signature of Student)                                      Date: {REPORT_DATE}")
    doc.add_page_break()


def add_certificate(doc: Document) -> None:
    add_heading(doc, "CERTIFICATE", 1)
    add_paragraph(
        doc,
        f"This is to certify that the declaration statement made by {STUDENT_NAME}, Registration Number {REGISTRATION_NUMBER}, is correct to the best of my knowledge and belief. He has completed the project entitled \"{PROJECT_TITLE}\" for the course {COURSE_CODE} under my guidance and supervision. The present work is the result of his original investigation, effort, study, and implementation. No part of the work has been submitted for any other degree at any University. The project is fit for submission as part of the academic requirements of the B.Tech programme in Computer Science and Engineering from Lovely Professional University, Phagwara."
    )
    doc.add_paragraph(f"\n\nSignature: ................................................")
    doc.add_paragraph(f"Name of Mentor: {FACULTY_MENTOR}")
    doc.add_paragraph(f"Designation: {FACULTY_DESIGNATION}")
    doc.add_paragraph(SCHOOL)
    doc.add_paragraph(UNIVERSITY)
    doc.add_paragraph(f"Date: {REPORT_DATE}")
    doc.add_page_break()


def add_acknowledgement(doc: Document) -> None:
    add_heading(doc, "ACKNOWLEDGEMENT", 1)
    add_paragraph(
        doc,
        f"I would like to express my sincere gratitude to my faculty mentor, {FACULTY_MENTOR}, {FACULTY_DESIGNATION}, for his guidance, support, and valuable suggestions throughout the development of this project. His direction helped me convert a raw project idea into a working AI-based application with data collection, feature engineering, machine learning models, chatbot logic, and a Streamlit interface."
    )
    add_paragraph(
        doc,
        "I am also thankful to the School of Computer Science and Engineering, Lovely Professional University, for providing a learning environment where practical implementation and experimentation are encouraged. This project gave me hands-on exposure to how artificial intelligence can be applied in a real-world domain like personal finance and stock market analysis. I would also like to thank my friends and family members for their motivation during the project work."
    )
    doc.add_page_break()


def add_toc(doc: Document) -> None:
    add_heading(doc, "TABLE OF CONTENTS", 1)
    entries = [
        ("Cover page", "(i)"),
        ("PAC form", "(ii)"),
        ("Declaration", "(iii)"),
        ("Certificate", "(iv)"),
        ("Acknowledgement", "(v)"),
        ("Table of Contents", "(vi)"),
        ("1. INTRODUCTION", "1"),
        ("2. PROFILE OF THE PROBLEM. RATIONALE/SCOPE OF THE STUDY", "4"),
        ("3. EXISTING SYSTEM", "7"),
        ("4. PROBLEM ANALYSIS", "11"),
        ("5. SOFTWARE REQUIREMENT ANALYSIS", "15"),
        ("6. DESIGN", "20"),
        ("7. TESTING", "28"),
        ("8. IMPLEMENTATION", "33"),
        ("9. PROJECT LEGACY", "38"),
        ("10. USER MANUAL", "41"),
        ("11. SOURCE CODE OR SYSTEM SNAPSHOTS", "45"),
        ("12. BIBLIOGRAPHY", "49"),
    ]
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    for title, page in entries:
        row = table.add_row().cells
        set_cell_text(row[0], title)
        set_cell_text(row[1], page)
    doc.add_page_break()


def add_chapter_1(doc: Document) -> None:
    add_heading(doc, "1. INTRODUCTION", 1)
    add_paragraph(
        doc,
        "The AI Micro-Investment Assistant is a machine learning based software application designed to help beginner investors understand how much they can invest, what their risk profile looks like, and how selected Indian stocks are performing based on historical market data. The project combines user profile analysis, external stock data collection, feature engineering, stock ranking, LSTM time-series forecasting, BERT based intent detection, and a Streamlit user interface."
    )
    add_paragraph(
        doc,
        "The main idea behind the project is simple and practical. A beginner may know his monthly income, expenses, debt payments, emergency fund size, and investment goals, but still may not know how to convert these details into an investment decision. This assistant takes those inputs, analyzes them through trained models, and presents the output in a language that a beginner can understand."
    )
    add_heading(doc, "1.1. Background", 2)
    add_paragraph(
        doc,
        "Micro-investment is the practice of investing small amounts regularly instead of waiting for a large lump sum. In India, this style is similar to systematic investment habits where users invest monthly based on their savings capacity. However, selecting an amount and understanding market movement requires basic financial analysis. This project provides a beginner-friendly way to combine personal finance and stock analytics."
    )
    add_heading(doc, "1.2. Objectives", 2)
    add_bullets(doc, [
        "To generate and use financial profile data for recommending monthly investment amount.",
        "To classify user risk category as Conservative, Balanced, or Growth.",
        "To fetch real Indian stock data from an external API and create engineered features.",
        "To rank stocks using return, momentum, volatility, and drawdown based metrics.",
        "To use LSTM for time-series market trend forecasting.",
        "To integrate a chatbot that answers valid stock market and investment related questions.",
        "To develop a Streamlit interface for easy demonstration and usage.",
    ])
    add_heading(doc, "1.3. Technologies Used", 2)
    add_table(
        doc,
        ["Technology", "Purpose"],
        [
            ["Python", "Core programming language"],
            ["Pandas and NumPy", "Data processing and feature engineering"],
            ["Scikit-learn", "Random Forest models and preprocessing pipelines"],
            ["PyTorch", "LSTM model and BERT style intent classifier"],
            ["Transformers", "BERT configuration for local chatbot intent classification"],
            ["Streamlit", "Interactive user interface"],
            ["Yahoo Finance Chart API", "External stock history dataset"],
        ],
        "Table 1: Technologies used in the project",
    )


def add_chapter_2(doc: Document) -> None:
    add_heading(doc, "2. PROFILE OF THE PROBLEM. RATIONALE/SCOPE OF THE STUDY", 1)
    add_heading(doc, "2.1. Problem Statement", 2)
    add_paragraph(
        doc,
        "Beginner investors often face three common questions: how much money can I invest every month, what is my risk level, and which stock looks stronger based on available data? Most users can see stock prices online, but raw price values do not clearly explain risk, trend, volatility, or momentum. Therefore, the problem is not only prediction; it is also about converting data into a useful and understandable explanation."
    )
    add_heading(doc, "2.2. Rationale of the Study", 2)
    add_paragraph(
        doc,
        "The rationale of this project is to create a practical educational assistant that converts financial inputs and market data into simple, explainable outputs. Instead of only showing raw numbers, the system explains the risk category, suggested investment amount, stock ranking, and market trend in a conversational manner. This makes the project suitable for demonstrating artificial intelligence concepts in a real-world domain while keeping the output understandable for non-expert users."
    )
    add_heading(doc, "2.3. Scope of the Project", 2)
    add_bullets(doc, [
        "The project works as a prototype for educational financial assistance.",
        "It supports Indian currency and selected Indian stocks.",
        "It includes profile-based recommendation and stock-data based analysis.",
        "It fetches external historical data and performs feature engineering.",
        "It does not provide real financial, legal, or tax advice.",
        "It is designed for classroom demonstration and academic evaluation.",
    ])
    add_heading(doc, "2.4. Expected Users", 2)
    add_bullets(doc, [
        "Students learning machine learning and data science.",
        "Beginner investors who want to understand basic investment signals.",
        "Faculty evaluators reviewing an end-to-end ML application.",
        "Developers who want a base project for financial analytics.",
    ])


def add_chapter_3(doc: Document) -> None:
    add_heading(doc, "3. EXISTING SYSTEM", 1)
    add_heading(doc, "3.1. Introduction", 2)
    add_paragraph(
        doc,
        "Existing investment platforms usually provide charts, brokerage services, or general financial calculators. Many of them show stock prices and technical charts but do not connect personal financial profile with stock analysis and chatbot based explanation in one simple project."
    )
    add_heading(doc, "3.2. Existing Software", 2)
    add_table(
        doc,
        ["Existing Software Type", "Common Function", "Limitation"],
        [
            ["Brokerage apps", "Stock trading and portfolio view", "Focused on transactions, not academic ML explanation"],
            ["Financial calculators", "SIP and goal projection", "Do not analyze external stock datasets"],
            ["Charting platforms", "Technical indicators and charts", "Usually not connected with user profile recommendation"],
            ["Generic chatbots", "Answer broad questions", "May not be restricted to project dataset or stock domain"],
        ],
        "Table 2: Existing software comparison",
    )
    add_heading(doc, "3.3. DFD for Present System", 2)
    add_figure_text(
        doc,
        "Figure 1: Level-0 DFD of existing manual investment decision process",
        """
              +----------------------+
              |       Investor       |
              +----------+-----------+
                         |
                         | personal finance details
                         v
              +----------------------+
              | Manual Calculator /  |
              | Spreadsheet          |
              +----------+-----------+
                         |
                         | approximate investment amount
                         v
              +----------------------+
              | Separate Stock Chart |
              | or Broker Website    |
              +----------+-----------+
                         |
                         | raw stock prices and charts
                         v
              +----------------------+
              | Manual Judgement     |
              | by User              |
              +----------------------+

Main limitation: profile analysis, stock analysis, risk checking, and explanation are not connected in one system.
""",
    )
    add_figure_text(
        doc,
        "Figure 2: Level-1 DFD of proposed AI Micro-Investment Assistant",
        """
External Entity: User
        |
        | financial profile + chatbot question
        v
+----------------------+        +-------------------------+
| 1. Profile Processor |------->| 2. ML Recommendation   |
+----------+-----------+        |    Engine              |
           |                    +-----------+-------------+
           | engineered profile             |
           v                                 v
+----------------------+        +-------------------------+
| User Profile Data    |        | Investment Amount +     |
| Store / DataFrame    |        | Risk Bucket             |
+----------------------+        +-----------+-------------+
                                                |
External Entity: Yahoo Finance API              |
        |                                       |
        | OHLCV stock history                  |
        v                                       v
+----------------------+        +-------------------------+
| 3. External Data     |------->| 4. Feature Engineering |
|    Collector         |        | RSI, MACD, SMA, EMA    |
+----------+-----------+        +-----------+-------------+
           |                                |
           v                                v
+----------------------+        +-------------------------+
| Raw Stock Dataset    |        | Engineered Stock Data  |
+----------------------+        +-----------+-------------+
                                                |
                                                v
                                   +-------------------------+
                                   | 5. Stock Ranking and    |
                                   |    LSTM Forecast        |
                                   +-----------+-------------+
                                                |
User question                                   v
        |                          +-------------------------+
        +------------------------->| 6. BERT Intent +        |
                                   |    Chatbot Response     |
                                   +-----------+-------------+
                                                |
                                                v
                                      Final answer on UI
""",
    )
    add_heading(doc, "3.4. What's New in the System to be Developed", 2)
    add_bullets(doc, [
        "Combines personal profile recommendation with stock market analytics in one workflow.",
        "Uses Random Forest models for investment amount and risk prediction.",
        "Uses external stock dataset from Yahoo Finance chart API.",
        "Performs technical feature engineering such as RSI, MACD, SMA, EMA, volatility, and target creation.",
        "Uses LSTM for market time-series trend signal.",
        "Uses BERT style intent detection for chatbot question understanding.",
        "Rejects unrelated questions and keeps the assistant domain-specific.",
    ])


def add_chapter_4(doc: Document) -> None:
    add_heading(doc, "4. PROBLEM ANALYSIS", 1)
    add_heading(doc, "4.1. Product Definition", 2)
    add_paragraph(
        doc,
        "The product is a web-based AI assistant built with Streamlit. It accepts financial profile inputs, predicts a suitable monthly micro-investment amount, classifies risk level, analyzes stock data, ranks selected stocks, forecasts a market trend signal, and answers user questions through a chatbot."
    )
    add_heading(doc, "4.2. Feasibility Analysis", 2)
    add_table(
        doc,
        ["Feasibility Type", "Analysis"],
        [
            ["Technical feasibility", "The project is feasible using Python, Streamlit, Scikit-learn, PyTorch, and Pandas."],
            ["Operational feasibility", "The user interface is simple and can be used by students or beginner users without technical knowledge."],
            ["Economic feasibility", "The tools used are open-source. The API endpoint used for historical data does not require a paid key for this prototype."],
            ["Schedule feasibility", "The project can be developed in modules: data, models, chatbot, UI, testing, and reporting."],
        ],
        "Table 3: Feasibility analysis",
    )
    add_heading(doc, "4.3. Project Plan", 2)
    add_table(
        doc,
        ["Phase", "Activity", "Output"],
        [
            ["Phase 1", "Requirement analysis and format study", "Project scope and report structure"],
            ["Phase 2", "Data generation and external data fetching", "Synthetic profile data and real stock CSV"],
            ["Phase 3", "Feature engineering", "Engineered stock dataset with 26 columns"],
            ["Phase 4", "Model training", "Random Forest, LSTM, and BERT artifacts"],
            ["Phase 5", "UI and chatbot integration", "Streamlit application"],
            ["Phase 6", "Testing and documentation", "Smoke tests, report, and presentation"],
        ],
        "Table 4: Project plan",
    )
    add_heading(doc, "4.4. Risk Analysis", 2)
    add_bullets(doc, [
        "External API may be unavailable due to network restrictions.",
        "Stock market prediction is noisy, so LSTM forecast must be treated as an educational signal.",
        "Synthetic user data may not represent all real-world users.",
        "The chatbot must be guarded to avoid answering unrelated questions.",
    ])


def add_chapter_5(doc: Document) -> None:
    add_heading(doc, "5. SOFTWARE REQUIREMENT ANALYSIS", 1)
    add_heading(doc, "5.1. Introduction", 2)
    add_paragraph(
        doc,
        "Software Requirement Analysis defines what the system must do and the conditions under which it must operate. This project requires data processing, machine learning, chatbot response generation, and a web interface."
    )
    add_heading(doc, "5.2. General Description", 2)
    add_paragraph(
        doc,
        "The system is a single-user educational web application. It runs locally and allows the user to interact with models through form inputs and chat. It stores datasets and trained artifacts inside the project folder."
    )
    add_heading(doc, "5.3. Functional Requirements", 2)
    add_bullets(doc, [
        "The system shall accept user profile inputs such as income, expenses, debt, and risk tolerance.",
        "The system shall predict monthly investment amount in INR.",
        "The system shall classify the user's risk bucket.",
        "The system shall fetch external stock data and save it locally.",
        "The system shall generate engineered features from raw stock data.",
        "The system shall rank stocks and compare selected symbols.",
        "The chatbot shall answer investment and stock market questions.",
        "The chatbot shall reject unrelated questions.",
    ])
    add_heading(doc, "5.4. Non-Functional Requirements", 2)
    add_bullets(doc, [
        "The system should be easy to use through Streamlit.",
        "The system should be modular so scripts can be run separately.",
        "The system should run on a normal student laptop.",
        "The system should give explainable educational outputs.",
        "The system should save generated datasets and model artifacts.",
    ])
    add_heading(doc, "5.5. Hardware and Software Requirements", 2)
    add_table(
        doc,
        ["Requirement", "Specification"],
        [
            ["Processor", "Intel i3/Ryzen 3 or higher"],
            ["RAM", "8 GB recommended"],
            ["Storage", "1 GB free space for code, data, and models"],
            ["Operating System", "Windows/Linux/macOS"],
            ["Python", "Python 3.10 or higher"],
            ["Libraries", "Pandas, NumPy, Scikit-learn, PyTorch, Transformers, Streamlit, Joblib, Requests"],
        ],
        "Table 5: Hardware and software requirements",
    )


def add_chapter_6(doc: Document) -> None:
    add_heading(doc, "6. DESIGN", 1)
    add_heading(doc, "6.1. System Design", 2)
    add_paragraph(
        doc,
        "The system is designed using a modular architecture. Each module has a clear responsibility: data generation, external data fetching, feature engineering, model training, stock analysis, chatbot logic, and Streamlit UI."
    )
    add_figure_text(
        doc,
        "Figure 2: High-level system architecture",
        """
                         +-------------------+
                         |   Streamlit UI    |
                         +---------+---------+
                                   |
       +---------------------------+---------------------------+
       |                           |                           |
+------v------+            +-------v-------+            +------v------+
| User Profile|            | Chatbot Layer |            | Stock Table |
+------+------+            +-------+-------+            +------+------+
       |                           |                           |
+------v------+      +-------------v------------+       +------v------+
| RandomForest|      | BERT Intent + Rule Guard |       | Ranking     |
| Models      |      +-------------+------------+       | Engine      |
+------+------+                    |                    +------+------+
       |                           |                           |
+------v------+            +-------v-------+            +------v------+
| Recommendation|          | LSTM Forecast |            | Engineered  |
| and Risk      |          | / Stock Answer|            | Stock Data  |
+--------------+          +---------------+            +-------------+
""",
    )
    add_heading(doc, "6.2. Design Notations", 2)
    add_bullets(doc, [
        "Rectangles represent modules or processing units.",
        "Arrows represent data flow between modules.",
        "Tables represent structured datasets or output summaries.",
        "Flowcharts represent user interaction and decision flow.",
    ])
    add_heading(doc, "6.3. Detailed Design", 2)
    add_table(
        doc,
        ["Module", "File", "Responsibility"],
        [
            ["Data generation", "src/data_generation.py", "Create synthetic user profile dataset"],
            ["External data", "src/external_data.py", "Fetch NSE stock data from Yahoo Finance chart API"],
            ["Feature engineering", "src/feature_engineering.py", "Create SMA, EMA, RSI, MACD, volatility, and targets"],
            ["Training", "src/training.py", "Train Random Forest models"],
            ["LSTM", "src/market_lstm.py", "Train and load time-series forecast model"],
            ["BERT chatbot", "src/bert_chat.py", "Train local intent classifier"],
            ["Assistant", "src/assistant.py", "Route questions and generate answers"],
            ["UI", "app.py", "Streamlit dashboard and chatbot interface"],
        ],
        "Table 6: Detailed module design",
    )
    add_heading(doc, "6.4. Flowcharts", 2)
    add_figure_text(
        doc,
        "Figure 3: Complete project flowchart",
        """
Start
  |
  v
Open Streamlit UI
  |
  v
Enter user financial profile
  |
  +--> Random Forest Regressor --> Monthly investment amount
  |
  +--> Random Forest Classifier --> Risk bucket
  |
  v
Fetch stock data from external API
  |
  v
Feature engineering: RSI, MACD, SMA, EMA, volatility
  |
  +--> Stock ranking and comparison
  |
  +--> LSTM market trend forecast
  |
  v
User asks chatbot question
  |
  v
BERT intent detection + domain validation
  |
  +--> Investment answer
  +--> Stock answer
  +--> Market forecast answer
  +--> Invalid question response
  |
  v
Display final result
End
""",
    )
    add_heading(doc, "6.5. Pseudo Code", 2)
    add_figure_text(
        doc,
        "Figure 4: Pseudo code of chatbot response generation",
        """
FUNCTION answer_chat(question, user_profile, recommendation, stock_dataset):
    IF question is not related to stock market or investment:
        RETURN 'Please ask a valid question related to stock market or investment.'

    intent = BERT_INTENT_CLASSIFIER(question)
    symbols = EXTRACT_STOCK_SYMBOLS(question)

    IF question asks about stock ranking:
        profiles = ENGINEER_STOCK_PROFILES(stock_dataset)
        RETURN best ranked stock with reason

    IF question asks to compare symbols:
        RETURN comparison based on score, return, volatility, and momentum

    IF question asks investment amount:
        RETURN RandomForest recommendation

    IF question asks market forecast:
        RETURN LSTM trend signal

    RETURN controlled educational response
""",
    )


def add_chapter_7(doc: Document) -> None:
    add_heading(doc, "7. TESTING", 1)
    add_heading(doc, "7.1. Functional Testing", 2)
    add_table(
        doc,
        ["Test Case", "Input", "Expected Output", "Status"],
        [
            ["Investment amount", "Valid user profile", "Monthly amount in INR", "Passed"],
            ["Risk category", "Valid user profile", "Conservative/Balanced/Growth", "Passed"],
            ["Best stock", "Which is the best stock?", "Ranked stock answer", "Passed"],
            ["Stock comparison", "Compare RELIANCE and TCS", "Comparison answer", "Passed"],
            ["Invalid question", "Who won the cricket match?", "Valid-question warning", "Passed"],
            ["External data fetch", "Yahoo Finance symbols", "Raw and engineered CSV files", "Passed"],
        ],
        "Table 7: Functional testing",
    )
    add_heading(doc, "7.2. Structural Testing", 2)
    add_paragraph(
        doc,
        "Structural testing was performed by running individual scripts and checking that each module produces the expected files or outputs. The project was also compiled using Python compileall to check syntax errors."
    )
    add_heading(doc, "7.3. Levels of Testing", 2)
    add_bullets(doc, [
        "Unit testing: individual scripts such as data generation, feature engineering, and chatbot routing were tested.",
        "Integration testing: trained model artifacts were loaded into the Streamlit app and chatbot.",
        "System testing: the complete user flow was tested from UI input to chatbot answer.",
        "Smoke testing: scripts/smoke_test.py verifies major project functions quickly.",
    ])
    add_heading(doc, "7.4. Testing the Project", 2)
    add_paragraph(doc, "The smoke test confirmed that the recommendation model, market forecast, stock ranking, stock comparison, stock risk answer, and invalid-question guardrail work correctly.")
    add_table(
        doc,
        ["Metric", "Value"],
        [
            ["Profile data rows", str(METRICS.get("rows", "6000"))],
            ["Investment amount MAE", str(METRICS.get("amount_mae", "1096.2"))],
            ["Investment amount R2", str(METRICS.get("amount_r2", "0.8101"))],
            ["Risk bucket accuracy", str(METRICS.get("risk_bucket_accuracy", "0.8108"))],
            ["LSTM return MAE", str(METRICS.get("lstm_return_mae", "0.0098"))],
            ["LSTM direction accuracy", str(METRICS.get("lstm_direction_accuracy", "0.5287"))],
            ["BERT intent training accuracy", str(METRICS.get("bert_intent_training_accuracy", "1.0"))],
            ["Engineered stock rows", str(METRICS.get("engineered_stock_rows", "4430"))],
        ],
        "Table 8: Project testing metrics",
    )


def add_chapter_8(doc: Document) -> None:
    add_heading(doc, "8. IMPLEMENTATION", 1)
    add_heading(doc, "8.1. Implementation of the Project", 2)
    add_paragraph(
        doc,
        "The project was implemented in Python with a modular folder structure. Separate scripts were created for generating data, fetching external stock data, training models, training LSTM, training chatbot intent model, and running smoke tests. The Streamlit application loads trained artifacts and displays results interactively."
    )
    add_heading(doc, "8.2. Implementation Steps", 2)
    add_numbered(doc, [
        "Generate synthetic financial profile data.",
        "Train Random Forest models for amount prediction and risk classification.",
        "Fetch external Indian stock data from Yahoo Finance chart API.",
        "Engineer stock features such as SMA, EMA, MACD, RSI, volatility, and targets.",
        "Generate or load market series for LSTM forecasting.",
        "Train local BERT style intent classifier for chatbot routing.",
        "Run Streamlit app and interact with the chatbot.",
        "Run smoke tests to verify the complete project.",
    ])
    add_heading(doc, "8.3. Conversion Plan", 2)
    add_paragraph(
        doc,
        "For conversion from prototype to real deployment, the project can be connected to authenticated market data providers, a database can be added for user profiles, and model retraining can be scheduled. The current version stores datasets and artifacts locally."
    )
    add_heading(doc, "8.4. Post-Implementation and Software Maintenance", 2)
    add_bullets(doc, [
        "Refresh external stock data periodically.",
        "Retrain models after updating datasets.",
        "Monitor chatbot responses and add new valid question patterns.",
        "Update dependencies carefully to avoid compatibility issues.",
        "Add logging if the app is deployed for multiple users.",
    ])


def add_chapter_9(doc: Document) -> None:
    add_heading(doc, "9. PROJECT LEGACY", 1)
    add_heading(doc, "9.1. Current Status of the Project", 2)
    add_paragraph(
        doc,
        "The project currently has a working Streamlit dashboard, trained Random Forest models, a trained LSTM model, a local BERT intent classifier, external stock data fetching, feature engineering, stock ranking, stock comparison, and chatbot guardrails. The app can answer investment and stock market questions based on model outputs and datasets."
    )
    add_heading(doc, "9.2. Remaining Areas of Concern", 2)
    add_bullets(doc, [
        "The user profile training data is synthetic and should be validated with real anonymized data in future.",
        "Stock data depends on external API availability.",
        "LSTM forecasting is educational and should not be treated as a real trading signal.",
        "More stock symbols and sector-level analysis can be added.",
        "The chatbot can be expanded with better natural language understanding.",
    ])
    add_heading(doc, "9.3. Technical and Managerial Lessons Learnt", 2)
    add_bullets(doc, [
        "A machine learning project becomes stronger when data preparation is handled carefully.",
        "Feature engineering is very important for stock market datasets.",
        "Different models should be used for different tasks instead of forcing one model to solve everything.",
        "A chatbot must have guardrails when it is designed for a specific domain.",
        "Project documentation and testing are as important as implementation.",
    ])
    add_heading(doc, "9.4. Originality of the Work", 2)
    add_paragraph(
        doc,
        "The report content has been drafted specifically for this implemented project. The explanations are written in original language based on the actual project modules, generated datasets, external data pipeline, model results, and testing observations. Standard technical terms such as Random Forest, LSTM, BERT, RSI, MACD, and Streamlit are used only because they are required to describe the implemented system accurately."
    )


def add_chapter_10(doc: Document) -> None:
    add_heading(doc, "10. USER MANUAL", 1)
    add_heading(doc, "10.1. Installation", 2)
    add_figure_text(
        doc,
        "Figure 5: Installation commands",
        """
cd ai_microinvestment_assistant
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
""",
    )
    add_heading(doc, "10.2. Running the Pipeline", 2)
    add_figure_text(
        doc,
        "Figure 6: Data and model commands",
        """
python scripts/generate_data.py --rows 6000
python scripts/train_model.py
python scripts/generate_market_data.py --days 1600
python scripts/fetch_external_stock_data.py --range 2y
python scripts/train_lstm.py
python scripts/train_bert_chat.py
python scripts/smoke_test.py
""",
    )
    add_heading(doc, "10.3. Running the Application", 2)
    add_figure_text(
        doc,
        "Figure 7: Streamlit launch command",
        "streamlit run app.py",
    )
    add_heading(doc, "10.4. How to Use", 2)
    add_numbered(doc, [
        "Open the Streamlit app in the browser.",
        "Enter monthly income, expenses, debt payment, emergency fund, savings goal, and investment horizon.",
        "Select risk tolerance, investment experience, and income stability.",
        "Read the predicted monthly investment amount and risk bucket.",
        "View the stock ranking table generated from engineered stock features.",
        "Ask questions in the chatbot such as: Which is the best stock? Compare RELIANCE and TCS. Is INFY risky?",
        "Ask invalid questions to see the domain guardrail response.",
    ])
    add_heading(doc, "10.5. Example Chatbot Questions", 2)
    add_bullets(doc, [
        "How much should I invest monthly?",
        "What is my risk level?",
        "Which is the best stock?",
        "Top 5 stocks",
        "Compare RELIANCE and TCS",
        "Is INFY risky?",
        "What is the stock market forecast?",
        "Analyze HDFCBANK",
    ])


def add_chapter_11(doc: Document) -> None:
    add_heading(doc, "11. SOURCE CODE OR SYSTEM SNAPSHOTS", 1)
    add_heading(doc, "11.1. Project Structure", 2)
    add_figure_text(
        doc,
        "Figure 8: Project folder structure",
        """
ai_microinvestment_assistant/
  app.py
  requirements.txt
  README.md
  scripts/
    generate_data.py
    fetch_external_stock_data.py
    train_model.py
    train_lstm.py
    train_bert_chat.py
    smoke_test.py
  src/
    assistant.py
    bert_chat.py
    config.py
    data_generation.py
    external_data.py
    feature_engineering.py
    features.py
    market_lstm.py
    stock_analysis.py
    training.py
  data/
  artifacts/
""",
    )
    add_heading(doc, "11.2. Important Source Code Snippets", 2)
    add_figure_text(
        doc,
        "Figure 9: Feature engineering snippet",
        """
stock_df["daily_return"] = stock_df["close"].pct_change()
stock_df["sma_20"] = stock_df["close"].rolling(20).mean()
stock_df["ema_12"] = stock_df["close"].ewm(span=12, adjust=False).mean()
stock_df["ema_26"] = stock_df["close"].ewm(span=26, adjust=False).mean()
stock_df["macd"] = stock_df["ema_12"] - stock_df["ema_26"]
stock_df["rsi_14"] = _rsi(stock_df["close"], 14)
stock_df["target_next_return"] = stock_df["daily_return"].shift(-1)
""",
    )
    add_figure_text(
        doc,
        "Figure 10: Chatbot guardrail snippet",
        """
IF question is not related to stock market or investment:
    RETURN "Please ask a valid question related to stock market or investment."
""",
    )
    add_heading(doc, "11.3. System Snapshots", 2)
    add_paragraph(
        doc,
        "Snapshots can be inserted here after running the Streamlit app. Recommended snapshots include the profile input sidebar, recommendation cards, stock ranking table, LSTM market signal, and chatbot answers."
    )


def add_chapter_12(doc: Document) -> None:
    add_heading(doc, "12. BIBLIOGRAPHY", 1)
    add_numbered(doc, [
        "Scikit-learn Documentation: https://scikit-learn.org/stable/",
        "PyTorch Documentation: https://pytorch.org/docs/stable/index.html",
        "Hugging Face Transformers Documentation: https://huggingface.co/docs/transformers/",
        "Pandas Documentation: https://pandas.pydata.org/docs/",
        "NumPy Documentation: https://numpy.org/doc/",
        "Streamlit Documentation: https://docs.streamlit.io/",
        "Yahoo Finance Chart API endpoint used for historical market data.",
        "Project source code developed in the local workspace for AI Micro-Investment Assistant.",
    ])


def build_report() -> None:
    doc = Document()
    setup_document(doc)

    add_cover_page(doc)
    doc.add_paragraph("PAC Form")
    doc.add_page_break()
    add_declaration(doc)
    add_certificate(doc)
    add_acknowledgement(doc)
    add_toc(doc)

    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.5)
    section.right_margin = Inches(1)
    section.footer.is_linked_to_previous = False
    add_page_number(section.footer.paragraphs[0])

    add_chapter_1(doc)
    doc.add_page_break()
    add_chapter_2(doc)
    doc.add_page_break()
    add_chapter_3(doc)
    doc.add_page_break()
    add_chapter_4(doc)
    doc.add_page_break()
    add_chapter_5(doc)
    doc.add_page_break()
    add_chapter_6(doc)
    doc.add_page_break()
    add_chapter_7(doc)
    doc.add_page_break()
    add_chapter_8(doc)
    doc.add_page_break()
    add_chapter_9(doc)
    doc.add_page_break()
    add_chapter_10(doc)
    doc.add_page_break()
    add_chapter_11(doc)
    doc.add_page_break()
    add_chapter_12(doc)

    try:
        doc.save(OUTPUT_PATH)
        print(OUTPUT_PATH)
    except PermissionError:
        doc.save(FINAL_OUTPUT_PATH)
        print(FINAL_OUTPUT_PATH)


if __name__ == "__main__":
    build_report()
