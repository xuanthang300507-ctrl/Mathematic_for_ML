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
const lessons = {
  statistics: {
    grouped: ["Bảng khoảng cho biết gì về thu nhập trung bình?",
      "Dùng trung điểm làm đại diện cho mỗi khoảng. Chỉ có số người mỗi nhóm nên không biết người trong cùng nhóm chênh lệch đến mức nào."],
    sample: ["Mẫu tập trung ở đâu và phân tán đến mức nào?",
      "Chọn chia cho n để mô tả mẫu đang có. Chọn n − 1 nếu dùng mẫu ngẫu nhiên độc lập để ước lượng phương sai tổng thể."],
    frequency: ["Nếu một giá trị xuất hiện nhiều lần, nó ảnh hưởng thế nào đến trung bình?",
      "Tần số là số lần lặp của đúng giá trị đó. Phương sai có thể chia cho n hoặc n − 1; cả hai đều lấy độ lệch quanh cùng một trung bình."],
    vector: ["Hai biến trong mẫu có xu hướng tăng cùng nhau không?",
      "Mỗi hàng là một quan sát và mỗi cột là cùng một biến xuyên suốt các hàng. Dấu của hiệp phương sai thể hiện hướng biến thiên tuyến tính."],
  },
  intervals: {
    student: ["Chưa biết độ lệch chuẩn tổng thể, ước lượng trung bình trong khoảng nào?",
      "Công thức Student t cho độ phủ danh định dưới mô hình lấy mẫu độc lập từ tổng thể chuẩn có phương sai dương."],
    known: ["Nếu biết trước độ lệch chuẩn tổng thể, khoảng cho trung bình thay đổi thế nào?",
      "σ là độ lệch chuẩn đã biết của tổng thể, không phải s tính từ mẫu. Công thức dùng mẫu độc lập từ tổng thể chuẩn."],
    variance: ["Mẫu cho biết gì về phương sai của tổng thể?",
      "Khoảng χ² dựa trên mẫu độc lập từ tổng thể chuẩn có phương sai dương. Nếu dữ liệu gốc lệch chuẩn mạnh, độ phủ có thể thay đổi."],
    wilson: ["Từ số lần thành công, tỷ lệ thật có thể nằm trong khoảng nào?",
      "Các phép thử Bernoulli độc lập và cùng xác suất thành công. Wilson cho độ phủ xấp xỉ, kể cả khi số thành công bằng 0 hoặc bằng n."],
  },
  regression: {
    "": ["Dữ liệu có đủ để khớp một đường OLS và so sánh với MAP không?",
      "OLS tối thiểu hóa sai số trên mẫu. Với nhiễu Gaussian độc lập, OLS cũng là MLE của hệ số. MAP ở đây dùng tiên nghiệm Gaussian tâm 0 cho mọi hệ số."],
  },
  mle: {
    normal: ["Trung bình và phương sai nào làm mẫu dễ xảy ra nhất theo mô hình chuẩn?",
      "Các giá trị là quan sát độc lập từ cùng một phân phối chuẩn. Hàm hợp lý chuẩn thông thường yêu cầu phương sai dương."],
    multivariate: ["Các quan sát có đủ biến thiên để khớp một phân phối chuẩn nhiều chiều?",
      "Mỗi hàng độc lập, cùng số chiều. Hiệp phương sai của mô hình chuẩn nhiều chiều đầy đủ phải xác định dương."],
    poisson: ["Có thể dùng mẫu số đếm để ước lượng số sự kiện trung bình không?",
      "Các số đếm đến từ các khoảng quan sát tương đương và được mô hình hóa độc lập với cùng tốc độ."],
    exponential: ["Dữ liệu thời gian chờ cho tốc độ sự kiện nào?",
      "Các thời gian chờ là quan sát độc lập với cùng một tốc độ không đổi trong mô hình mũ."],
    binomial: ["Từ nhiều nhóm phép thử, xác suất thành công chung là bao nhiêu?",
      "Các nhóm có cùng số phép thử và cùng xác suất thành công. Các lần thử độc lập."],
    categorical: ["Từ các nhãn đã quan sát, mỗi nhóm có xác suất bao nhiêu?",
      "Mỗi quan sát độc lập và thuộc đúng một nhóm. Các nhóm có cùng bộ xác suất qua mọi quan sát."],
  },
  map: {
    "": ["Tiên nghiệm Beta làm ước lượng xác suất khác MLE thế nào?",
      "Các lần thử Bernoulli độc lập, cùng xác suất p. Tiên nghiệm Beta biểu diễn niềm tin về p trước khi xem dữ liệu."],
  },
  experiments: {
    coverage: ["Khoảng tin cậy 95% có chứa tham số thật trong khoảng 95% lần lấy mẫu không?",
      "Mỗi hàng tổng hợp 10.000 lần sinh mẫu theo kịch bản trong báo cáo. Các tỷ lệ là kết quả của mô phỏng đã lưu."],
    bias: ["Chia cho n hay n − 1 làm phương sai mẫu gần phương sai thật hơn về trung bình?",
      "Các mẫu được sinh từ tổng thể có phương sai 4, cỡ mẫu 25. So sánh trung bình qua nhiều mẫu với kỳ vọng lý thuyết."],
    rmse: ["Tăng cỡ mẫu có làm ước lượng trung bình ổn định hơn không?",
      "Mô phỏng dùng tổng thể có độ lệch chuẩn 3. Sai số chuẩn lý thuyết của trung bình là 3/√n."],
    prior: ["Khi có thêm dữ liệu, ảnh hưởng của tiên nghiệm lên MAP thay đổi thế nào?",
      "Tỷ lệ thành công được giữ cố định và dùng cùng tiên nghiệm Beta(4, 4) để riêng cỡ mẫu thay đổi."],
  },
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
  control.id = "field-" + name;
  label.htmlFor = control.id;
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
  if (form.querySelector("textarea")) {
    const rows = form.querySelector("[data-list='matrix']");
    hint((rows ? "Mỗi quan sát một dòng. " : "") +
      "Cách các số bằng khoảng trắng hoặc dấu phẩy, dùng dấu chấm cho phần thập phân.");
  }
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
  const [question, assumption] = lessons[tab][mode];
  byId("question").textContent = question;
  byId("assumption-label").textContent = tab === "experiments" ? "Thiết lập mô phỏng" : "Giả định và cách tính";
  byId("assumption").textContent = assumption;
  lessonFormulas.show(byId("method-formula"), ["6", tab, mode].filter(Boolean).join("/"));
  byId("inputTitle").textContent = inputTitle;
  byId("resultTitle").textContent = resultTitle;
  for (const button of byId("tabs").children) {
    button.setAttribute("aria-pressed", String(button.dataset.tab === tab));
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
  byId("reset").hidden = tab === "experiments";
  byId("conditions").hidden = tab === "experiments";
  run();
}
function parseRow(text) {
  const tokens = text.trim().split(/[\s,;]+/);
  const values = tokens.map(Number);
  const numeric = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
  if (!tokens.every(token => numeric.test(token)) || !values.every(Number.isFinite))
    throw new Error("Nhập các số hữu hạn, ví dụ 1.5 2 3.");
  return values;
}
function payload() {
  const data = {};
  for (const input of form.querySelectorAll("[name]")) {
    try {
      if (input.dataset.list === "matrix") {
        const rows = input.value.trim().split(/\r?\n/).map(parseRow);
        if (rows.some(row => row.length !== rows[0].length)) throw new Error("Các hàng phải có cùng số cột.");
        if (rows[0].length > 40) throw new Error("Nhập tối đa 40 biến cho mỗi quan sát.");
        data[input.name] = rows;
      } else if (input.dataset.list) data[input.name] = parseRow(input.value);
      else if (input.type === "number") {
        if (!Number.isFinite(input.valueAsNumber)) throw new Error("Nhập một số hữu hạn.");
        data[input.name] = input.valueAsNumber;
      } else if (input.name === "ddof") data.ddof = Number(input.value);
      else data[input.name] = input.value;
    } catch (error) {
      const label = input.labels[0].textContent;
      throw new Error(label + " — " + error.message);
    }
  }
  return data;
}
function checksFor(currentTab, currentMode, d) {
  const checks = [];
  const add = (ok, condition) => checks.push({ok, condition});
  const integerCount = n => Number.isSafeInteger(n) && n >= 0;
  const bernoulli = minTrials => {
    add(integerCount(d.n) && d.n >= minTrials,
      minTrials ? "Số lần thử n là số nguyên dương." : "Số lần thử n là số nguyên không âm.");
    add(integerCount(d.successes) && d.successes <= d.n, "Số lần thành công m là số nguyên và 0 ≤ m ≤ n.");
  };
  if (currentTab === "statistics") {
    let n = d.values.length;
    if (d.counts) {
      add(d.counts.every(integerCount), "Tần số là các số nguyên không âm.");
      if (currentMode === "grouped") {
        add(d.values.length === d.counts.length + 1, "Có k + 1 ranh giới cho k tần số.");
        add(d.values.every((v, i) => i === 0 || v > d.values[i - 1]), "Các ranh giới khoảng tăng nghiêm ngặt.");
      } else {
        add(d.values.length === d.counts.length, "Mỗi giá trị có một tần số tương ứng.");
      }
      n = d.counts.reduce((sum, count) => sum + count, 0);
    }
    add(Number.isSafeInteger(n) && n > d.ddof,
      d.ddof ? "Có ít nhất 2 quan sát để chia cho n − 1." : "Có ít nhất 1 quan sát để chia cho n.");
  } else if (currentTab === "intervals") {
    add(d.confidence > 0 && d.confidence < 100, "Mức tin cậy lớn hơn 0% và nhỏ hơn 100%.");
    if (currentMode === "wilson") bernoulli(1);
    else if (currentMode === "known") add(d.sigma > 0, "Độ lệch chuẩn tổng thể σ lớn hơn 0.");
    else add(d.values.length >= 2, "Có ít nhất 2 quan sát để tính phương sai mẫu.");
  } else if (currentTab === "regression") {
    add(d.x.length === d.y.length, "Mỗi giá trị x có một giá trị y tương ứng.");
    add(Number.isInteger(d.degree) && d.degree >= 1 && d.degree <= 5, "Bậc đa thức là số nguyên từ 1 đến 5.");
    add(new Set(d.x).size >= d.degree + 1, "Có ít nhất bậc + 1 giá trị x khác nhau để xác định các hệ số.");
    add(d.sigma2 > 0 && d.tau2 > 0, "Phương sai nhiễu σ² và phương sai tiên nghiệm τ² đều lớn hơn 0.");
  } else if (currentTab === "mle") {
    if (currentMode === "poisson") add(d.values.every(integerCount), "Mỗi số đếm là số nguyên không âm.");
    else if (currentMode === "exponential") {
      add(d.values.every(v => v >= 0), "Thời gian chờ không âm.");
      add(d.values.some(v => v > 0), "Có ít nhất một thời gian chờ dương để ước lượng tốc độ hữu hạn.");
    } else if (currentMode === "binomial") {
      add(integerCount(d.trials) && d.trials > 0, "Số phép thử mỗi nhóm là số nguyên dương.");
      add(d.values.every(v => integerCount(v) && v <= d.trials), "Số lần thành công mỗi nhóm là số nguyên từ 0 đến số phép thử.");
    } else if (currentMode === "categorical") {
      add(Number.isInteger(d.categories) && d.categories >= 1 && d.categories <= 100, "Có từ 1 đến 100 nhóm.");
      add(d.values.every(v => integerCount(v) && v < d.categories), "Mỗi nhãn là số nguyên từ 0 đến số nhóm trừ 1.");
    } else if (currentMode === "multivariate") {
      add(d.values.length > 0, "Có ít nhất một quan sát và các hàng có cùng số cột.");
    } else add(d.values.length > 0, "Có ít nhất một quan sát hữu hạn.");
  } else if (currentTab === "map") {
    bernoulli(0);
    add(d.alpha > 0 && d.beta > 0, "Hai tham số tiên nghiệm α và β đều lớn hơn 0.");
  }
  return checks;
}
function showChecks(checks) {
  const list = byId("checks");
  list.replaceChildren();
  for (const {ok, condition} of checks) {
    const item = element("li", undefined, ok ? "passes" : "need-fix");
    item.append(element("span", ok ? "Đạt" : "Cần sửa", "check-mark"), element("span", condition));
    list.append(item);
  }
}
function readInputs() {
  let data;
  try {
    data = payload();
  } catch (error) {
    showChecks([{ok: false, condition: error.message}]);
    return {error: error.message};
  }
  const checks = checksFor(tab, mode, data);
  showChecks(checks);
  return {data, error: checks.find(item => !item.ok)?.condition};
}
function heading(text) { output.append(element("h3", text)); }
function note(text, formula = false) { output.append(element("p", text, formula ? "math" : "note")); }
function reading(text) {
  const card = element("p", undefined, "reading");
  card.append(element("strong", "Cách đọc kết quả"), element("span", text));
  output.append(card);
}
function displayed(value) {
  if (typeof value !== "number") return mathView.notationNode(value);
  return mathView.numberNode(value, number => {
    const magnitude = Math.abs(number);
    return magnitude && (magnitude < 1e-5 || magnitude >= 1e8) ? number.toExponential(4) : fmt(number);
  }, false);
}
function metrics(entries) {
  const group = element("div", undefined, "metrics");
  for (const [label, value] of entries) {
    const card = element("div", undefined, "metric");
    const metric = element("strong");
    metric.append(displayed(value));
    card.append(element("span", label), metric);
    group.append(card);
  }
  output.append(group);
}
function table(headers, rows) {
  const wrap = element("div", undefined, "tablewrap"), t = element("table");
  const head = t.createTHead().insertRow();
  for (const title of headers) {
    const header = element("th");
    header.append(displayed(title));
    header.scope = "col";
    head.append(header);
  }
  const body = t.createTBody();
  for (const values of rows) {
    const row = body.insertRow();
    for (const value of values) row.insertCell().append(displayed(value));
  }
  wrap.append(t);
  output.append(wrap);
}
function bars(labels, values, format = fmt, scale, reference) {
  const group = element("div", undefined, "bars");
  const max = scale ?? (Math.max(...values) || 1);
  for (let i = 0; i < Math.min(labels.length, 20); i++) {
    const row = element("div", undefined, "barrow"), track = element("div", undefined, "track");
    const fill = element("span", undefined, "fill");
    fill.style.width = (100 * values[i] / max) + "%";
    track.append(fill);
    if (reference !== undefined) {
      const marker = element("span", undefined, "bar-reference");
      marker.style.left = (100 * reference / max) + "%";
      marker.setAttribute("aria-hidden", "true");
      track.append(marker);
    }
    row.append(element("span", fmt(labels[i])), track, element("span", format(values[i]), "count"));
    group.append(row);
  }
  output.append(group);
  if (labels.length > 20) note("Biểu đồ hiển thị 20 giá trị đầu tiên.");
}

function addPlot(parent, description, draw) {
  const canvas = element("canvas");
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", description);
  parent.append(canvas);
  draw(canvas);
  if (typeof ResizeObserver !== "undefined") {
    const resize = new ResizeObserver(() => {
      if (canvas.isConnected) draw(canvas);
      else resize.disconnect();
    });
    resize.observe(canvas);
  }
}

function plotContext(canvas) {
  const width = canvas.clientWidth, height = canvas.clientHeight;
  if (!width || !height) return null;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const ctx = canvas.getContext("2d");
  if (!ctx) return null;
  ctx.scale(ratio, ratio);
  return { ctx, width, height };
}

const pieColors = ["#006b5d", "#568243", "#9b5c25", "#59739f", "#9a5275", "#8b6f2e", "#687d78", "#494a70"];

function pieSlices(labels, weights) {
  const entries = labels.map((label, i) => ({label, weight: weights[i]}))
    .filter(({ weight }) => weight > 0);
  const total = entries.reduce((sum, part) => sum + part.weight, 0);
  if (entries.length > pieColors.length) {
    entries.sort((first, second) => second.weight - first.weight);
    const rest = entries.splice(pieColors.length - 1);
    entries.push({
      label: "Nhóm còn lại (" + rest.length + ")",
      weight: rest.reduce((sum, part) => sum + part.weight, 0),
    });
  }
  return entries.map(({label, weight}, i) => ({label, fraction: weight / total, color: pieColors[i]}));
}

function drawPie(canvas, slices) {
  const plot = plotContext(canvas);
  if (!plot) return;
  const {ctx, width, height} = plot;
  const circle = 2 * Math.PI;
  const radius = Math.min(width, height) / 2 - 5;
  if (radius <= 0) return;
  let angle = -Math.PI / 2;
  slices.forEach(({fraction, color}, i) => {
    const end = i === slices.length - 1 ? -Math.PI / 2 + circle : angle + fraction * circle;
    ctx.beginPath();
    if (slices.length > 1) ctx.moveTo(width / 2, height / 2);
    ctx.arc(width / 2, height / 2, radius, angle, end);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    angle = end;
  });
}

function showPie(labels, weights) {
  const slices = pieSlices(labels, weights);
  if (!slices.length) return;
  const figure = element("figure");
  const layout = element("div", undefined, "pie-layout");
  const legend = element("ul", undefined, "pie-keys");
  figure.append(layout);
  output.append(figure);
  addPlot(layout, "Biểu đồ tròn tỷ trọng theo nhóm. Các tỷ trọng được ghi trong chú giải kế bên.",
    canvas => drawPie(canvas, slices));
  for (const {label, fraction, color} of slices) {
    const item = element("li");
    item.style.setProperty("--key", color);
    item.append(element("span", fmt(label)), element("strong", percentage(fraction)));
    legend.append(item);
  }
  layout.append(legend);
  figure.append(element("figcaption",
    "Diện tích mỗi lát tỷ lệ với tần suất. Bảng bên dưới giữ đầy đủ các nhóm."));
}

function intervalAxis(result, method) {
  if (method === "wilson") return {min: 0, max: 1, unit: 1};
  const present = [result.estimate, ...result.bounds].filter(Number.isFinite);
  const unit = Math.max(...present.map(Math.abs)) || 1;
  const low = Math.min(...present) / unit, high = Math.max(...present) / unit;
  const padding = Math.max((high - low) * .2, low === high ? .2 : .01);
  return {
    min: method === "variance" ? Math.max(0, low - padding) : low - padding,
    max: high + padding,
    unit,
  };
}

function pointMark(ctx, x, y, color, hollow = false) {
  ctx.beginPath();
  ctx.arc(x, y, 5, 0, 2 * Math.PI);
  ctx.fillStyle = hollow ? "#f8fbfa" : color;
  ctx.strokeStyle = color;
  ctx.lineWidth = 2;
  ctx.fill();
  ctx.stroke();
}

function chartValue(value, method) {
  if (method === "wilson") return percentage(value);
  const magnitude = Math.abs(value);
  if (magnitude && (magnitude < 1e-4 || magnitude >= 1e6)) {
    const [base, exponent] = value.toExponential(2).split("e");
    const power = [...String(Number(exponent))].map(char =>
      char === "-" ? "⁻" : "⁰¹²³⁴⁵⁶⁷⁸⁹"[Number(char)]).join("");
    return base.replace(".", ",").replace("-", "−") + " × 10" + power;
  }
  return fmt(value);
}

function drawInterval(canvas, result, method, side) {
  const plot = plotContext(canvas);
  if (!plot) return;
  const {ctx, width, height} = plot;
  const {min, max, unit} = intervalAxis(result, method);
  const left = Math.min(52, width * .16), right = width - left;
  const xAt = value => left + (right - left) * (value - min) / (max - min);
  const [lower, upper] = result.bounds;
  const bandY = height * .42, axisY = height * .69;
  const intervalColor = "#087563", estimateColor = "#9c450f";
  const startX = lower === null ? left : xAt(lower / unit);
  const endX = upper === null ? right : xAt(upper / unit);

  ctx.lineWidth = 1;
  ctx.strokeStyle = "#728780";
  ctx.beginPath();
  ctx.moveTo(left, axisY);
  ctx.lineTo(right, axisY);
  ctx.stroke();
  ctx.font = "11px system-ui";
  ctx.textAlign = "center";
  ctx.fillStyle = "#455d56";
  const ticks = width < 380 ? 2 : 4;
  for (let i = 0; i <= ticks; i++) {
    const value = min + (max - min) * i / ticks, x = xAt(value);
    ctx.beginPath();
    ctx.moveTo(x, axisY - 3);
    ctx.lineTo(x, axisY + 4);
    ctx.stroke();
    const raw = value * unit;
    if (Number.isFinite(raw)) {
      const labelWidth = i === 0 || i === ticks ? 2 * left - 4 : (right - left) / ticks - 4;
      ctx.fillText(chartValue(raw, method), x, axisY + 17, labelWidth);
    }
  }

  ctx.strokeStyle = intervalColor;
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(startX, bandY);
  ctx.lineTo(endX, bandY);
  ctx.stroke();
  for (const [value, x, direction, domainEnd] of [
    [lower, startX, -1, side === "upper" && (method === "wilson" || method === "variance")],
    [upper, endX, 1, side === "lower" && method === "wilson"],
  ]) {
    if (value === null) {
      ctx.fillStyle = intervalColor;
      ctx.beginPath();
      ctx.moveTo(x + direction * 8, bandY);
      ctx.lineTo(x - direction * 5, bandY - 7);
      ctx.lineTo(x - direction * 5, bandY + 7);
      ctx.closePath();
      ctx.fill();
    } else pointMark(ctx, x, bandY, intervalColor, domainEnd);
  }
  const estimateX = xAt(result.estimate / unit);
  ctx.strokeStyle = estimateColor;
  ctx.lineWidth = 1;
  ctx.beginPath();
  ctx.moveTo(estimateX, bandY - 17);
  ctx.lineTo(estimateX, bandY - 6);
  ctx.stroke();
  ctx.fillStyle = estimateColor;
  ctx.beginPath();
  ctx.moveTo(estimateX, bandY - 23);
  ctx.lineTo(estimateX + 6, bandY - 17);
  ctx.lineTo(estimateX, bandY - 11);
  ctx.lineTo(estimateX - 6, bandY - 17);
  ctx.closePath();
  ctx.fill();
}

function showIntervalPlot(result, method, side) {
  const figure = element("figure", undefined, "interval-plot");
  const keys = element("ul", undefined, "interval-keys");
  function marker(symbol, label, className) {
    const item = element("li");
    item.append(element("b", symbol, className), " " + label);
    return item;
  }
  keys.append(marker("●", "Khoảng và cận tính từ mẫu"), marker("◆", "Ước lượng điểm", "estimate-key"));
  const domainEnd = (side === "upper" && ["variance", "wilson"].includes(method))
    || (side === "lower" && method === "wilson");
  if (domainEnd) keys.append(marker("○", "Giới hạn miền tham số"));
  figure.append(keys);
  output.append(figure);
  const label = (value, infinity) => value === null ? infinity : chartValue(value, method);
  addPlot(figure, sides[side] + ". Ước lượng " + chartValue(result.estimate, method)
    + ". Khoảng từ " + label(result.bounds[0], "âm vô cực")
    + " đến " + label(result.bounds[1], "dương vô cực") + ".",
  canvas => drawInterval(canvas, result, method, side));
  if (result.bounds.some(value => value === null)) {
    figure.append(element("figcaption", "Mũi tên cho biết khoảng tiếp tục về phía vô cực."));
  }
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
    reading("Đọc các ô ngoài đường chéo. Hiệp phương sai dương cho thấy hai biến có xu hướng tăng cùng nhau, còn giá trị âm biểu thị xu hướng ngược chiều.");
    metrics([["Số quan sát", r.n], ["Số biến", r.mean.length]]);
    vectorResults(r);
    return;
  }
  reading(mode === "grouped"
    ? "Thu nhập trung bình ước lượng là " + fmt(r.mean) + " triệu đồng từ " + fmt(r.n) + " quan sát, dựa trên trung điểm mỗi khoảng."
    : "Trung bình mẫu là " + fmt(r.mean) + ". Độ lệch chuẩn " + fmt(r.std) + " dùng cùng đơn vị với dữ liệu.");
  metrics([["Cỡ mẫu · n", r.n], ["Trung bình · x̄", r.mean], ["Phương sai · s²", r.variance], ["Độ lệch chuẩn · s", r.std]]);
  heading(mode === "grouped" ? "Số người theo khoảng thu nhập" : "Tần số quan sát");
  bars(r.labels, r.counts);
  heading("Bảng phân bố");
  showPie(r.labels, r.counts);
  table([mode === "grouped" ? "Khoảng (triệu đồng)" : "Giá trị", "Tần số", "Tần suất"],
    r.labels.map((v, i) => [v, r.counts[i], percentage(r.counts[i] / r.n)]));
  note((mode === "grouped" ? "Lấy trung điểm mỗi khoảng để xấp xỉ các giá trị trong nhóm. " : "") +
    "Phương sai bằng tổng bình phương độ lệch có trọng số chia cho " + (d.ddof ? "n − 1." : "n."), true);
}
function showIntervals(r, d) {
  const confidence = fmt(d.confidence) + "%";
  reading("Mức " + confidence + " mô tả tỷ lệ khoảng chứa tham số thật khi lặp lại cách lấy mẫu và tính khoảng nhiều lần. "
    + (mode === "wilson" ? "Với Wilson, đây là mức độ phủ danh định." : "Dùng các cận dưới đây để đọc kết quả của mẫu hiện tại."));
  const valueForMetric = (value, fallback) => value === null
    ? fallback : mode === "wilson" ? percentage(value) : value;
  const modelLower = d.side === "upper" && (mode === "variance" || mode === "wilson");
  const modelUpper = d.side === "lower" && mode === "wilson";
  metrics([["Ước lượng điểm", valueForMetric(r.estimate)],
    [modelLower ? "Giới hạn miền dưới" : "Cận dưới", valueForMetric(r.bounds[0], "−∞")],
    [modelUpper ? "Giới hạn miền trên" : "Cận trên", valueForMetric(r.bounds[1], "+∞")]]);
  heading("Đồ thị khoảng tin cậy · " + sides[d.side]);
  showIntervalPlot(r, mode, d.side);
  note({student:"Dùng phân phối Student t với n − 1 bậc tự do vì chưa biết σ.",
    known:"Dùng phân vị chuẩn vì đã biết độ lệch chuẩn tổng thể.",variance:"Dùng phân vị χ² với n − 1 bậc tự do.",
    wilson:"Khoảng Wilson ước lượng xác suất thành công từ các phép thử Bernoulli độc lập."}[mode], true);
  if (d.side !== "two-sided") note("Khoảng một phía chỉ suy ra một cận. Cận còn lại theo miền của tham số.");
  if ((mode === "variance" && r.estimate === 0)
    || (mode === "student" && d.values.every(v => v === d.values[0]))) {
    note("Mẫu có các giá trị giống nhau nên phương sai mẫu bằng 0. Giả định tổng thể có phương sai dương vẫn cần được xem xét.");
  }
}
function showMLE(r) {
  if (mode === "multivariate") {
    reading(r.singular
      ? "Chưa đủ biến thiên độc lập theo các chiều. Hiệp phương sai mẫu vẫn tính được nhưng không cho một mô hình chuẩn nhiều chiều đầy đủ."
      : "Các ô đường chéo là phương sai từng biến. Các ô ngoài đường chéo là hiệp phương sai giữa hai biến.");
    vectorResults(r);
    note(r.singular ? "Hiệp phương sai suy biến. Không tồn tại cực đại hữu hạn trên miền ma trận xác định dương." :
      "Hiệp phương sai MLE dùng mẫu số n.", true);
  } else if (mode === "categorical") {
    reading("Xác suất ước lượng của một nhóm bằng tỷ lệ quan sát thuộc nhóm đó. Nhóm chưa xuất hiện có ước lượng bằng 0.");
    heading("Xác suất theo nhóm");
    bars(r.probabilities.map((_, i) => i), r.probabilities, percentage);
    showPie(r.probabilities.map((_, i) => "Nhóm " + i), r.probabilities);
    table(["Nhóm", "Xác suất"], r.probabilities.map((p, i) => [i, p]));
  } else if (mode === "normal") {
    reading(r.variance === 0
      ? "Mẫu hằng chỉ cho nghiệm giới hạn tại phương sai 0."
      : "Mô hình chuẩn đặt tâm tại trung bình mẫu và dùng phương sai chia cho n để đo độ phân tán.");
    metrics([["Trung bình μ̂", r.mean], ["Phương sai σ̂²", r.variance]]);
    if (r.variance === 0) note("Mẫu hằng cho phương sai bằng 0. Đây là giới hạn suy biến của mô hình chuẩn.");
  } else {
    reading({
      poisson: r.rate === 0 ? "Toàn bộ số đếm bằng 0 nên nghiệm rơi vào biên λ = 0."
        : "λ̂ là số sự kiện trung bình trên mỗi khoảng quan sát.",
      exponential: "λ̂ là tốc độ theo đơn vị nghịch đảo của thời gian chờ. Thời gian chờ trung bình càng lớn thì λ̂ càng nhỏ.",
      binomial: "p̂ là tỷ lệ thành công trên tổng số phép thử của tất cả các nhóm.",
    }[mode]);
    metrics([[mode === "binomial" ? "Xác suất p̂" : "Tham số tốc độ λ̂",
      mode === "binomial" ? percentage(r.p) : r.rate]]);
  }
}
function showMAP(r) {
  reading(r.uniform ? "Hậu nghiệm đều nên mọi giá trị p trong [0, 1] có mật độ như nhau."
    : r.modes.length === 2 ? "Hậu nghiệm có hai mode như nhau ở hai biên."
    : r.mle === null ? "Chưa quan sát phép thử nào. MAP lúc này lấy mode của chính tiên nghiệm."
    : "So sánh MLE từ tỷ lệ thành công với MAP sau khi cộng thông tin từ tiên nghiệm.");
  metrics([["MLE", r.mle ?? "Chưa có mẫu"], ["MAP", r.uniform ? "[0, 1]" : r.modes.map(fmt).join(" và ")],
    ["Hậu nghiệm", "Beta(" + fmt(r.a) + " ; " + fmt(r.b) + ")"]]);
  note("Sau m lần thành công trong n phép thử, hai tham số hậu nghiệm là α + m và β + n − m.", true);
}

function regressionPlot(r) {
  addPlot(output, "Các quan sát và hai đường hồi quy theo trục x, y. Hệ số nằm trong bảng bên dưới.",
    canvas => drawRegression(canvas, r));
}
function drawRegression(canvas, r) {
  const plot = plotContext(canvas);
  if (!plot) return;
  const {ctx, width, height} = plot;
  const left = 55, right = width - 22, top = 18, bottom = height - 34;
  const xMin = r.grid[0], xMax = r.grid.at(-1);
  const allY = [...r.y, ...r.map_curve, ...r.ols_curve];
  const low = Math.min(...allY), high = Math.max(...allY);
  const padding = (high - low || Math.abs(low) || 1) * .1;
  const yMin = low - padding, yMax = high + padding;
  const px = x => left + (right - left) * (x - xMin) / (xMax - xMin);
  const py = y => bottom - (bottom - top) * (y - yMin) / (yMax - yMin);
  ctx.font = "11px system-ui";
  ctx.fillStyle = "#52655f";
  for (let i = 0; i <= 4; i++) {
    const y = yMin + (yMax - yMin) * i / 4;
    const x = xMin + (xMax - xMin) * i / 4;
    ctx.strokeStyle = "#d2dfda";
    ctx.beginPath(); ctx.moveTo(left, py(y)); ctx.lineTo(right, py(y)); ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(fmt(Number(y.toPrecision(3))), left - 6, py(y) + 4, left - 9);
    ctx.textAlign = "center";
    ctx.fillText(fmt(Number(x.toPrecision(3))), px(x), bottom + 18);
  }
  ctx.fillText("x", right + 12, bottom + 18);
  ctx.fillText("y", left - 5, top - 6);
  for (const [curve, color] of [[r.ols_curve,"#006b5d"], [r.map_curve,"#9d4a14"]]) {
    ctx.beginPath();
    r.grid.forEach((x, i) => i ? ctx.lineTo(px(x), py(curve[i])) : ctx.moveTo(px(x), py(curve[i])));
    ctx.strokeStyle = color; ctx.lineWidth = 2; ctx.stroke();
  }
  ctx.fillStyle = "#1b2d2a";
  r.x.forEach((x, i) => {ctx.beginPath(); ctx.arc(px(x), py(r.y[i]), 3.5, 0, 2*Math.PI); ctx.fill();});
}
function showRegression(r) {
  reading("OLS tối ưu MSE trên dữ liệu đang nhập. MAP có thể khớp mẫu kém hơn vì tiên nghiệm kéo hệ số về 0. Cần dữ liệu độc lập để so sánh khả năng dự báo.");
  metrics([["Số quan sát", r.x.length], ["MSE mẫu · OLS", r.ols_mse], ["MSE mẫu · MAP", r.map_mse]]);
  heading("Đường hồi quy");
  const legend = element("div", undefined, "legend");
  for (const [label,color] of [["Quan sát","#1b2d2a"], ["OLS / MLE","#006b5d"], ["MAP","#9d4a14"]]) {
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
    reading("So sánh độ phủ quan sát được với mức danh định. Chênh lệch nhỏ có thể do số lần mô phỏng hữu hạn hoặc do phương pháp dùng xấp xỉ.");
    const rows = Object.entries(exp.coverage).filter(([key]) => key.endsWith("/" + d.side));
    const names = {mean_known:"Trung bình (biết σ)", mean_student:"Trung bình (Student)",
      variance:"Phương sai", proportion_wilson:"Tỷ lệ (Wilson)"};
    metrics([["Mức danh định", percentage(rows[0][1].target)],
      ["Số lần lặp / phương pháp", rows[0][1].repetitions], ["Seed", String(exp.seed)]]);
    heading("Độ phủ thực nghiệm · " + sides[d.side].toLowerCase());
    bars(rows.map(([key]) => names[key.split("/")[0]]),
      rows.map(([, row]) => row.coverage), percentage, 1, rows[0][1].target);
    note("Mỗi thanh có thang từ 0 đến 100%. Vạch nâu đánh dấu mức tin cậy danh định.");
    table(["Phương pháp", "Số khoảng chứa giá trị thật", "Độ phủ"], rows.map(([key, row]) =>
      [names[key.split("/")[0]], row.contained, percentage(row.coverage)]));
  } else if (mode === "bias") {
    reading("Chia cho n cho kỳ vọng thấp hơn phương sai thật ở mẫu hữu hạn. Chia cho n − 1 hiệu chỉnh độ chệch này.");
    heading("Phương sai mẫu · tổng thể có σ² = 4, n = 25");
    table(["Mẫu số", "Trung bình mô phỏng", "Kỳ vọng lý thuyết"],
      [["n", exp.bias.var0_mean, exp.bias.var0_expected], ["n − 1", exp.bias.var1_mean, exp.bias.var1_expected]]);
  } else if (mode === "rmse") {
    reading("Ở kịch bản này, tăng cỡ mẫu làm RMSE giảm. Khi cỡ mẫu tăng gấp bốn, RMSE lý thuyết giảm một nửa.");
    const data = r.estimation.mean_rmse;
    heading("Sai số của trung bình mẫu theo cỡ mẫu");
    table(["n", "RMSE mô phỏng", "RMSE lý thuyết"], data.n.map((n,i) => [n, data.rmse[i], data.theory[i]]));
  } else {
    reading("Khi n lớn hơn, MAP tiến về MLE vì dữ liệu có trọng số lớn hơn so với tiên nghiệm cố định.");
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
    const {data, error} = readInputs();
    if (error) throw new Error(error);
    if (location.protocol === "file:") throw new Error("Mở trang bằng máy chủ Chương 6 theo hướng dẫn trong README.");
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
    render[tab](result, data);
    statusLine.textContent = tab === "experiments" ? "Đã tải kết quả mô phỏng." : "Đã tính xong.";
  } catch (error) {
    if (number !== requestNumber) return;
    output.replaceChildren();
    statusLine.className = "status error";
    statusLine.textContent = "Chưa có kết quả. " + error.message;
  }
}
byId("tabs").addEventListener("click", event => {
  if (event.target.dataset.tab) selectTopic(event.target.dataset.tab);
});
form.addEventListener("change", event => {
  if (event.target.name === "mode") selectTopic(tab, event.target.value);
  else if (event.target.name === "side") run();
});
form.addEventListener("input", event => {
  if (event.target.name === "mode" || tab === "experiments") return;
  readInputs();
  requestNumber++;
  output.replaceChildren();
  statusLine.className = "status";
  statusLine.textContent = "Nhấn “Tính kết quả” để cập nhật theo dữ liệu mới.";
});
form.addEventListener("submit", event => {event.preventDefault(); run();});
byId("reset").addEventListener("click", () => selectTopic(tab, mode, true));
selectTopic("statistics");
