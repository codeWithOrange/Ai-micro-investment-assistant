const pptxgen = require("pptxgenjs");
const path = require("path");
const fs = require("fs");

const projectRoot = path.resolve(__dirname, "..");
const outputPath = path.join(projectRoot, "AI_MicroInvestment_Assistant_Presentation.pptx");
const metricsPath = path.join(projectRoot, "artifacts", "metrics.json");

const metrics = fs.existsSync(metricsPath)
  ? JSON.parse(fs.readFileSync(metricsPath, "utf8"))
  : {};

const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "AI Micro-Investment Assistant";
pptx.company = "Class Project";
pptx.subject = "Machine Learning, LSTM, BERT Chatbot, Streamlit";
pptx.title = "AI Micro-Investment Assistant";
pptx.lang = "en-US";
pptx.theme = {
  headFontFace: "Aptos Display",
  bodyFontFace: "Aptos",
  lang: "en-US",
};

const COLORS = {
  navy: "132238",
  teal: "0F766E",
  mint: "DDF7EF",
  amber: "F59E0B",
  red: "B42318",
  ink: "172033",
  muted: "64748B",
  paper: "F8FAFC",
  white: "FFFFFF",
  line: "CBD5E1",
};

function addHeader(slide, title, subtitle = "") {
  slide.background = { color: COLORS.paper };
  slide.addShape(pptx.ShapeType.rect, {
    x: 0,
    y: 0,
    w: 13.333,
    h: 0.18,
    fill: { color: COLORS.teal },
    line: { color: COLORS.teal },
  });
  slide.addText(title, {
    x: 0.55,
    y: 0.35,
    w: 8.8,
    h: 0.42,
    fontFace: "Aptos Display",
    fontSize: 24,
    bold: true,
    color: COLORS.navy,
    margin: 0,
  });
  if (subtitle) {
    slide.addText(subtitle, {
      x: 0.58,
      y: 0.8,
      w: 9.8,
      h: 0.28,
      fontSize: 9.5,
      color: COLORS.muted,
      margin: 0,
    });
  }
}

function addFooter(slide, n) {
  slide.addText(`AI Micro-Investment Assistant | ${n}`, {
    x: 9.95,
    y: 7.18,
    w: 2.75,
    h: 0.22,
    fontSize: 8,
    color: COLORS.muted,
    align: "right",
    margin: 0,
  });
}

function addBullets(slide, items, x, y, w, h, fontSize = 16) {
  slide.addText(
    items.map((item) => ({ text: item, options: { bullet: { indent: 16 }, hanging: 4 } })),
    {
      x,
      y,
      w,
      h,
      fontSize,
      color: COLORS.ink,
      breakLine: false,
      fit: "shrink",
      valign: "top",
      paraSpaceAfterPt: 9,
      margin: 0.04,
    }
  );
}

function card(slide, title, body, x, y, w, h, fill = COLORS.white) {
  slide.addShape(pptx.ShapeType.roundRect, {
    x,
    y,
    w,
    h,
    rectRadius: 0.06,
    fill: { color: fill },
    line: { color: COLORS.line, width: 1 },
  });
  slide.addText(title, {
    x: x + 0.18,
    y: y + 0.16,
    w: w - 0.36,
    h: 0.26,
    fontSize: 12,
    bold: true,
    color: COLORS.teal,
    margin: 0,
  });
  slide.addText(body, {
    x: x + 0.18,
    y: y + 0.52,
    w: w - 0.36,
    h: h - 0.65,
    fontSize: 10.5,
    color: COLORS.ink,
    fit: "shrink",
    valign: "top",
    margin: 0,
    breakLine: false,
  });
}

function arrow(slide, x1, y1, x2, y2) {
  slide.addShape(pptx.ShapeType.line, {
    x: x1,
    y: y1,
    w: x2 - x1,
    h: y2 - y1,
    line: { color: COLORS.teal, width: 1.6, beginArrowType: "none", endArrowType: "triangle" },
  });
}

function metricText(key, fallback) {
  return metrics[key] === undefined ? fallback : String(metrics[key]);
}

let slideNo = 1;

{
  const slide = pptx.addSlide();
  slide.background = { color: COLORS.navy };
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: COLORS.navy }, line: { color: COLORS.navy } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 6.95, w: 13.333, h: 0.55, fill: { color: COLORS.teal }, line: { color: COLORS.teal } });
  slide.addText("AI Micro-Investment Assistant", {
    x: 0.75,
    y: 1.45,
    w: 9.5,
    h: 0.68,
    fontSize: 34,
    bold: true,
    color: COLORS.white,
    margin: 0,
  });
  slide.addText("Machine Learning project with external stock data, feature engineering, LSTM forecasting, BERT intent detection, and Streamlit UI", {
    x: 0.78,
    y: 2.25,
    w: 10.8,
    h: 0.6,
    fontSize: 16,
    color: "DCE8F2",
    margin: 0,
    fit: "shrink",
  });
  card(slide, "Project Type", "End-to-end AI and ML application", 0.82, 3.35, 3.2, 1.15, "EEF8F6");
  card(slide, "Domain", "Personal finance and Indian stock market analysis", 4.35, 3.35, 3.3, 1.15, "EEF8F6");
  card(slide, "Interface", "Streamlit dashboard with chatbot assistant", 7.98, 3.35, 3.4, 1.15, "EEF8F6");
  slide.addText("Educational prototype only. Not financial advice.", { x: 0.75, y: 6.1, w: 6, h: 0.25, fontSize: 10, color: "CFE8E2", margin: 0 });
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Presentation Roadmap", "How the project moves from user input and market data to AI-assisted insights.");
  addBullets(slide, [
    "Problem statement and project objective",
    "System architecture and user workflow",
    "Data generation plus external stock dataset",
    "Feature engineering pipeline",
    "Machine learning models used",
    "Dynamic chatbot with BERT intent detection",
    "Results, demo questions, limitations, and future scope",
  ], 0.85, 1.55, 10.8, 4.8, 18);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Problem Statement", "Beginners often struggle to decide how much to invest and how to interpret stock data.");
  card(slide, "User Pain Point", "A beginner may know their income and expenses, but not how much can be invested safely every month.", 0.75, 1.35, 3.65, 1.55);
  card(slide, "Market Confusion", "Stock prices are time-series data. Raw prices alone do not clearly show trend, risk, volatility, or momentum.", 4.85, 1.35, 3.65, 1.55);
  card(slide, "Need", "A single assistant that combines profile analysis, stock analytics, market trend forecasting, and chatbot interaction.", 8.95, 1.35, 3.65, 1.55);
  addBullets(slide, [
    "Goal: build an educational AI assistant for micro-investment decisions.",
    "The assistant should answer only investment or stock-market related questions.",
    "The system must be explainable enough for a classroom demo.",
  ], 1.05, 4.0, 11.1, 1.8, 17);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Project Objectives", "What the application is designed to do.");
  card(slide, "1. Investment Suggestion", "Predict a monthly micro-investment amount in INR using user financial profile data.", 0.75, 1.35, 3.8, 1.35, "F0FDFA");
  card(slide, "2. Risk Classification", "Classify users into Conservative, Balanced, or Growth risk buckets.", 4.75, 1.35, 3.8, 1.35, "F0FDFA");
  card(slide, "3. Stock Analysis", "Fetch external Indian stock data and engineer technical indicators for ranking and comparison.", 8.75, 1.35, 3.8, 1.35, "F0FDFA");
  card(slide, "4. Market Forecast", "Use LSTM to model time-series movement and produce a market trend signal.", 0.75, 3.25, 3.8, 1.35, "FFF7ED");
  card(slide, "5. Chatbot", "Use BERT-style local intent detection to understand questions and answer from models or datasets.", 4.75, 3.25, 3.8, 1.35, "FFF7ED");
  card(slide, "6. UI", "Show all outputs through an easy Streamlit dashboard for class demonstration.", 8.75, 3.25, 3.8, 1.35, "FFF7ED");
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Complete System Flow", "End-to-end flow from user profile and external stock data to chatbot response.");
  const boxes = [
    ["User Profile", 0.45, 1.3, 2.0, 0.72],
    ["Profile Features", 3.0, 1.3, 2.0, 0.72],
    ["Random Forest", 5.55, 1.3, 2.0, 0.72],
    ["Recommendation", 8.1, 1.3, 2.0, 0.72],
    ["Dashboard", 10.65, 1.3, 2.0, 0.72],
    ["Yahoo Finance API", 0.45, 3.15, 2.0, 0.72],
    ["Raw Stock Data", 3.0, 3.15, 2.0, 0.72],
    ["Feature Engineering", 5.55, 3.15, 2.0, 0.72],
    ["Stock Ranking", 8.1, 3.15, 2.0, 0.72],
    ["Chatbot Output", 10.65, 3.15, 2.0, 0.72],
    ["Market Series", 3.0, 5.0, 2.0, 0.72],
    ["LSTM Forecast", 5.55, 5.0, 2.0, 0.72],
    ["BERT Intent", 8.1, 5.0, 2.0, 0.72],
  ];
  for (const [text, x, y, w, h] of boxes) {
    slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.04, fill: { color: COLORS.white }, line: { color: COLORS.teal, width: 1.2 } });
    slide.addText(text, { x: x + 0.08, y: y + 0.2, w: w - 0.16, h: 0.25, align: "center", fontSize: 11, bold: true, color: COLORS.navy, margin: 0 });
  }
  arrow(slide, 2.45, 1.66, 3.0, 1.66);
  arrow(slide, 5.0, 1.66, 5.55, 1.66);
  arrow(slide, 7.55, 1.66, 8.1, 1.66);
  arrow(slide, 10.1, 1.66, 10.65, 1.66);
  arrow(slide, 2.45, 3.51, 3.0, 3.51);
  arrow(slide, 5.0, 3.51, 5.55, 3.51);
  arrow(slide, 7.55, 3.51, 8.1, 3.51);
  arrow(slide, 10.1, 3.51, 10.65, 3.51);
  arrow(slide, 5.0, 5.36, 5.55, 5.36);
  arrow(slide, 7.55, 5.36, 8.1, 5.36);
  arrow(slide, 9.1, 4.95, 9.1, 3.87);
  arrow(slide, 9.1, 3.15, 9.1, 2.02);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Data Sources", "The project uses both generated user data and external market data.");
  card(slide, "Synthetic User Profiles", "Generated profiles include age, income, expenses, debt, emergency fund, savings goal, risk tolerance, experience, and horizon.", 0.75, 1.3, 3.8, 2.0);
  card(slide, "External Stock Dataset", "Yahoo Finance chart API is used to fetch historical NSE stock data such as RELIANCE.NS, TCS.NS, INFY.NS, and HDFCBANK.NS.", 4.75, 1.3, 3.8, 2.0);
  card(slide, "Engineered Dataset", "Raw OHLCV data is converted into technical indicators and targets for analysis, ranking, and chatbot answers.", 8.75, 1.3, 3.8, 2.0);
  addBullets(slide, [
    `Raw external stock rows fetched: ${metricText("external_stock_rows", "4950")}`,
    `Engineered stock rows created: ${metricText("engineered_stock_rows", "4430")}`,
    `Stock symbols used: ${metricText("external_stock_symbols", "10")}`,
    `Engineered columns: ${metricText("engineered_feature_columns", "26")}`,
  ], 1.1, 4.35, 10.8, 1.7, 17);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Feature Engineering", "Raw stock prices are transformed into meaningful ML-ready signals.");
  addBullets(slide, [
    "Daily return and log return measure short-term price movement.",
    "SMA 10, SMA 20, SMA 50 show trend at different time windows.",
    "EMA 12 and EMA 26 help calculate MACD and signal line.",
    "RSI 14 indicates overbought or oversold behavior.",
    "Volatility 14 and 30 estimate market risk.",
    "Volume change captures trading activity shifts.",
    "Target next return and target up/down create supervised learning targets.",
  ], 0.8, 1.35, 6.3, 5.4, 15);
  card(slide, "Why Feature Engineering Matters", "Stock data is time-series data. Feature engineering converts raw prices into patterns that models and ranking logic can understand.", 7.65, 1.55, 4.65, 1.55, "F0FDFA");
  card(slide, "Examples", "RSI helps measure momentum. MACD helps identify trend changes. Volatility and drawdown help measure risk.", 7.65, 3.55, 4.65, 1.55, "FFF7ED");
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Models Used", "Different models solve different parts of the problem.");
  card(slide, "RandomForestRegressor", "Predicts suggested monthly investment amount in INR from user profile features.", 0.75, 1.25, 3.8, 1.45);
  card(slide, "RandomForestClassifier", "Predicts user risk bucket: Conservative, Balanced, or Growth.", 4.75, 1.25, 3.8, 1.45);
  card(slide, "LSTM", "Handles time-series market data and generates a trend forecast signal.", 8.75, 1.25, 3.8, 1.45);
  card(slide, "BERT Intent Classifier", "Understands whether the user asks about allocation, risk, projection, market forecast, or stock analysis.", 0.75, 3.35, 3.8, 1.45);
  card(slide, "Stock Ranking Engine", "Ranks stocks using return, momentum, volatility, and drawdown features.", 4.75, 3.35, 3.8, 1.45);
  card(slide, "Rule Guardrail", "Rejects irrelevant questions and keeps the chatbot focused on investment and stock market topics.", 8.75, 3.35, 3.8, 1.45);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Model Results", "Current training and evaluation numbers from the project artifacts.");
  card(slide, "Investment Amount Model", `MAE: ${metricText("amount_mae", "1096.2")} INR\nR2 score: ${metricText("amount_r2", "0.8101")}`, 0.85, 1.45, 3.6, 1.55, "F0FDFA");
  card(slide, "Risk Classifier", `Risk bucket accuracy: ${metricText("risk_bucket_accuracy", "0.8108")}`, 4.85, 1.45, 3.6, 1.55, "F0FDFA");
  card(slide, "LSTM Forecast", `Return MAE: ${metricText("lstm_return_mae", "0.0098")}\nDirection accuracy: ${metricText("lstm_direction_accuracy", "0.5287")}`, 8.85, 1.45, 3.6, 1.55, "F0FDFA");
  card(slide, "BERT Chatbot", `Intent training accuracy: ${metricText("bert_intent_training_accuracy", "1.0")}`, 2.85, 3.75, 3.6, 1.35, "FFF7ED");
  card(slide, "External Data", `Rows: ${metricText("external_stock_rows", "4950")}\nFeatures: ${metricText("engineered_feature_columns", "26")}`, 6.9, 3.75, 3.6, 1.35, "FFF7ED");
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Dynamic Chatbot Logic", "The chatbot is domain-specific and data-aware.");
  addBullets(slide, [
    "BERT detects the intent of user questions.",
    "Stock symbols such as RELIANCE, TCS, INFY, and HDFCBANK are extracted from the question.",
    "Valid stock questions are answered using the engineered stock dataset.",
    "Investment questions use profile recommendation output.",
    "Market forecast questions use the LSTM trend signal.",
    "Irrelevant questions are rejected with a valid-question message.",
  ], 0.8, 1.25, 6.1, 5.2, 15);
  card(slide, "Example Valid Questions", "Which is the best stock?\nCompare RELIANCE and TCS\nIs INFY risky?\nHow much should I invest?\nWhat is the market forecast?", 7.4, 1.35, 4.7, 2.0, "F0FDFA");
  card(slide, "Invalid Question Handling", "If the user asks unrelated questions like sports or movies, the chatbot replies:\n\nPlease ask a valid question related to stock market or investment.", 7.4, 3.85, 4.7, 1.8, "FFF7ED");
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Streamlit Dashboard", "The UI combines profile inputs, metrics, stock ranking, forecast, and chat.");
  card(slide, "Sidebar", "User enters income, expenses, debt, emergency fund, savings goal, risk tolerance, experience, and horizon.", 0.75, 1.35, 3.8, 1.55);
  card(slide, "Main Dashboard", "Shows investment amount, risk bucket, free cash, projected value, allocation chart, model metrics, and stock table.", 4.75, 1.35, 3.8, 1.55);
  card(slide, "Chatbot Panel", "User can ask natural questions about stocks, risk, investment amount, allocation, and market forecast.", 8.75, 1.35, 3.8, 1.55);
  addBullets(slide, [
    "The dashboard is simple enough for live classroom demonstration.",
    "All outputs update when profile inputs change.",
    "The stock table uses engineered external stock data when available.",
  ], 1.05, 4.1, 11.0, 1.6, 17);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Demo Script", "A short live demo flow for class presentation.");
  addBullets(slide, [
    "Open the Streamlit app and show profile input fields.",
    "Change income or expenses and show recommendation updates.",
    "Ask: How much should I invest monthly?",
    "Ask: What is my risk level?",
    "Ask: Which is the best stock?",
    "Ask: Compare RELIANCE and TCS.",
    "Ask: Is INFY risky?",
    "Ask an invalid question to show domain guardrail.",
  ], 0.9, 1.25, 7.0, 5.4, 16);
  card(slide, "Important Line to Say", "This is an educational AI prototype. It does not provide real financial advice or trading recommendations.", 8.35, 2.05, 3.8, 1.6, "FFF7ED");
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Limitations", "Honest limitations make the project presentation stronger.");
  addBullets(slide, [
    "The user profile dataset is synthetic, so real-world validation is still needed.",
    "Stock data from an external API may fail if the network or API endpoint is unavailable.",
    "LSTM direction accuracy can be low because short-term stock prediction is naturally noisy.",
    "BERT is used for intent detection, not full free-form text generation.",
    "The app is educational and should not be treated as financial advice.",
  ], 0.85, 1.35, 11.2, 4.6, 17);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  addHeader(slide, "Future Scope", "How this project can be improved after the class demo.");
  addBullets(slide, [
    "Add more stocks, sectors, ETFs, and mutual funds.",
    "Train ranking models on real labeled outcomes instead of scoring rules.",
    "Use better time-series models such as GRU, Temporal CNN, or Transformers.",
    "Add portfolio optimization based on risk appetite.",
    "Add authentication and save user investment profiles.",
    "Add explainability charts for each recommendation.",
  ], 0.85, 1.35, 11.2, 4.8, 17);
  addFooter(slide, ++slideNo);
}

{
  const slide = pptx.addSlide();
  slide.background = { color: COLORS.navy };
  slide.addText("Conclusion", {
    x: 0.8,
    y: 1.2,
    w: 5,
    h: 0.6,
    fontSize: 34,
    bold: true,
    color: COLORS.white,
    margin: 0,
  });
  slide.addText("This project combines financial profile analysis, real stock data, feature engineering, ML models, LSTM forecasting, BERT intent detection, and Streamlit UI into one complete AI assistant prototype.", {
    x: 0.82,
    y: 2.25,
    w: 10.8,
    h: 1.05,
    fontSize: 18,
    color: "E2E8F0",
    fit: "shrink",
    margin: 0,
  });
  slide.addText("Thank You", {
    x: 0.82,
    y: 4.75,
    w: 4,
    h: 0.55,
    fontSize: 28,
    bold: true,
    color: "A7F3D0",
    margin: 0,
  });
  slide.addText("Questions?", {
    x: 0.84,
    y: 5.35,
    w: 3,
    h: 0.35,
    fontSize: 18,
    color: COLORS.white,
    margin: 0,
  });
}

pptx.writeFile({ fileName: outputPath });
