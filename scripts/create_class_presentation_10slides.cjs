const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");
const fs = require("fs");
const path = require("path");

const projectRoot = path.resolve(__dirname, "..");
const outputPath = path.join(projectRoot, "AI_MicroInvestment_Assistant_Class_Presentation_10_Slides.pptx");
const logoPath = path.join(projectRoot, "assets", "lpu_logo.jpg");
const metricsPath = path.join(projectRoot, "artifacts", "metrics.json");

const metrics = fs.existsSync(metricsPath) ? JSON.parse(fs.readFileSync(metricsPath, "utf8")) : {};

const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "Angad Kumar";
pptx.subject = "INT428 Artificial Intelligence Project Presentation";
pptx.title = "AI Micro-Investment Assistant";
pptx.company = "Lovely Professional University";
pptx.lang = "en-US";
pptx.theme = {
  headFontFace: "Aptos Display",
  bodyFontFace: "Aptos",
  lang: "en-US",
};

const C = {
  ink: "172033",
  white: "FFFFFF",
  purple: "5B21B6",
  violet: "7C3AED",
  blue: "2563EB",
  cyan: "06B6D4",
  teal: "0F766E",
  green: "16A34A",
  amber: "F59E0B",
  orange: "EA580C",
  rose: "E11D48",
  red: "B42318",
  slate: "475569",
  pale: "F8FAFC",
  line: "D8E0EA",
};

function metric(key, fallback) {
  return metrics[key] === undefined ? fallback : String(metrics[key]);
}

function addBg(slide, leftColor = C.purple, rightColor = C.cyan) {
  slide.background = { color: C.pale };
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.pale }, line: { color: C.pale } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 0.18, fill: { color: leftColor }, line: { color: leftColor } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 7.18, w: 13.333, h: 0.32, fill: { color: rightColor }, line: { color: rightColor } });
  slide.addShape(pptx.ShapeType.arc, { x: 11.35, y: -0.55, w: 2.6, h: 2.6, line: { color: rightColor, transparency: 15, width: 3 }, adjustPoint: 0.32 });
  slide.addShape(pptx.ShapeType.arc, { x: -0.72, y: 5.7, w: 2.4, h: 2.4, line: { color: leftColor, transparency: 30, width: 3 }, adjustPoint: 0.36 });
}

function addLogo(slide) {
  if (fs.existsSync(logoPath)) {
    slide.addImage({ path: logoPath, x: 11.88, y: 0.32, w: 0.78, h: 0.78 });
  }
}

function title(slide, text, subtitle = "", color = C.purple) {
  slide.addText(text, { x: 0.6, y: 0.35, w: 9.8, h: 0.45, fontSize: 25, bold: true, color, margin: 0 });
  if (subtitle) {
    slide.addText(subtitle, { x: 0.62, y: 0.86, w: 10.6, h: 0.28, fontSize: 10.5, color: C.slate, margin: 0 });
  }
  addLogo(slide);
}

function footer(slide, no) {
  slide.addText(`Angad Kumar | INT428 Artificial Intelligence | ${no}/10`, {
    x: 7.15,
    y: 7.22,
    w: 5.45,
    h: 0.2,
    fontSize: 7.5,
    color: C.white,
    align: "right",
    margin: 0,
  });
}

function card(slide, heading, body, x, y, w, h, fill = C.white, accent = C.purple) {
  slide.addShape(pptx.ShapeType.roundRect, {
    x,
    y,
    w,
    h,
    rectRadius: 0.08,
    fill: { color: fill },
    line: { color: "D5DCE7", width: 1 },
    shadow: { type: "outer", color: "CBD5E1", opacity: 0.18, blur: 1.3, angle: 45, distance: 1.2 },
  });
  slide.addShape(pptx.ShapeType.rect, { x, y, w: 0.1, h, fill: { color: accent }, line: { color: accent } });
  slide.addText(heading, { x: x + 0.25, y: y + 0.16, w: w - 0.45, h: 0.26, fontSize: 12, bold: true, color: accent, margin: 0 });
  slide.addText(body, { x: x + 0.25, y: y + 0.55, w: w - 0.45, h: h - 0.65, fontSize: 10.2, color: C.ink, fit: "shrink", breakLine: false, margin: 0 });
}

function pill(slide, text, x, y, w, fill, color = C.white) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h: 0.38, rectRadius: 0.12, fill: { color: fill }, line: { color: fill } });
  slide.addText(text, { x: x + 0.08, y: y + 0.105, w: w - 0.16, h: 0.14, fontSize: 8.7, bold: true, color, align: "center", margin: 0 });
}

function bullets(slide, items, x, y, w, h, color = C.ink, size = 14) {
  slide.addText(
    items.map((item) => ({ text: item, options: { bullet: { indent: 16 }, hanging: 4 } })),
    { x, y, w, h, fontSize: size, color, fit: "shrink", valign: "top", paraSpaceAfterPt: 7, margin: 0.02 }
  );
}

function flowBox(slide, text, x, y, w, h, color) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h, rectRadius: 0.06, fill: { color }, line: { color } });
  slide.addText(text, { x: x + 0.08, y: y + h / 2 - 0.09, w: w - 0.16, h: 0.18, fontSize: 9.2, bold: true, color: C.white, align: "center", margin: 0 });
}

function arrow(slide, x1, y1, x2, y2, color = C.slate) {
  slide.addShape(pptx.ShapeType.line, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color, width: 1.4, endArrowType: "triangle" } });
}

// 1
{
  const s = pptx.addSlide();
  s.background = { color: "111827" };
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: "111827" }, line: { color: "111827" } });
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 6.9, w: 13.333, h: 0.6, fill: { color: C.cyan }, line: { color: C.cyan } });
  s.addShape(pptx.ShapeType.arc, { x: 8.95, y: -0.55, w: 3.7, h: 3.7, line: { color: C.violet, width: 6, transparency: 10 }, adjustPoint: 0.3 });
  s.addShape(pptx.ShapeType.arc, { x: 9.85, y: 0.75, w: 2.2, h: 2.2, line: { color: C.amber, width: 5, transparency: 12 }, adjustPoint: 0.42 });
  if (fs.existsSync(logoPath)) s.addImage({ path: logoPath, x: 0.72, y: 0.48, w: 0.95, h: 0.95 });
  s.addText("AI Micro-Investment Assistant", { x: 0.78, y: 1.7, w: 9.4, h: 0.64, fontSize: 34, bold: true, color: C.white, margin: 0 });
  s.addText("Machine Learning + External Stock Data + LSTM + BERT Chatbot + Streamlit", { x: 0.82, y: 2.46, w: 10.1, h: 0.38, fontSize: 15.5, color: "D7E8FF", margin: 0 });
  s.addText("Presented by: Angad Kumar\nRegistration ID: 12412390\nCourse: INT428 (Artificial Intelligence)\nFaculty: Tarun Singh, Assistant Professor", { x: 0.84, y: 3.35, w: 6.4, h: 1.2, fontSize: 14, color: C.white, breakLine: false, margin: 0 });
  pill(s, "Educational AI finance prototype", 0.85, 5.35, 2.75, C.teal);
  pill(s, "Indian Stock Market", 3.82, 5.35, 2.15, C.blue);
  pill(s, "No trading advice", 6.18, 5.35, 1.8, C.rose);
  footer(s, 1);
}

// 2
{
  const s = pptx.addSlide();
  addBg(s, C.rose, C.amber);
  title(s, "Problem Statement", "Why this project is useful for beginner investors.", C.rose);
  card(s, "Beginner confusion", "Users know their income and expenses, but often do not know how much they can safely invest every month.", 0.75, 1.45, 3.7, 1.5, "FFF1F2", C.rose);
  card(s, "Stock data is noisy", "Raw prices do not directly explain risk, trend, volatility, return, drawdown, or momentum.", 4.82, 1.45, 3.7, 1.5, "FFFBEB", C.amber);
  card(s, "Need for assistant", "A single tool should explain profile recommendation, stock analysis, and market signal in simple language.", 8.88, 1.45, 3.7, 1.5, "F0FDFA", C.teal);
  bullets(s, [
    "The project converts financial profile data into an investment suggestion.",
    "It fetches real stock history and creates technical features.",
    "It answers only valid stock-market or investment questions.",
  ], 1.0, 4.05, 10.9, 1.55, C.ink, 17);
  footer(s, 2);
}

// 3
{
  const s = pptx.addSlide();
  addBg(s, C.blue, C.green);
  title(s, "Project Objectives", "What the system actually does.", C.blue);
  card(s, "Profile AI", "Predict monthly micro-investment amount in INR and classify risk bucket.", 0.7, 1.35, 3.65, 1.25, "EFF6FF", C.blue);
  card(s, "External Dataset", "Fetch real NSE stock history through Yahoo Finance chart API.", 4.85, 1.35, 3.65, 1.25, "ECFDF5", C.green);
  card(s, "Feature Engineering", "Create RSI, MACD, SMA, EMA, volatility, volume change, and next-day targets.", 9.0, 1.35, 3.65, 1.25, "FFF7ED", C.orange);
  card(s, "LSTM Forecast", "Analyze time-series movement and produce a market trend signal.", 0.7, 3.25, 3.65, 1.25, "F5F3FF", C.violet);
  card(s, "BERT Chatbot", "Detect user intent and route questions to the correct model or dataset.", 4.85, 3.25, 3.65, 1.25, "FDF2F8", C.rose);
  card(s, "Streamlit UI", "Make the whole project easy to demonstrate in class.", 9.0, 3.25, 3.65, 1.25, "F0FDFA", C.teal);
  footer(s, 3);
}

// 4
{
  const s = pptx.addSlide();
  addBg(s, C.purple, C.cyan);
  title(s, "System Architecture", "End-to-end data and model flow.", C.purple);
  flowBox(s, "User Profile", 0.55, 1.55, 1.65, 0.62, C.blue);
  flowBox(s, "Profile Features", 2.8, 1.55, 1.75, 0.62, C.teal);
  flowBox(s, "Random Forest", 5.15, 1.55, 1.75, 0.62, C.green);
  flowBox(s, "Recommendation", 7.48, 1.55, 1.85, 0.62, C.orange);
  flowBox(s, "Dashboard", 10.0, 1.55, 1.65, 0.62, C.rose);
  arrow(s, 2.2, 1.86, 2.8, 1.86, C.blue);
  arrow(s, 4.55, 1.86, 5.15, 1.86, C.teal);
  arrow(s, 6.9, 1.86, 7.48, 1.86, C.green);
  arrow(s, 9.33, 1.86, 10.0, 1.86, C.orange);
  flowBox(s, "Yahoo API", 0.55, 3.35, 1.65, 0.62, C.purple);
  flowBox(s, "Raw OHLCV", 2.8, 3.35, 1.75, 0.62, C.blue);
  flowBox(s, "Features", 5.15, 3.35, 1.75, 0.62, C.teal);
  flowBox(s, "Stock Ranking", 7.48, 3.35, 1.85, 0.62, C.green);
  flowBox(s, "Chat Answer", 10.0, 3.35, 1.65, 0.62, C.orange);
  arrow(s, 2.2, 3.66, 2.8, 3.66, C.purple);
  arrow(s, 4.55, 3.66, 5.15, 3.66, C.blue);
  arrow(s, 6.9, 3.66, 7.48, 3.66, C.teal);
  arrow(s, 9.33, 3.66, 10.0, 3.66, C.green);
  flowBox(s, "Market Series", 2.8, 5.12, 1.75, 0.62, C.rose);
  flowBox(s, "LSTM", 5.15, 5.12, 1.75, 0.62, C.violet);
  flowBox(s, "BERT Intent", 7.48, 5.12, 1.85, 0.62, C.purple);
  arrow(s, 4.55, 5.43, 5.15, 5.43, C.rose);
  arrow(s, 6.9, 5.43, 7.48, 5.43, C.violet);
  arrow(s, 8.4, 4.96, 8.4, 3.98, C.purple);
  footer(s, 4);
}

// 5
{
  const s = pptx.addSlide();
  addBg(s, C.teal, C.amber);
  title(s, "Data Collection & Feature Engineering", "Turning market data into useful signals.", C.teal);
  card(s, "External Data", `Fetched ${metric("external_stock_rows", "4950")} rows for ${metric("external_stock_symbols", "10")} Indian stocks using Yahoo Finance chart API.`, 0.75, 1.32, 3.6, 1.35, "F0FDFA", C.teal);
  card(s, "Engineered Dataset", `Created ${metric("engineered_stock_rows", "4430")} engineered rows with ${metric("engineered_feature_columns", "26")} columns.`, 4.85, 1.32, 3.6, 1.35, "FFFBEB", C.amber);
  card(s, "Synthetic Profiles", `Generated ${metric("rows", "6000")} user financial profiles for investment recommendation training.`, 8.95, 1.32, 3.6, 1.35, "EFF6FF", C.blue);
  bullets(s, [
    "Returns: daily return, log return, next-day target",
    "Trend: SMA 10/20/50, EMA 12/26, MACD",
    "Risk: volatility 14/30, drawdown",
    "Momentum: RSI 14, price vs moving averages",
    "Activity: volume change",
  ], 0.95, 3.55, 5.6, 2.5, C.ink, 15);
  card(s, "Why it matters", "Feature engineering converts raw stock prices into meaningful patterns. Without it, the model only sees prices; with it, the system can reason about trend, risk, momentum, and market strength.", 7.0, 3.55, 5.35, 2.05, "F8FAFC", C.violet);
  footer(s, 5);
}

// 6
{
  const s = pptx.addSlide();
  addBg(s, C.violet, C.rose);
  title(s, "AI / ML Models Used", "Different algorithms are used for different tasks.", C.violet);
  card(s, "RandomForestRegressor", `Predicts monthly investment amount.\nMAE: ${metric("amount_mae", "1096.2")} INR\nR2: ${metric("amount_r2", "0.8101")}`, 0.7, 1.35, 3.0, 1.55, "F5F3FF", C.violet);
  card(s, "RandomForestClassifier", `Predicts risk bucket.\nAccuracy: ${metric("risk_bucket_accuracy", "0.8108")}\nClasses: Conservative, Balanced, Growth`, 3.95, 1.35, 3.0, 1.55, "EEF2FF", C.blue);
  card(s, "LSTM", `Time-series model for market signal.\nReturn MAE: ${metric("lstm_return_mae", "0.0098")}\nDirection Acc.: ${metric("lstm_direction_accuracy", "0.5287")}`, 7.2, 1.35, 3.0, 1.55, "ECFEFF", C.cyan);
  card(s, "BERT Intent Classifier", `Understands chatbot question type.\nIntent accuracy: ${metric("bert_intent_training_accuracy", "1.0")}`, 10.45, 1.35, 2.15, 1.55, "FFF1F2", C.rose);
  bullets(s, [
    "Random Forest works well for tabular profile data.",
    "LSTM is used because stock market data is sequential/time-series.",
    "BERT is used for intent detection, while response text is generated safely from local logic.",
  ], 1.0, 4.05, 10.9, 1.65, C.ink, 16);
  footer(s, 6);
}

// 7
{
  const s = pptx.addSlide();
  addBg(s, C.orange, C.blue);
  title(s, "Dynamic Chatbot", "The chatbot is not generic; it answers from models and datasets.", C.orange);
  flowBox(s, "User Question", 0.75, 1.6, 1.85, 0.62, C.orange);
  flowBox(s, "Domain Check", 3.05, 1.6, 1.85, 0.62, C.rose);
  flowBox(s, "BERT Intent", 5.35, 1.6, 1.85, 0.62, C.violet);
  flowBox(s, "Route Answer", 7.65, 1.6, 1.85, 0.62, C.blue);
  flowBox(s, "Final Reply", 9.95, 1.6, 1.85, 0.62, C.teal);
  arrow(s, 2.6, 1.91, 3.05, 1.91, C.orange);
  arrow(s, 4.9, 1.91, 5.35, 1.91, C.rose);
  arrow(s, 7.2, 1.91, 7.65, 1.91, C.violet);
  arrow(s, 9.5, 1.91, 9.95, 1.91, C.blue);
  card(s, "Stock Questions", "Which is the best stock?\nCompare RELIANCE and TCS\nIs INFY risky?\nAnalyze HDFCBANK", 0.85, 3.05, 3.6, 1.65, "FFF7ED", C.orange);
  card(s, "Investment Questions", "How much should I invest?\nWhat is my risk level?\nShow allocation\nGoal projection", 4.85, 3.05, 3.6, 1.65, "EFF6FF", C.blue);
  card(s, "Invalid Questions", "If the user asks about cricket, movies, or unrelated topics, the bot says:\nPlease ask a valid question related to stock market or investment.", 8.85, 3.05, 3.65, 1.65, "FFF1F2", C.rose);
  footer(s, 7);
}

// 8
{
  const s = pptx.addSlide();
  addBg(s, C.green, C.cyan);
  title(s, "Streamlit Dashboard Demo", "What to show during the class presentation.", C.green);
  card(s, "Profile Sidebar", "Enter income, expenses, debt, emergency fund, savings goal, risk tolerance, experience, and investment horizon.", 0.75, 1.35, 3.55, 1.45, "ECFDF5", C.green);
  card(s, "Recommendation Cards", "Shows monthly micro-investment, risk bucket, free cash, and projected value in INR.", 4.9, 1.35, 3.55, 1.45, "EFF6FF", C.blue);
  card(s, "Stock Table", "Displays ranked stocks from engineered external data with return, momentum, volatility, drawdown, and score.", 9.05, 1.35, 3.55, 1.45, "F0FDFA", C.teal);
  bullets(s, [
    "Demo flow: change profile values and watch recommendation update.",
    "Ask chatbot: Which is the best stock?",
    "Ask chatbot: Compare RELIANCE and TCS.",
    "Ask invalid question to show safety guardrail.",
  ], 1.05, 3.75, 10.6, 1.75, C.ink, 17);
  pill(s, "Live app: streamlit run app.py", 4.65, 6.15, 3.85, C.green);
  footer(s, 8);
}

// 9
{
  const s = pptx.addSlide();
  addBg(s, C.blue, C.amber);
  title(s, "Results & Testing", "Main outputs verified in the project.", C.blue);
  card(s, "Model Metrics", `Amount MAE: ${metric("amount_mae", "1096.2")}\nAmount R2: ${metric("amount_r2", "0.8101")}\nRisk Accuracy: ${metric("risk_bucket_accuracy", "0.8108")}`, 0.75, 1.3, 3.6, 1.65, "EFF6FF", C.blue);
  card(s, "External Dataset", `External rows: ${metric("external_stock_rows", "4950")}\nEngineered rows: ${metric("engineered_stock_rows", "4430")}\nFeatures: ${metric("engineered_feature_columns", "26")}`, 4.85, 1.3, 3.6, 1.65, "FFFBEB", C.amber);
  card(s, "Smoke Test", "Verified recommendation, market forecast, best stock, comparison, stock risk, and invalid-question response.", 8.95, 1.3, 3.6, 1.65, "ECFDF5", C.green);
  bullets(s, [
    "Functional testing: profile prediction, stock analysis, chatbot response.",
    "Structural testing: module scripts, model loading, and compile check.",
    "System testing: complete Streamlit workflow.",
  ], 1.0, 4.0, 10.9, 1.5, C.ink, 16);
  footer(s, 9);
}

// 10
{
  const s = pptx.addSlide();
  s.background = { color: "101828" };
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: "101828" }, line: { color: "101828" } });
  s.addShape(pptx.ShapeType.arc, { x: 8.7, y: 0.4, w: 3.6, h: 3.6, line: { color: C.green, width: 6, transparency: 10 }, adjustPoint: 0.36 });
  s.addText("Conclusion", { x: 0.75, y: 0.85, w: 4.8, h: 0.55, fontSize: 32, bold: true, color: C.white, margin: 0 });
  s.addText("This project combines personal finance, machine learning, real stock data, feature engineering, LSTM forecasting, BERT intent detection, and a Streamlit chatbot into one complete AI prototype.", {
    x: 0.78,
    y: 1.78,
    w: 9.4,
    h: 1.05,
    fontSize: 18,
    color: "E5E7EB",
    fit: "shrink",
    margin: 0,
  });
  card(s, "Future Scope", "Add more NSE stocks, portfolio optimization, real user profiles, better time-series models, and explainability charts.", 0.85, 3.35, 4.0, 1.35, "F0FDFA", C.teal);
  card(s, "Final Note", "This is an educational AI assistant, not a real trading or financial advisory system.", 5.25, 3.35, 4.0, 1.35, "FFF7ED", C.amber);
  s.addText("Thank You\nQuestions?", { x: 0.82, y: 5.65, w: 4.1, h: 0.75, fontSize: 28, bold: true, color: "A7F3D0", margin: 0, breakLine: false });
  footer(s, 10);
}

async function addSlideTransitions(filePath) {
  const data = fs.readFileSync(filePath);
  const zip = await JSZip.loadAsync(data);
  const slideFiles = Object.keys(zip.files)
    .filter((name) => /^ppt\/slides\/slide\d+\.xml$/.test(name))
    .sort((a, b) => Number(a.match(/slide(\d+)/)[1]) - Number(b.match(/slide(\d+)/)[1]));

  slideFiles.forEach((name, idx) => {
    const file = zip.file(name);
    if (!file) return;
    file.async("string").then();
  });

  for (let i = 0; i < slideFiles.length; i++) {
    const name = slideFiles[i];
    let xml = await zip.file(name).async("string");
    if (xml.includes("<p:transition")) continue;
    const transitionType = i % 3 === 0 ? "<p:fade/>" : i % 3 === 1 ? "<p:push dir=\"l\"/>" : "<p:wipe dir=\"r\"/>";
    const transition = `<p:transition spd="med" advClick="1">${transitionType}</p:transition>`;
    xml = xml.replace("</p:cSld>", `</p:cSld>${transition}`);
    zip.file(name, xml);
  }
  const updated = await zip.generateAsync({ type: "nodebuffer" });
  fs.writeFileSync(filePath, updated);
}

pptx.writeFile({ fileName: outputPath }).then(async () => {
  await addSlideTransitions(outputPath);
  console.log(outputPath);
});
