"use strict";

const byId = id => document.getElementById(id);
const form = byId("controls");
const output = byId("output");
const statusLine = byId("status");
const fmt = value => typeof value === "number"
  ? value.toLocaleString("vi-VN", {maximumSignificantDigits: 6}) : value;
const percentage = value => fmt(100 * value) + "%";
const sample = "9 11 8 10 12 10 13 9";
const matrix = "1 2\n2 4\n3 3\n4 5";
const sides = {"two-sided":"Hai phía", lower:"Cận dưới", upper:"Cận trên"};
const intervalNames = {student:"Trung bình · Student t", known:"Trung bình · biết σ",
  variance:"Phương sai · χ²", wilson:"Tỷ lệ · Wilson"};
const topics = {
  statistics: ["Dữ liệu mẫu", "Đặc trưng của mẫu", {grouped:"Bảng khoảng · thu nhập",
    sample:"Mẫu một chiều", frequency:"Bảng tần số", vector:"Mẫu nhiều chiều"}],
  intervals: ["Thiết lập khoảng", "Khoảng tin cậy", intervalNames],
  regression: ["Dữ liệu huấn luyện", "Hồi quy OLS và MAP"],
  mle: ["Mô hình xác suất", "Ước lượng hợp lý cực đại", {normal:"Chuẩn một chiều",
    multivariate:"Chuẩn nhiều chiều", poisson:"Poisson", exponential:"Mũ",
    binomial:"Nhị thức", categorical:"Phân loại"}],
  map: ["Mô hình Beta–Bernoulli", "Ước lượng hậu nghiệm cực đại"],
  experiments: ["Kết quả đã lưu", "Thực nghiệm của chương", {coverage:"Độ phủ khoảng tin cậy",
    bias:"Độ chệch phương sai", rmse:"Sai số ước lượng trung bình", prior:"Ảnh hưởng của tiên nghiệm"}],
};
const drafts = new Map();
const modes = new Map();
let tab, mode, requestNumber = 0;
let evidence;

function element(tag, content, className) {
  const el = document.createElement(tag);
  if (content !== undefined) el.textContent = content;
  if (className) el.className = className;
  return el;
}
function field(name, title, initial, options = {}) {
  const label = element("label", title);
  let control;
  if (options.choices) {
    control = element("select");
    for (const [value, caption] of Object.entries(options.choices)) {
      const option = element("option", caption);
      option.value = value;
      control.add(option);
    }
  } else if (options.list) {
    control = element("textarea");
    control.rows = options.list === "matrix" ? 4 : 2;
    control.dataset.list = options.list;
    control.spellcheck = false;
    control.maxLength = 20000;
  } else {
    control = element("input");
    Object.assign(control, {type:"number", step:"any"}, options);
  }
  control.name = name;
  control.required = true;
  control.value = initial;
  label.append(control);
  byId("fields").append(label);
}
function hint(text) { byId("fields").append(element("p", text, "hint")); }
function numbers(name, title, value, multi = false) {
  field(name, title, value, {list:multi ? "matrix" : "vector"});
}
function countsFields(m, n, minN = 1) {
  field("successes", "Số lần thành công (m)", m, {min:0, step:1});
  field("n", "Số lần thử (n)", n, {min:minN, step:1});
}
function setupFields() {
  if (tab === "statistics") {
    if (mode === "grouped") {
      numbers("values", "Ranh giới khoảng (triệu đồng)", "0 5 10 15 20 25");
      numbers("counts", "Số người trong mỗi khoảng", "25 80 140 90 30");
    } else if (mode === "frequency") {
      numbers("values", "Giá trị quan sát", "1 2 3 4");
      numbers("counts", "Tần số tương ứng", "2 5 4 1");
    } else if (mode === "vector") {
      numbers("values", "Mỗi hàng là một quan sát", matrix, true);
    } else numbers("values", "Giá trị quan sát", sample);
    field("ddof", "Mẫu số của phương sai", "1",
      {choices:{"0":"n · không hiệu chỉnh", "1":"n − 1 · hiệu chỉnh"}});
  } else if (tab === "intervals") {
    if (mode === "wilson") countsFields(40, 100);
    else numbers("values", "Giá trị quan sát", sample);
    if (mode === "known") field("sigma", "Độ lệch chuẩn tổng thể (σ)", 2);
    field("confidence", "Mức tin cậy (%)", 95);
    field("side", "Loại khoảng", "two-sided", {choices:sides});
  } else if (tab === "regression") {
    numbers("x", "Biến giải thích (x)", "-2 -1 0 1 2");
    numbers("y", "Giá trị quan sát (y)", "-2.8 -1.1 1.2 2.9 5.1");
    field("degree", "Bậc đa thức", 1, {min:1, max:5, step:1});
    field("sigma2", "Phương sai nhiễu (σ²)", 1);
    field("tau2", "Phương sai tiên nghiệm (τ²)", 2);
  } else if (tab === "mle") {
    const examples = {normal:sample, multivariate:matrix, binomial:"3 5 4 2 3",
      categorical:"0 1 1 2 2 2", poisson:"2 4 1 3 2", exponential:"0.5 2 1.5 3 1"};
    numbers("values", mode === "multivariate" ? "Mỗi hàng là một quan sát" : "Giá trị quan sát",
      examples[mode], mode === "multivariate");
    if (mode === "categorical") field("categories", "Số nhóm (nhãn bắt đầu từ 0)", 4, {min:1,max:100,step:1});
    if (mode === "binomial") field("trials", "Số phép thử trong mỗi quan sát", 5, {min:1,step:1});
  } else if (tab === "map") {
    countsFields(6, 10, 0);
    field("alpha", "Tham số tiên nghiệm α", 4);
    field("beta", "Tham số tiên nghiệm β", 4);
  } else {
    if (mode === "coverage") field("side", "Loại khoảng", "two-sided", {choices:sides});
    hint("Số liệu lấy từ kết quả mô phỏng đã lưu trong Chương 6.");
  }
  if (form.querySelector("textarea")) hint("Cách nhau bằng khoảng trắng hoặc dấu phẩy. Dùng dấu chấm cho phần thập phân.");
}
function remember() {
  if (tab) drafts.set(tab + "/" + mode, Object.fromEntries(new FormData(form)));
}
function selectTopic(next, nextMode, reset = false) {
  remember();
  tab = next;
  const [inputTitle, resultTitle, choices] = topics[tab];
  mode = nextMode ?? modes.get(tab) ?? Object.keys(choices || {})[0] ?? "";
  modes.set(tab, mode);
  byId("inputTitle").textContent = inputTitle;
  byId("resultTitle").textContent = resultTitle;
  for (const button of byId("tabs").children) {
    if (button.dataset.tab === tab) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }
  byId("fields").replaceChildren();
  if (choices) field("mode", {statistics:"Dạng dữ liệu",intervals:"Đại lượng",mle:"Phân phối",
    experiments:"Thí nghiệm"}[tab], mode, {choices});
  setupFields();
  const key = tab + "/" + mode;
  if (reset) drafts.delete(key);
  for (const [name, value] of Object.entries(drafts.get(key) || {})) {
    if (name !== "mode" && form.elements[name]) form.elements[name].value = value;
  }
  byId("submit").textContent = tab === "experiments" ? "Xem kết quả" : "Tính kết quả";
  run();
}
function parseRow(text) {
  const tokens = text.trim().split(/[\s,;]+/);
  const values = tokens.map(Number);
  if (!text.trim() || tokens.includes("") || !values.every(Number.isFinite))
    throw new Error("Mỗi giá trị phải là một số hữu hạn. Ví dụ: 1.5 2 3.");
  return values;
}
function payload() {
  const data = {};
  for (const input of form.querySelectorAll("[name]")) {
    if (input.dataset.list === "matrix") {
      const rows = input.value.trim().split(/\r?\n/).map(parseRow);
      if (rows.some(row => row.length !== rows[0].length)) throw new Error("Các hàng phải có cùng số cột.");
      if (rows[0].length > 40) throw new Error("Nhập tối đa 40 biến cho mỗi quan sát.");
      data[input.name] = rows;
    } else if (input.dataset.list) data[input.name] = parseRow(input.value);
    else if (input.type === "number" || input.name === "ddof") data[input.name] = Number(input.value);
    else data[input.name] = input.value;
  }
  return data;
}
function heading(text) { output.append(element("h3", text)); }
function note(text, formula = false) { output.append(element("p", text, formula ? "math" : "note")); }
function metrics(entries) {
  const group = element("div", undefined, "metrics");
  for (const [label, value] of entries) {
    const card = element("div", undefined, "metric");
    card.append(element("span", label), element("strong", fmt(value)));
    group.append(card);
  }
  output.append(group);
}
function table(headers, rows) {
  const wrap = element("div", undefined, "tablewrap"), t = element("table");
  const head = t.createTHead().insertRow();
  for (const title of headers) head.append(element("th", title));
  const body = t.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) row.insertCell().textContent = fmt(value);
  }
  wrap.append(t);
  output.append(wrap);
}
function bars(labels, values, format = fmt) {
  const group = element("div", undefined, "bars");
  const max = Math.max(...values) || 1;
  for (let i = 0; i < Math.min(labels.length, 20); i++) {
    const row = element("div", undefined, "barrow"), track = element("div", undefined, "track");
    const fill = element("span", undefined, "fill");
    fill.style.width = (100 * values[i] / max) + "%";
    track.append(fill);
    row.append(element("span", fmt(labels[i])), track, element("span", format(values[i]), "count"));
    group.append(row);
  }
  output.append(group);
  if (labels.length > 20) note("Biểu đồ hiển thị 20 giá trị đầu tiên.");
}
function vectorResults(r) {
  const vars = r.mean.map((_, i) => "x" + (i + 1));
  heading("Vector trung bình");
  table(vars, [r.mean]);
  heading("Ma trận hiệp phương sai");
  table(["Biến", ...vars], r.covariance.map((row, i) => [vars[i], ...row]));
}
function showStatistics(r, d) {
  if (mode === "vector") {
    metrics([["Số quan sát", r.n], ["Số biến", r.mean.length]]);
    vectorResults(r);
    return;
  }
  metrics([["Cỡ mẫu · n", r.n], ["Trung bình · x̄", r.mean], ["Phương sai · s²", r.variance], ["Độ lệch chuẩn · s", r.std]]);
  heading(mode === "grouped" ? "Số người theo khoảng thu nhập" : "Tần số quan sát");
  bars(r.labels, r.counts);
  heading("Bảng phân bố");
  table([mode === "grouped" ? "Khoảng (triệu đồng)" : "Giá trị", "Tần số", "Tần suất"],
    r.labels.map((v, i) => [v, r.counts[i], percentage(r.counts[i] / r.n)]));
  note((mode === "grouped" ? "Lấy trung điểm mỗi khoảng để xấp xỉ các giá trị trong nhóm. " : "") +
    "Phương sai bằng tổng bình phương độ lệch có trọng số chia cho " + (d.ddof ? "n − 1." : "n."), true);
}
function showIntervals(r, d) {
  metrics([["Ước lượng điểm", r.estimate], ["Cận dưới", r.bounds[0] ?? "−∞"], ["Cận trên", r.bounds[1] ?? "+∞"]]);
  heading(intervalNames[mode] + " · " + fmt(d.confidence) + "%");
  note({student:"Dùng phân phối Student t với n − 1 bậc tự do vì chưa biết σ.",
    known:"Dùng phân vị chuẩn với sai số chuẩn σ/√n.",variance:"Dùng phân vị χ² với n − 1 bậc tự do.",
    wilson:"Khoảng Wilson ước lượng xác suất thành công từ các phép thử Bernoulli độc lập."}[mode], true);
  if (mode !== "wilson") note("Giả định các quan sát độc lập và cùng phân phối chuẩn.");
}
function showMLE(r) {
  if (mode === "multivariate") {
    vectorResults(r);
    note(r.singular ? "Hiệp phương sai suy biến. Không tồn tại cực đại hữu hạn trên miền ma trận xác định dương." :
      "Hiệp phương sai MLE dùng mẫu số n.", true);
  } else if (mode === "categorical") {
    heading("Xác suất theo nhóm");
    bars(r.probabilities.map((_, i) => i), r.probabilities, percentage);
    table(["Nhóm", "Xác suất"], r.probabilities.map((p, i) => [i, p]));
  } else if (mode === "normal") {
    metrics([["Trung bình μ̂", r.mean], ["Phương sai σ̂²", r.variance]]);
    note(r.variance === 0 ? "Mẫu hằng cho phương sai bằng 0. Đây là giới hạn suy biến của mô hình chuẩn." :
      "μ̂ = x̄ và σ̂² = Σ(xᵢ − x̄)² / n.", true);
  } else {
    metrics([[mode === "binomial" ? "Xác suất p̂" : "Tham số tốc độ λ̂", r.p ?? r.rate]]);
    note({poisson:"λ̂ = x̄", exponential:"λ̂ = 1 / x̄", binomial:"p̂ = tổng số thành công / tổng số phép thử"}[mode], true);
  }
}
function showMAP(r) {
  metrics([["MLE", r.mle ?? "Chưa có mẫu"], ["MAP", r.uniform ? "[0, 1]" : r.modes.map(fmt).join(" và ")],
    ["Hậu nghiệm", "Beta(" + fmt(r.a) + " ; " + fmt(r.b) + ")"]]);
  note("Sau m lần thành công trong n phép thử, hai tham số hậu nghiệm là α + m và β + n − m.", true);
  if (r.uniform) note("Hậu nghiệm đều. Mọi giá trị trong [0, 1] đều là mode.");
  else if (r.modes.length === 2) note("Hậu nghiệm có hai mode ở hai đầu 0 và 1.");
}

function regressionPlot(r) {
  const canvas = element("canvas");
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "Các quan sát và hai đường hồi quy theo trục x, y. Hệ số nằm trong bảng bên dưới.");
  output.append(canvas);
  const width = Math.max(240, canvas.clientWidth), height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const left = 55, right = width - 22, top = 18, bottom = height - 34;
  const xMin = r.grid[0], xMax = r.grid.at(-1);
  const allY = [...r.y, ...r.map_curve, ...r.ols_curve];
  const low = Math.min(...allY), high = Math.max(...allY);
  const padding = (high - low || Math.abs(low) || 1) * .1;
  const yMin = low - padding, yMax = high + padding;
  const px = x => left + (right - left) * (x - xMin) / (xMax - xMin);
  const py = y => bottom - (bottom - top) * (y - yMin) / (yMax - yMin);
  ctx.font = "11px system-ui";
  ctx.fillStyle = "#a7b8ce";
  for (let i = 0; i <= 4; i++) {
    const y = yMin + (yMax - yMin) * i / 4;
    const x = xMin + (xMax - xMin) * i / 4;
    ctx.strokeStyle = "#2b3b50";
    ctx.beginPath(); ctx.moveTo(left, py(y)); ctx.lineTo(right, py(y)); ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(fmt(Number(y.toPrecision(3))), left - 6, py(y) + 4, left - 9);
    ctx.textAlign = "center";
    ctx.fillText(fmt(Number(x.toPrecision(3))), px(x), bottom + 18);
  }
  ctx.fillText("x", right + 12, bottom + 18);
  ctx.fillText("y", left - 5, top - 6);
  for (const [curve, color] of [[r.ols_curve,"#74d9f6"], [r.map_curve,"#f3bd72"]]) {
    ctx.beginPath();
    r.grid.forEach((x, i) => i ? ctx.lineTo(px(x), py(curve[i])) : ctx.moveTo(px(x), py(curve[i])));
    ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke();
  }
  ctx.fillStyle = "#eef5fc";
  r.x.forEach((x, i) => {ctx.beginPath(); ctx.arc(px(x), py(r.y[i]), 3.5, 0, 2*Math.PI); ctx.fill();});
}
function showRegression(r) {
  metrics([["Số quan sát", r.x.length], ["MSE mẫu · OLS", r.ols_mse], ["MSE mẫu · MAP", r.map_mse]]);
  heading("Đường hồi quy");
  const legend = element("div", undefined, "legend");
  for (const [label,color] of [["Quan sát","#eef5fc"], ["OLS / MLE","#74d9f6"], ["MAP","#f3bd72"]]) {
    const key = element("span", label);
    key.style.setProperty("--key", color);
    legend.append(key);
  }
  output.append(legend);
  regressionPlot(r);
  heading("Hệ số đa thức");
  table(["Hệ số", "OLS / MLE", "MAP"], r.ols.map((v, i) => [i ? "x^" + i : "Hệ số chặn", v, r.ridge[i]]));
  note("Với nhiễu Gaussian, nghiệm MLE trùng với OLS. MAP dùng tiên nghiệm chuẩn tâm 0 và phạt mọi hệ số, kể cả hệ số chặn.", true);
}
function showExperiments(r, d) {
  const exp = r.coverage_experiment;
  if (mode === "coverage") {
    const rows = Object.entries(exp.coverage).filter(([key]) => key.endsWith("/" + d.side));
    const names = {mean_known:"Trung bình (biết σ)", mean_student:"Trung bình (Student)",
      variance:"Phương sai", proportion_wilson:"Tỷ lệ (Wilson)"};
    metrics([["Mức danh định", percentage(rows[0][1].target)],
      ["Số lần lặp / phương pháp", rows[0][1].repetitions], ["Seed", String(exp.seed)]]);
    heading("Độ phủ thực nghiệm · " + sides[d.side].toLowerCase());
    table(["Phương pháp", "Số khoảng chứa giá trị thật", "Độ phủ"], rows.map(([key, row]) =>
      [names[key.split("/")[0]], row.contained, percentage(row.coverage)]));
    note("Độ phủ là tỷ lệ khoảng chứa giá trị tham số thật trong các lần lấy mẫu.");
  } else if (mode === "bias") {
    heading("Phương sai mẫu · tổng thể có σ² = 4, n = 25");
    table(["Mẫu số", "Trung bình mô phỏng", "Kỳ vọng lý thuyết"],
      [["n", exp.bias.var0_mean, exp.bias.var0_expected], ["n − 1", exp.bias.var1_mean, exp.bias.var1_expected]]);
  } else if (mode === "rmse") {
    const data = r.estimation.mean_rmse;
    heading("Sai số của trung bình mẫu theo cỡ mẫu");
    table(["n", "RMSE mô phỏng", "Lý thuyết 3/√n"], data.n.map((n,i) => [n, data.rmse[i], data.theory[i]]));
  } else {
    const data = r.estimation.prior;
    heading("MLE và MAP với tiên nghiệm Beta(4, 4)");
    table(["n", "MLE", "MAP"], data.n.map((n,i) => [n, data.mle, data.map[i]]));
  }
}
const render = {statistics:showStatistics, intervals:showIntervals, regression:showRegression,
  mle:showMLE, map:showMAP, experiments:showExperiments};
async function run() {
  const number = ++requestNumber;
  output.replaceChildren();
  statusLine.className = "status";
  statusLine.textContent = "Đang tính…";
  try {
    if (location.protocol === "file:") throw new Error("Mở trang bằng máy chủ Chương 6 theo hướng dẫn trong README.");
    const data = payload();
    let result;
    if (tab === "experiments") {
      if (!evidence) {
        const response = await fetch("results.json");
        if (!response.ok) throw new Error("Không đọc được kết quả mô phỏng đã lưu.");
        evidence = await response.json();
      }
      result = evidence;
    } else {
      const response = await fetch("api/" + tab, {method:"POST",
        headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
      result = await response.json();
      if (!response.ok) throw new Error(result.error || "Không tính được kết quả.");
    }
    if (number !== requestNumber) return;
    statusLine.textContent = "";
    render[tab](result, data);
  } catch (error) {
    if (number !== requestNumber) return;
    output.replaceChildren();
    statusLine.className = "status error";
    statusLine.textContent = "Không thể hiển thị kết quả. " + error.message;
  }
}
byId("tabs").addEventListener("click", event => {
  if (event.target.dataset.tab) selectTopic(event.target.dataset.tab);
});
form.addEventListener("change", event => {
  if (event.target.name === "mode") selectTopic(tab, event.target.value);
  else if (tab === "experiments") run();
});
form.addEventListener("input", event => {
  if (event.target.name === "mode" || tab === "experiments") return;
  requestNumber++;
  output.replaceChildren();
  statusLine.className = "status";
  statusLine.textContent = "Nhấn “Tính kết quả” để cập nhật theo dữ liệu mới.";
});
form.addEventListener("submit", event => {event.preventDefault(); run();});
byId("reset").addEventListener("click", () => selectTopic(tab, mode, true));
selectTopic("statistics");
