const pptxgen = require("pptxgenjs");
const JSZip = require("jszip");
const fs = require("fs");
const path = require("path");

const projectRoot = path.resolve(__dirname, "..");
const outputPath = path.join(projectRoot, "AI_MicroInvestment_Assistant_Simple_Explanation_PPT_Humanized.pptx");
const logoPath = path.join(projectRoot, "assets", "lpu_logo.jpg");

const pptx = new pptxgen();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "Angad Kumar";
pptx.subject = "Simple explanation presentation for AI Micro-Investment Assistant";
pptx.title = "AI Micro-Investment Assistant";
pptx.lang = "en-US";
pptx.theme = {
  headFontFace: "Aptos Display",
  bodyFontFace: "Aptos",
  lang: "en-US",
};

const C = {
  navy: "111827",
  ink: "1F2937",
  muted: "64748B",
  white: "FFFFFF",
  bg: "F8FAFC",
  blue: "2563EB",
  teal: "0F766E",
  green: "16A34A",
  amber: "F59E0B",
  orange: "EA580C",
  rose: "E11D48",
  purple: "7C3AED",
  cyan: "06B6D4",
  line: "D8E0EA",
};

function bg(slide, accent = C.blue) {
  slide.background = { color: C.bg };
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.bg }, line: { color: C.bg } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 0.2, fill: { color: accent }, line: { color: accent } });
  slide.addShape(pptx.ShapeType.rect, { x: 0, y: 7.13, w: 13.333, h: 0.37, fill: { color: accent }, line: { color: accent } });
}

function logo(slide) {
  if (fs.existsSync(logoPath)) {
    slide.addImage({ path: logoPath, x: 11.85, y: 0.32, w: 0.75, h: 0.75 });
  }
}

function title(slide, text, subtitle, accent = C.blue) {
  slide.addText(text, { x: 0.65, y: 0.4, w: 9.8, h: 0.44, fontSize: 25, bold: true, color: accent, margin: 0 });
  if (subtitle) slide.addText(subtitle, { x: 0.67, y: 0.9, w: 10.4, h: 0.28, fontSize: 10.5, color: C.muted, margin: 0 });
  logo(slide);
}

function footer(slide, n) {
  slide.addText(`Angad Kumar | AI Micro-Investment Assistant | ${n}/10`, {
    x: 7.4, y: 7.22, w: 5.1, h: 0.18, fontSize: 7.5, color: C.white, align: "right", margin: 0,
  });
}

function card(slide, head, body, x, y, w, h, fill, accent) {
  slide.addShape(pptx.ShapeType.roundRect, {
    x, y, w, h, rectRadius: 0.08,
    fill: { color: fill },
    line: { color: C.line, width: 1 },
    shadow: { type: "outer", color: "CBD5E1", opacity: 0.16, blur: 1.2, angle: 45, distance: 1 },
  });
  slide.addShape(pptx.ShapeType.rect, { x, y, w: 0.1, h, fill: { color: accent }, line: { color: accent } });
  slide.addText(head, { x: x + 0.23, y: y + 0.18, w: w - 0.42, h: 0.26, fontSize: 13, bold: true, color: accent, margin: 0 });
  slide.addText(body, { x: x + 0.23, y: y + 0.58, w: w - 0.42, h: h - 0.72, fontSize: 12, color: C.ink, fit: "shrink", breakLine: false, margin: 0 });
}

function bullets(slide, items, x, y, w, h, size = 17, color = C.ink) {
  slide.addText(
    items.map((item) => ({ text: item, options: { bullet: { indent: 18 }, hanging: 5 } })),
    { x, y, w, h, fontSize: size, color, fit: "shrink", paraSpaceAfterPt: 10, margin: 0.02, valign: "top" }
  );
}

function pill(slide, text, x, y, w, fill) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h: 0.42, rectRadius: 0.16, fill: { color: fill }, line: { color: fill } });
  slide.addText(text, { x: x + 0.08, y: y + 0.12, w: w - 0.16, h: 0.15, fontSize: 9.5, bold: true, color: C.white, align: "center", margin: 0 });
}

function flow(slide, text, x, y, w, color) {
  slide.addShape(pptx.ShapeType.roundRect, { x, y, w, h: 0.62, rectRadius: 0.08, fill: { color }, line: { color } });
  slide.addText(text, { x: x + 0.08, y: y + 0.21, w: w - 0.16, h: 0.16, fontSize: 10.2, bold: true, color: C.white, align: "center", margin: 0 });
}

function arrow(slide, x1, y1, x2, y2, color = C.muted) {
  slide.addShape(pptx.ShapeType.line, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color, width: 1.6, endArrowType: "triangle" } });
}

// Slide 1
{
  const s = pptx.addSlide();
  s.background = { color: C.navy };
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 6.95, w: 13.333, h: 0.55, fill: { color: C.cyan }, line: { color: C.cyan } });
  if (fs.existsSync(logoPath)) s.addImage({ path: logoPath, x: 0.72, y: 0.52, w: 0.95, h: 0.95 });
  s.addText("AI Micro-Investment Assistant", { x: 0.78, y: 1.55, w: 9.5, h: 0.65, fontSize: 35, bold: true, color: C.white, margin: 0 });
  s.addText("A beginner-friendly assistant that turns finance and stock data into simple answers", { x: 0.82, y: 2.35, w: 10.8, h: 0.36, fontSize: 17, color: "D7E8FF", margin: 0 });
  s.addText("Presented by: Angad Kumar\nRegistration ID: 12412390\nCourse: INT428 (Artificial Intelligence)\nFaculty: Tarun Singh, Assistant Professor", { x: 0.85, y: 3.35, w: 6.7, h: 1.1, fontSize: 14, color: C.white, breakLine: false, margin: 0 });
  pill(s, "Beginner Friendly", 0.85, 5.15, 2.05, C.green);
  pill(s, "Stock Analysis", 3.15, 5.15, 1.85, C.blue);
  pill(s, "Chatbot", 5.25, 5.15, 1.35, C.purple);
  pill(s, "Educational Project", 6.85, 5.15, 2.25, C.orange);
  footer(s, 1);
}

// Slide 2
{
  const s = pptx.addSlide();
  bg(s, C.rose);
  title(s, "What Is This Project About?", "Think of it as a small financial helper for beginners.", C.rose);
  card(s, "Basic Idea", "A user enters their income, expenses, debt, and goal. The assistant then suggests a reasonable monthly investment amount.", 0.75, 1.35, 3.7, 1.6, "FFF1F2", C.rose);
  card(s, "Understanding Risk", "Instead of showing confusing numbers, it explains the user's style as Conservative, Balanced, or Growth.", 4.82, 1.35, 3.7, 1.6, "FFFBEB", C.amber);
  card(s, "Stock Analysis", "It also reads real stock history and explains which stocks look stronger, weaker, risky, or stable in the dataset.", 8.88, 1.35, 3.7, 1.6, "ECFEFF", C.cyan);
  bullets(s, [
    "The main goal is to make financial data easier to understand.",
    "It is designed for beginners, students, and people who are new to investing.",
    "The output is simple: amount, risk level, stock insight, and chatbot explanation.",
  ], 1.0, 4.05, 10.9, 1.55, 17);
  footer(s, 2);
}

// Slide 3
{
  const s = pptx.addSlide();
  bg(s, C.orange);
  title(s, "Why Was This Project Built?", "Because beginners usually do not need more charts; they need clearer answers.", C.orange);
  bullets(s, [
    "Many people want to start investing, but they are unsure how much they can invest safely.",
    "Stock market apps show many charts, but a beginner may not know what to look for.",
    "This project gives simple explanations instead of overwhelming the user with raw data.",
    "It does not force a decision; it helps the user understand the data before deciding.",
  ], 0.9, 1.45, 7.1, 4.6, 18);
  card(s, "One-line Purpose", "To act like a helpful guide that explains investment and stock information in plain English.", 8.35, 2.15, 3.7, 1.75, "FFF7ED", C.orange);
  footer(s, 3);
}

// Slide 4
{
  const s = pptx.addSlide();
  bg(s, C.blue);
  title(s, "What Problems Does It Solve?", "It answers the common questions a new investor usually has.", C.blue);
  card(s, "Problem 1", "Can I invest something every month after handling my regular expenses?", 0.75, 1.35, 3.65, 1.45, "EFF6FF", C.blue);
  card(s, "Problem 2", "Am I a safe investor, a balanced investor, or someone who can take more risk?", 4.85, 1.35, 3.65, 1.45, "F0FDFA", C.teal);
  card(s, "Problem 3", "Among the stocks in the dataset, which one looks better and why?", 8.95, 1.35, 3.65, 1.45, "FFF7ED", C.orange);
  card(s, "Problem 4", "Can I ask questions naturally instead of searching through tables manually?", 2.55, 3.85, 3.65, 1.35, "F5F3FF", C.purple);
  card(s, "Problem 5", "Can the chatbot stay focused and avoid answering unrelated questions?", 7.05, 3.85, 3.65, 1.35, "FFF1F2", C.rose);
  footer(s, 4);
}

// Slide 5
{
  const s = pptx.addSlide();
  bg(s, C.teal);
  title(s, "How Will the User Use It?", "The user journey is simple and does not require technical knowledge.", C.teal);
  flow(s, "Open App", 0.7, 1.65, 1.55, C.teal);
  flow(s, "Enter Profile", 2.9, 1.65, 1.75, C.blue);
  flow(s, "AI Analyzes", 5.3, 1.65, 1.75, C.purple);
  flow(s, "See Results", 7.7, 1.65, 1.75, C.green);
  flow(s, "Ask Chatbot", 10.1, 1.65, 1.75, C.orange);
  arrow(s, 2.25, 1.96, 2.9, 1.96);
  arrow(s, 4.65, 1.96, 5.3, 1.96);
  arrow(s, 7.05, 1.96, 7.7, 1.96);
  arrow(s, 9.45, 1.96, 10.1, 1.96);
  card(s, "What the user enters", "Basic financial details like income, expenses, debt, emergency fund, savings goal, and investment horizon.", 0.95, 3.35, 5.25, 1.55, "F0FDFA", C.teal);
  card(s, "What the user receives", "A clear investment suggestion, risk category, allocation idea, future projection, stock ranking, and chatbot explanation.", 6.95, 3.35, 5.25, 1.55, "EFF6FF", C.blue);
  footer(s, 5);
}

// Slide 6
{
  const s = pptx.addSlide();
  bg(s, C.green);
  title(s, "What Does the App Tell the User?", "The results are shown in a way a beginner can understand.", C.green);
  card(s, "Investment Amount", "A practical monthly amount the user may consider investing.", 0.75, 1.3, 3.65, 1.35, "ECFDF5", C.green);
  card(s, "Risk Category", "A simple risk label so the user understands their investment style.", 4.85, 1.3, 3.65, 1.35, "EFF6FF", C.blue);
  card(s, "Portfolio Allocation", "A basic idea of how the investment can be divided across asset types.", 8.95, 1.3, 3.65, 1.35, "F5F3FF", C.purple);
  card(s, "Stock Ranking", "A ranked view of stocks based on return, momentum, volatility, and drawdown.", 0.75, 3.45, 3.65, 1.35, "FFF7ED", C.orange);
  card(s, "Market Signal", "A simple trend signal that says whether the market looks bullish, bearish, or sideways.", 4.85, 3.45, 3.65, 1.35, "ECFEFF", C.cyan);
  card(s, "Chatbot Reply", "A direct answer to the user's question, written in simple language.", 8.95, 3.45, 3.65, 1.35, "FFF1F2", C.rose);
  footer(s, 6);
}

// Slide 7
{
  const s = pptx.addSlide();
  bg(s, C.purple);
  title(s, "Role of the Chatbot", "The chatbot makes the project feel easier to use.", C.purple);
  card(s, "Valid Questions", "How much should I invest monthly?\nWhat is my risk level?\nWhich is the best stock?\nCompare RELIANCE and TCS\nIs INFY risky?", 0.85, 1.45, 5.35, 2.45, "F5F3FF", C.purple);
  card(s, "Invalid Question Handling", "If the user asks about cricket, movies, or any unrelated topic, the chatbot does not pretend to know everything.\n\nReply: Please ask a valid question related to stock market or investment.", 7.0, 1.45, 5.35, 2.45, "FFF1F2", C.rose);
  bullets(s, [
    "The chatbot answers using the project's own data and models.",
    "It is not a general-purpose chatbot.",
    "It stays focused on investment and stock-market related questions.",
  ], 1.1, 4.65, 10.6, 1.3, 16);
  footer(s, 7);
}

// Slide 8
{
  const s = pptx.addSlide();
  bg(s, C.cyan);
  title(s, "Technical Part in Simple Words", "Behind the simple interface, a few AI components work together.", C.cyan);
  card(s, "Investment Model", "Learns from user profile data and estimates a monthly investment amount.", 0.75, 1.35, 3.65, 1.35, "ECFEFF", C.cyan);
  card(s, "Risk Model", "Reads the profile and places the user into an easy risk category.", 4.85, 1.35, 3.65, 1.35, "F0FDFA", C.teal);
  card(s, "Market Model", "Looks at past market movement as a sequence and gives a trend signal.", 8.95, 1.35, 3.65, 1.35, "EFF6FF", C.blue);
  card(s, "Chatbot Brain", "Understands what type of question the user is asking.", 2.0, 3.55, 4.1, 1.45, "F5F3FF", C.purple);
  card(s, "Feature Engineering", "Turns raw stock prices into useful signals like trend, risk, momentum, and volume change.", 7.25, 3.55, 4.1, 1.45, "FFF7ED", C.orange);
  footer(s, 8);
}

// Slide 9
{
  const s = pptx.addSlide();
  bg(s, C.amber);
  title(s, "How to Present the Demo?", "A smooth flow you can follow in class.", C.amber);
  bullets(s, [
    "Start by saying this project helps beginners understand investment decisions.",
    "Show the profile sidebar and explain the inputs one by one.",
    "Show the recommendation cards and risk category.",
    "Open the stock ranking table and explain that it comes from external stock data.",
    "Ask the chatbot: Which is the best stock?",
    "Ask: Compare RELIANCE and TCS.",
    "Ask an unrelated question to show that the bot stays within its domain.",
  ], 0.9, 1.4, 7.0, 4.8, 16);
  card(s, "Important Line", "This project is for learning and demonstration. It explains data, but it is not a real financial advisor.", 8.35, 2.4, 3.75, 1.65, "FFFBEB", C.amber);
  footer(s, 9);
}

// Slide 10
{
  const s = pptx.addSlide();
  s.background = { color: C.navy };
  s.addShape(pptx.ShapeType.rect, { x: 0, y: 0, w: 13.333, h: 7.5, fill: { color: C.navy }, line: { color: C.navy } });
  s.addText("Conclusion", { x: 0.78, y: 0.9, w: 4.6, h: 0.55, fontSize: 34, bold: true, color: C.white, margin: 0 });
  s.addText("Overall, this project is a beginner-friendly AI assistant that helps users understand their investment capacity and stock market data in plain English.", { x: 0.82, y: 1.9, w: 10.2, h: 0.9, fontSize: 19, color: "E5E7EB", fit: "shrink", margin: 0 });
  card(s, "What it teaches", "How data, machine learning, feature engineering, chatbot logic, and UI design come together in one project.", 0.85, 3.45, 3.8, 1.35, "ECFEFF", C.cyan);
  card(s, "What it solves", "It reduces confusion by giving simple explanations for investment amount, risk level, and stock comparison.", 4.95, 3.45, 3.8, 1.35, "ECFDF5", C.green);
  card(s, "Final Reminder", "It is for education and understanding, not real trading advice.", 9.05, 3.45, 3.3, 1.35, "FFF7ED", C.amber);
  s.addText("Thank You\nQuestions?", { x: 0.85, y: 5.8, w: 4.0, h: 0.65, fontSize: 29, bold: true, color: "A7F3D0", margin: 0, breakLine: false });
  footer(s, 10);
}

async function addTransitions(filePath) {
  const zip = await JSZip.loadAsync(fs.readFileSync(filePath));
  const slides = Object.keys(zip.files)
    .filter((name) => /^ppt\/slides\/slide\d+\.xml$/.test(name))
    .sort((a, b) => Number(a.match(/slide(\d+)/)[1]) - Number(b.match(/slide(\d+)/)[1]));
  for (let i = 0; i < slides.length; i++) {
    let xml = await zip.file(slides[i]).async("string");
    const effect = i % 2 === 0 ? '<p:fade/>' : '<p:push dir="l"/>';
    xml = xml.replace("</p:cSld>", `</p:cSld><p:transition spd="med" advClick="1">${effect}</p:transition>`);
    zip.file(slides[i], xml);
  }
  fs.writeFileSync(filePath, await zip.generateAsync({ type: "nodebuffer" }));
}

pptx.writeFile({ fileName: outputPath }).then(async () => {
  await addTransitions(outputPath);
  console.log(outputPath);
});
