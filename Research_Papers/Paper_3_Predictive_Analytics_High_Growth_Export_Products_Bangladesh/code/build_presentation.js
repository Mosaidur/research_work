const pptxgen = require("pptxgenjs");
const { applyTheme } = require("C:/Users/Mosaidur/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/local-agent-mode-sessions/skills-plugin/3b6be974-f415-4d10-96a4-e0e96d78a089/c17f2aad-ef43-4479-96bf-f7c3e98e0788/skills/pptx/scripts/apply_theme.js");

const THEME = {
  name: "Export Growth", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "0B2A3C", lt1: "FFFFFF", dk2: "1C7C7D", lt2: "E6F0F1", accent1: "1C7C7D", accent2: "F2A541", accent3: "0B2A3C", accent4: "5B8DB8", accent5: "8AA7A9", accent6: "C0392B", hlink: "1C7C7D", folHlink: "5B8DB8" },
};
const HEX = { navy: "0B2A3C", teal: "1C7C7D", amber: "F2A541", pale: "E6F0F1", blue: "5B8DB8", grey: "8AA7A9", red: "C0392B", ink: "0B2A3C", mute: "55707D" };

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title = "Predicting High-Growth Export Products: Evidence from Bangladesh";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

pres.defineSlideMaster({
  title: "CONTENT", background: { color: "FFFFFF" },
  objects: [],
  slideNumber: { x: 9.1, y: 5.25, w: 0.5, h: 0.25, fontSize: 10, color: HEX.mute, align: "right" },
  margin: [0.5, 0.5, 0.5, 0.5],
});
pres.defineSlideMaster({
  title: "DARK", background: { color: HEX.navy },
  objects: [],
});

const OPEN = { fontFace: "Calibri", color: HEX.ink };
function title(s, t, dark) {
  s.addText(t, { x: 0.5, y: 0.3, w: 9, h: 0.7, fontFace: "Cambria", fontSize: 32, bold: true, color: dark ? "FFFFFF" : HEX.navy, margin: 0, valign: "middle", isTextBox: true, objectName: "Title" });
}
function card(s, x, y, w, h, name) {
  s.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: HEX.pale }, line: { color: HEX.pale }, objectName: name || "Card" });
}

// 1. Title
let s = pres.addSlide({ masterName: "DARK" });
s.addText("Predicting High-Growth Export Products from Product-Level Trade Data", { x: 0.6, y: 1.2, w: 8.8, h: 1.6, fontFace: "Cambria", fontSize: 36, bold: true, color: "FFFFFF", margin: 0, valign: "top", isTextBox: true, objectName: "Title" });
s.addText("Evidence from Bangladesh, HS-8 level, FY2011-12 to FY2025-26", { x: 0.6, y: 3.0, w: 8.8, h: 0.5, fontFace: "Calibri", fontSize: 20, color: HEX.amber, margin: 0, isTextBox: true, objectName: "Subtitle" });
s.addText("Models used and how accurate they are", { x: 0.6, y: 3.6, w: 8.8, h: 0.4, fontFace: "Calibri", fontSize: 16, color: "CADCE0", margin: 0, isTextBox: true, objectName: "Tagline" });
s.addText("[Author names and affiliations]   |   Target journal: IEEE Access", { x: 0.6, y: 4.9, w: 8.8, h: 0.35, fontFace: "Calibri", fontSize: 12, color: "CADCE0", margin: 0, isTextBox: true, objectName: "Footer" });
s.addNotes("Overview: we ask whether annual product-level export data can rank Bangladesh's HS-8 products by their chance of fast growth over the next two years, which models we tested, and how accurate they are.");

// 2. Question
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "The question");
card(s, 0.5, 1.2, 4.3, 3.6, "Question card");
s.addText([
  { text: "Policy need", options: { bold: true, fontSize: 20, color: HEX.teal, breakLine: true } },
  { text: "Bangladesh exports are concentrated in a few garment groups, and policy calls for diversification.", options: { fontSize: 16, breakLine: true } },
  { text: " ", options: { fontSize: 8, breakLine: true } },
  { text: "Practical question", options: { bold: true, fontSize: 20, color: HEX.teal, breakLine: true } },
  { text: "Given a product's history up to year t, can a model rank products by their chance of fast growth over the next two years?", options: { fontSize: 16 } },
], { x: 0.7, y: 1.35, w: 3.9, h: 3.3, ...OPEN, margin: 0, valign: "top", isTextBox: true, objectName: "Question text" });
s.addText("Target (high-growth product)", { x: 5.2, y: 1.2, w: 4.3, h: 0.4, fontFace: "Calibri", fontSize: 20, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "Target heading" });
const tg = [["20%", "or more growth a year over 2 years"], ["US$100k", "minimum export value at the start"], ["No dip", "below the starting value in between"]];
tg.forEach((r, i) => {
  const y = 1.75 + i * 1.0;
  s.addText(r[0], { x: 5.2, y, w: 1.9, h: 0.8, fontFace: "Cambria", fontSize: 26, bold: true, color: HEX.navy, margin: 0, valign: "middle", isTextBox: true, objectName: "Target value " + (i + 1) });
  s.addText(r[1], { x: 7.1, y, w: 2.4, h: 0.8, fontFace: "Calibri", fontSize: 15, color: HEX.ink, margin: 0, valign: "middle", isTextBox: true, objectName: "Target text " + (i + 1) });
});
s.addNotes("The label was fixed in advance: at least 20% a year compound growth over two years, a start value of at least US$100,000, and no dip below the starting value. 23.7% of eligible product-years meet it.");

// 3. Data
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Data and panel");
const st = [["15", "fiscal years\n2011-12 to 2025-26"], ["5,347", "HS-8 product\ncodes"], ["9,565", "eligible product-\nyears modelled"], ["52", "features (30 base\n+ 22 market/peer)"], ["23.7%", "share that are\nhigh-growth"]];
st.forEach((r, i) => {
  const x = 0.5 + i * 1.82;
  card(s, x, 1.3, 1.7, 2.2, "Stat card " + (i + 1));
  s.addText(r[0], { x, y: 1.45, w: 1.7, h: 0.8, fontFace: "Cambria", fontSize: 32, bold: true, color: HEX.teal, align: "center", margin: 0, isTextBox: true, objectName: "Stat value " + (i + 1) });
  s.addText(r[1], { x: x + 0.1, y: 2.3, w: 1.5, h: 1.0, fontFace: "Calibri", fontSize: 14, color: HEX.ink, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: "Stat label " + (i + 1) });
});
s.addText([
  { text: "Source: Export Promotion Bureau country-wise export tables (US$).", options: { bullet: true, breakLine: true } },
  { text: "Features use only data up to the origin year (leakage test passes).", options: { bullet: true, breakLine: true } },
  { text: "FY2022-23 and FY2023-24 look like post-revision EPB values (a limitation).", options: { bullet: true } },
], { x: 0.5, y: 3.75, w: 9, h: 1.3, fontFace: "Calibri", fontSize: 14, color: HEX.ink, paraSpaceAfter: 4, margin: 0, valign: "top", isTextBox: true, objectName: "Data notes" });
s.addNotes("The panel has 5,347 HS-8 codes over 15 fiscal years; after eligibility filters there are 9,565 modelled product-years. FY2022-23 parsed at US$46.4bn versus US$55.6bn first announced: press reports an EPB revision of FY2022-23 and FY2023-24.");

// 4. Evaluation design
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "How we tested");
s.addText("Expanding window, 7 test years", { x: 0.5, y: 1.15, w: 9, h: 0.4, fontFace: "Calibri", fontSize: 20, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "Design heading" });
const yrs = [2017, 2018, 2019, 2020, 2021, 2022, 2023];
yrs.forEach((y, i) => {
  const x = 0.5 + i * 1.28;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.7, w: 1.18, h: 0.8, rectRadius: 0.1, fill: { color: i % 2 ? HEX.teal : HEX.navy }, line: { color: HEX.pale }, objectName: "Origin " + y });
  s.addText(String(y), { x, y: 1.7, w: 1.18, h: 0.8, fontFace: "Calibri", fontSize: 18, bold: true, color: "FFFFFF", align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Origin label " + y });
});
s.addText("Each test year: train on earlier years only, pick settings on the latest earlier year, score the next unseen year.", { x: 0.5, y: 2.65, w: 9, h: 0.6, fontFace: "Calibri", fontSize: 15, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Design text" });
const mets = [["Lift", "PR-AUC divided by the share of positives; 1.0 = chance"], ["AUC", "chance that a true high-growth product ranks above a non-growth one; 0.5 = chance"], ["Top-50 precision", "share of the 50 highest-ranked products that grow fast"]];
mets.forEach((m, i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 3.4, 2.9, 1.65, "Metric card " + (i + 1));
  s.addText(m[0], { x: x + 0.15, y: 3.5, w: 2.6, h: 0.4, fontFace: "Calibri", fontSize: 16, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "Metric name " + (i + 1) });
  s.addText(m[1], { x: x + 0.15, y: 3.9, w: 2.6, h: 1.05, fontFace: "Calibri", fontSize: 12, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Metric text " + (i + 1) });
});
s.addNotes("Plain accuracy is not used as the headline: predicting that no product grows is right 76.6% of the time. The no-skill lift measured by shuffling labels is 1.026, so anything near 1.03 is chance.");

// 5. Models used
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Models used");
const fam = [
  ["Simple rules (4)", "Last-year growth, 3-year growth, previous label, size rank"],
  ["Classical time series (4)", "Naive drift (2 versions), damped ETS, ARIMA(1,1,0)"],
  ["Linear and simple ML (6)", "Logit, ridge, lasso, decision tree, k-nearest neighbours, SVM"],
  ["Ensembles and neural net (7)", "Random forest, extra trees, gradient boosting, XGBoost, LightGBM, CatBoost, MLP"],
  ["Combinations (3)", "Rank average, stacking, ridge with chapter intercepts"],
];
fam.forEach((f, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.5 + col * 4.6, y = 1.2 + row * 1.3;
  const w = (i === 4) ? 9 : 4.4;
  card(s, x, y, w, 1.15, "Family card " + (i + 1));
  s.addText(f[0], { x: x + 0.15, y: y + 0.08, w: w - 0.3, h: 0.38, fontFace: "Calibri", fontSize: 16, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "Family name " + (i + 1) });
  s.addText(f[1], { x: x + 0.15, y: y + 0.46, w: w - 0.3, h: 0.62, fontFace: "Calibri", fontSize: 13, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Family models " + (i + 1) });
});
s.addText("Feature sets: base (30), rich (52), pruned (49); tree models averaged over 5 seeds.", { x: 0.5, y: 4.95, w: 8.6, h: 0.35, fontFace: "Calibri", fontSize: 12, color: HEX.mute, margin: 0, isTextBox: true, objectName: "Feature note" });
s.addNotes("In total 13 learning models on three feature sets (27 model-and-feature-set rows), four rules, four time-series baselines and three combinations. A hierarchical reconciliation method was dropped when the scope became HS-8 only; the GRU was not run.");

// 6. Accuracy chart
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Accuracy: lift by model");
const names = ["Ridge logit", "Lasso logit", "CatBoost", "Logit (all)", "LightGBM", "XGBoost", "Random forest", "Gradient boosting", "MLP", "Extra trees", "Decision tree", "SVM", "k-NN", "Damped ETS", "Last-year growth rule"];
const lifts = [1.159, 1.158, 1.155, 1.149, 1.144, 1.142, 1.138, 1.132, 1.100, 1.098, 1.044, 1.043, 1.031, 1.042, 1.008];
s.addChart(pres.charts.BAR, [{ name: "Lift", labels: names.slice().reverse(), values: lifts.slice().reverse() }], {
  x: 0.5, y: 1.05, w: 6.3, h: 4.2, barDir: "bar", chartColors: [HEX.teal], showTitle: false, showLegend: false,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.000", dataLabelFontSize: 10, dataLabelColor: HEX.ink, dataLabelFontFace: "Calibri",
  catAxisLabelFontSize: 10, catAxisLabelColor: HEX.ink, catAxisLabelFontFace: "Calibri", valAxisLabelFontSize: 10, valAxisLabelColor: HEX.mute, valAxisLabelFontFace: "Calibri",
  valAxisMinVal: 0.9, valAxisMaxVal: 1.25, valAxisMajorUnit: 0.05, valAxisLabelFormatCode: "0.00",
  valGridLine: { color: "D5E3E5", size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 40,
});
card(s, 7.0, 1.2, 2.5, 3.9, "Reading card");
s.addText([
  { text: "Chance level", options: { bold: true, color: HEX.teal, fontSize: 14, breakLine: true } },
  { text: "1.026 (shuffled labels)", options: { fontSize: 18, bold: true, color: HEX.navy, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "Best models", options: { bold: true, color: HEX.teal, fontSize: 14, breakLine: true } },
  { text: "about 1.16", options: { fontSize: 18, bold: true, color: HEX.navy, breakLine: true } },
  { text: "a gain of +0.12 to +0.15", options: { fontSize: 12, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "Rules and time series sit at chance (0.88 to 1.04)", options: { fontSize: 12 } },
], { x: 7.15, y: 1.3, w: 2.2, h: 3.7, fontFace: "Calibri", color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Reading text" });
s.addNotes("Lift = PR-AUC divided by prevalence, mean over seven test origins, rich feature set. All 27 model rows beat chance after Holm correction, but the differences among the top eight are inside the noise. Trees do not beat regularised logistic regression.");

// 7. Accuracy table
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Accuracy by model");
const H = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy }, fontSize: 13, align: "center", valign: "middle" } });
const R = (a, hi) => a.map((t, i) => ({ text: t, options: { fontSize: 13, color: HEX.ink, align: i ? "center" : "left", valign: "middle", bold: !!hi, fill: { color: hi ? HEX.pale : "FFFFFF" } } }));
s.addTable([
  [H("Model"), H("Lift"), H("AUC"), H("Top-50 precision")],
  R(["Ridge logit", "1.159", "0.544", "32.3%"]),
  R(["CatBoost", "1.155", "0.545", "32.3%"]),
  R(["Logit (all features)", "1.149", "0.542", "32.6%"]),
  R(["LightGBM", "1.144", "0.537", "32.6%"]),
  R(["XGBoost", "1.142", "0.540", "32.9%"]),
  R(["Random forest", "1.138", "0.547", "30.3%"]),
  R(["Best single: CatBoost, pruned set", "1.169", "0.554", "33.7%"], true),
  R(["Damped ETS (best time series)", "1.042", "0.520", "19.2%"]),
  R(["Last-year growth rule", "1.008", "0.480", "21.1%"]),
  R(["Chance", "1.026", "0.500", "23.4%"], true),
], { x: 0.5, y: 1.1, w: 9, colW: [4.2, 1.4, 1.4, 2.0], rowH: 0.36, border: { type: "solid", pt: 0.5, color: "D5E3E5" }, fontFace: "Calibri", margin: [0, 0.1, 0, 0.1], autoPage: false, objectName: "Accuracy table" });
s.addText("Rich feature set, base label, mean over 7 test years (2017-2023). Top-50 precision: share of each year's 50 highest-ranked products that became high-growth.", { x: 0.5, y: 4.85, w: 8.2, h: 0.5, fontFace: "Calibri", fontSize: 11, color: HEX.mute, margin: 0, valign: "top", isTextBox: true, objectName: "Table note" });
s.addNotes("Top-50 precision for the time-series row is the lift value 0.819 times the 23.4% base rate (19.2%); the rule row uses the measured 21.1%. AUC for CatBoost pruned 0.554 is the best single configuration. Differences among models are within year-to-year noise (standard deviation of lift across years is 0.06 to 0.12).");

// 8. Plain accuracy
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Accuracy in plain terms");
const pl = [["67-75%", "plain accuracy of the models (top-50 or top-20% called positive)", "vs 76.6% by predicting that nothing grows"], ["0.51-0.52", "balanced accuracy", "0.50 is chance"], ["32-34%", "of the 50 flagged products grow fast", "vs 23.4% by chance"], ["7%", "of all fast growers are inside the top 50 each year", "recall is low"]];
pl.forEach((p, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.5 + col * 4.6, y = 1.2 + row * 1.9;
  card(s, x, y, 4.4, 1.75, "Plain card " + (i + 1));
  s.addText(p[0], { x: x + 0.2, y: y + 0.1, w: 4.0, h: 0.7, fontFace: "Cambria", fontSize: 30, bold: true, color: HEX.teal, margin: 0, valign: "middle", isTextBox: true, objectName: "Plain value " + (i + 1) });
  s.addText(p[1], { x: x + 0.2, y: y + 0.8, w: 4.0, h: 0.5, fontFace: "Calibri", fontSize: 13, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Plain text " + (i + 1) });
  s.addText(p[2], { x: x + 0.2, y: y + 1.32, w: 4.0, h: 0.35, fontFace: "Calibri", fontSize: 12, italic: true, color: HEX.mute, margin: 0, isTextBox: true, objectName: "Plain note " + (i + 1) });
});
s.addText("Probabilities are not calibrated (negative Brier skill): use the scores to rank, not as chances.", { x: 0.5, y: 5.0, w: 9, h: 0.35, fontFace: "Calibri", fontSize: 13, bold: true, color: HEX.navy, margin: 0, isTextBox: true, objectName: "Calibration note" });
s.addNotes("Accuracy values are for the base label at two cut-offs (top 50 and top 20% of scores). Because only 23.4% are positive, accuracy is below the 76.6% of a model that never flags anything, which is why we report ranking measures.");

// 9. Stricter labels
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Stricter labels rank better");
const g = ["20%", "30%", "40%", "50%"];
const chartBase = { showLegend: true, legendPos: "b", legendFontSize: 10, legendColor: HEX.ink, legendFontFace: "Calibri", showTitle: true, titleFontSize: 14, titleColor: HEX.navy, titleFontFace: "Calibri", catAxisLabelFontSize: 10, catAxisLabelColor: HEX.ink, catAxisLabelFontFace: "Calibri", valAxisLabelFontSize: 10, valAxisLabelColor: HEX.mute, valAxisLabelFontFace: "Calibri", valGridLine: { color: "D5E3E5", size: 0.5 }, catGridLine: { style: "none" }, lineSize: 2.5, lineDataSymbolSize: 7 };
s.addChart(pres.charts.LINE, [
  { name: "Ridge", labels: g, values: [1.135, 1.227, 1.406, 1.625] },
  { name: "CatBoost", labels: g, values: [1.133, 1.240, 1.421, 1.639] },
  { name: "No-skill", labels: g, values: [1.030, 1.034, 1.044, 1.060] },
], { ...chartBase, x: 0.5, y: 1.1, w: 4.4, h: 3.5, title: "Lift (2-year horizon)", chartColors: [HEX.teal, HEX.navy, HEX.amber], valAxisMinVal: 1.0, valAxisMaxVal: 1.7, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0" });
s.addChart(pres.charts.LINE, [
  { name: "Ridge", labels: g, values: [0.537, 0.569, 0.605, 0.644] },
  { name: "CatBoost", labels: g, values: [0.543, 0.579, 0.624, 0.665] },
  { name: "Last-year rule", labels: g, values: [0.480, 0.479, 0.477, 0.472] },
], { ...chartBase, x: 5.1, y: 1.1, w: 4.4, h: 3.5, title: "AUC (2-year horizon)", chartColors: [HEX.teal, HEX.navy, HEX.amber], valAxisMinVal: 0.4, valAxisMaxVal: 0.7, valAxisMajorUnit: 0.1, valAxisLabelFormatCode: "0.0" });
s.addText("Growth threshold on the x-axis. AUC does not depend on how rare the positives are, so the gain is real; but 50% labels have only about 108 positives per year and are noisier.", { x: 0.5, y: 4.7, w: 9, h: 0.6, fontFace: "Calibri", fontSize: 12, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Threshold note" });
s.addNotes("Hypothesis H4: stricter labels give higher lift. Supported in direction. At 50% over three years the across-year standard deviation of ridge lift reaches 0.47, so treat the strict labels as indicative.");

// 10. SHAP
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "What the models use");
const gl = ["Market structure", "Growth history", "Size", "Peer products", "Age", "Macro year", "Chapter dummies"];
const gv = [29.7, 23.1, 21.1, 12.3, 6.5, 3.8, 3.5];
s.addChart(pres.charts.BAR, [{ name: "Share of SHAP (%)", labels: gl.slice().reverse(), values: gv.slice().reverse() }], {
  x: 0.5, y: 1.1, w: 5.4, h: 3.9, barDir: "bar", chartColors: [HEX.teal], showTitle: true, title: "Share of total SHAP value (%)", titleFontSize: 14, titleColor: HEX.navy, titleFontFace: "Calibri", showLegend: false,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "0.0", dataLabelFontSize: 10, dataLabelColor: HEX.ink, dataLabelFontFace: "Calibri",
  catAxisLabelFontSize: 10, catAxisLabelColor: HEX.ink, catAxisLabelFontFace: "Calibri", valAxisLabelFontSize: 10, valAxisLabelColor: HEX.mute, valAxisLabelFontFace: "Calibri",
  valAxisMinVal: 0, valAxisMaxVal: 36, valGridLine: { color: "D5E3E5", size: 0.5 }, catGridLine: { style: "none" }, barGapWidthPct: 40,
});
card(s, 6.1, 1.2, 3.4, 3.8, "Drivers card");
s.addText([
  { text: "Top features", options: { bold: true, color: HEX.teal, fontSize: 16, breakLine: true } },
  { text: "Size rank within its chapter", options: { bullet: true, breakLine: true } },
  { text: "Share of value in newly entered markets", options: { bullet: true, breakLine: true } },
  { text: "Age of the export line", options: { bullet: true, breakLine: true } },
  { text: "Number of new markets", options: { bullet: true, breakLine: true } },
  { text: "Growth of peer products", options: { bullet: true, breakLine: true } },
  { text: " ", options: { fontSize: 6, breakLine: true } },
  { text: "No single feature dominates; macro year is only 4% (dropping it costs about 0.006-0.008 lift).", options: { fontSize: 12 } },
], { x: 6.25, y: 1.3, w: 3.1, h: 3.6, fontFace: "Calibri", fontSize: 13, color: HEX.ink, paraSpaceAfter: 3, margin: 0, valign: "top", isTextBox: true, objectName: "Drivers text" });
s.addNotes("SHAP values for LightGBM on the rich set, explained on the 2023 origin. They show what the model uses, not causes. The first two feature values were read from a partly cut screen in the notebook and are approximate.");

// 11. Ranked list
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Ranked list: use as a short list");
const Hh = (t) => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: HEX.navy }, fontSize: 12, align: "center", valign: "middle" } });
const Rr = (a) => a.map((t, i) => ({ text: t, options: { fontSize: 12, color: HEX.ink, align: i > 1 ? "center" : "left", valign: "middle" } }));
s.addTable([
  [Hh("HS-8 code"), Hh("Product"), Hh("FY2025-26 value (US$m)"), Hh("Last-year growth")],
  Rr(["61151000", "Graduated compression hosiery", "0.36", "-71%"]),
  Rr(["62045100", "Skirts and divided skirts of wool", "0.23", "-79%"]),
  Rr(["61121900", "Track-suits of other textiles", "1.28", "-48%"]),
  Rr(["42032100", "Gloves and mitts for sports", "0.76", "-35%"]),
  Rr(["42023900", "Articles carried in the pocket", "0.94", "-61%"]),
], { x: 0.5, y: 1.1, w: 9, colW: [1.3, 4.0, 2.3, 1.4], rowH: 0.34, border: { type: "solid", pt: 0.5, color: "D5E3E5" }, fontFace: "Calibri", margin: [0, 0.1, 0, 0.1], autoPage: false, objectName: "Top list table" });
const rs = [["1.31x", "top-50 hit rate vs base rate across 7 years (2 weak years)"], ["0.22", "overlap of top-50 lists between consecutive years"], ["21 of 50", "stable across all 10 model runs"]];
rs.forEach((r, i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 3.3, 2.9, 1.7, "Stability card " + (i + 1));
  s.addText(r[0], { x: x + 0.15, y: 3.4, w: 2.6, h: 0.65, fontFace: "Cambria", fontSize: 28, bold: true, color: HEX.teal, margin: 0, valign: "middle", isTextBox: true, objectName: "Stability value " + (i + 1) });
  s.addText(r[1], { x: x + 0.15, y: 4.1, w: 2.6, h: 0.85, fontFace: "Calibri", fontSize: 12, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Stability text " + (i + 1) });
});
s.addNotes("Top of the FY2025-26 list (rank average of ridge, CatBoost and LightGBM; 1,059 eligible products): small garment and accessory lines that fell sharply last year, so the models favour rebounds from a low base. Read it as a short list for expert review, not as emerging winners.");

// 12. Limitations
s = pres.addSlide({ masterName: "CONTENT" });
title(s, "Limits to keep in mind");
const lim = [
  ["Few test years", "7 test years; year-to-year lift ranges from 0.98 to 1.31 for the best models"],
  ["Data revision", "FY2022-23 and FY2023-24 appear to be post-revision EPB values; exposed years show no lower lift"],
  ["Thin data", "Annual product values only: no prices, tariffs, firms or world demand"],
  ["Interactive runs", "Numbers come from live notebook sessions; a saved full rerun is still to do"],
];
lim.forEach((l, i) => {
  const col = i % 2, row = Math.floor(i / 2);
  const x = 0.5 + col * 4.6, y = 1.2 + row * 1.85;
  card(s, x, y, 4.4, 1.7, "Limit card " + (i + 1));
  s.addText(l[0], { x: x + 0.2, y: y + 0.12, w: 4.0, h: 0.4, fontFace: "Calibri", fontSize: 17, bold: true, color: HEX.teal, margin: 0, isTextBox: true, objectName: "Limit name " + (i + 1) });
  s.addText(l[1], { x: x + 0.2, y: y + 0.55, w: 4.0, h: 1.05, fontFace: "Calibri", fontSize: 14, color: HEX.ink, margin: 0, valign: "top", isTextBox: true, objectName: "Limit text " + (i + 1) });
});
s.addNotes("Also: pruned feature set was chosen on the same test years (exploratory); model confidence set not run (seven test years are too few); label counts a rebound from a low base as growth.");

// 13. Conclusion
s = pres.addSlide({ masterName: "DARK" });
title(s, "Conclusion", true);
s.addText([
  { text: "Models rank products better than chance: lift about 1.16 vs 1.03, AUC about 0.55", options: { bullet: true, breakLine: true } },
  { text: "Rules and time-series models do not beat chance", options: { bullet: true, breakLine: true } },
  { text: "Boosted trees do not beat ridge logistic regression; the edge is model-independent", options: { bullet: true, breakLine: true } },
  { text: "Top-50 picks: 32-34% grow fast vs 23% by chance", options: { bullet: true, breakLine: true } },
  { text: "Best use: screening short lists for expert review, not forecasting", options: { bullet: true } },
], { x: 0.6, y: 1.3, w: 8.8, h: 2.9, fontFace: "Calibri", fontSize: 18, color: "FFFFFF", paraSpaceAfter: 8, margin: 0, valign: "top", isTextBox: true, objectName: "Conclusion text" });
s.addText("Next: add price, tariff and demand data, firm-level information and a prospective test of published short lists.", { x: 0.6, y: 4.4, w: 8.8, h: 0.7, fontFace: "Calibri", fontSize: 15, italic: true, color: HEX.amber, margin: 0, valign: "top", isTextBox: true, objectName: "Next steps" });
s.addNotes("Close with the honest message: a small but real ranking skill, useful for screening; not a precise forecasting system.");

(async () => {
  const out = "C:/Resreach/Research_Papers/Paper_3_Predictive_Analytics_High_Growth_Export_Products_Bangladesh/presentation/Paper3_Presentation.pptx";
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("written", out);
})();
