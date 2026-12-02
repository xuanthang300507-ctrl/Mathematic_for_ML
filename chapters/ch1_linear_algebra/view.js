"use strict";

const exercises = JSON.parse(document.querySelector("#exercise-data").textContent);
const form = document.querySelector("#matrix-form");
const operation = document.querySelector("#operation");
const matrixA = document.querySelector("#matrix-a");
const matrixB = document.querySelector("#matrix-b");
const matrixBField = document.querySelector("#matrix-b-field");
const result = document.querySelector("#matrix-result");
const errorMessage = document.querySelector("#form-error");
const submit = form.querySelector('button[type="submit"]');
const exampleButton = document.querySelector("#load-example");
const edgeButton = document.querySelector("#load-edge");

const numberFormat = new Intl.NumberFormat("vi-VN", { maximumSignificantDigits: 8 });
let pendingRequest = null;

function parseNumber(token, label) {
  const value = mathView.parseReal(token);
  if (Number.isInteger(value) && !Number.isSafeInteger(value)) {
    throw new Error(`${label} có giá trị “${token}” vượt độ chính xác số nguyên của trình duyệt.`);
  }
  return value;
}

function parseMatrix(input) {
  const label = document.querySelector(`#${input.id}-label`).textContent;
  const rows = input.value.split(/\r?\n/)
    .map((row, index) => ({ value: row.trim(), line: index + 1 }))
    .filter((row) => row.value);
  if (rows.length === 0 || rows.length > 12) {
    throw new Error(`${label} cần từ 1 đến 12 hàng.`);
  }
  const width = rows[0].value.split(/\s+/).length;
  if (width > 12) throw new Error(`Hàng ${rows[0].line} cần có tối đa 12 giá trị.`);
  return rows.map(({value, line}) => {
    const tokens = value.split(/\s+/);
    if (tokens.length !== width) {
      throw new Error(`Hàng ${line} cần ${width} giá trị như hàng đầu.`);
    }
    try {
      return tokens.map((token) => parseNumber(token, label));
    } catch (error) {
      throw new Error(`Hàng ${line}: ${error.message}`);
    }
  });
}

function validateMatrix(input) {
  const message = document.querySelector(`#${input.id}-error`);
  try {
    const value = input.disabled ? [] : parseMatrix(input);
    mathView.fieldError(input, message, "");
    return value;
  } catch (error) {
    mathView.fieldError(input, message, error.message);
    return null;
  }
}

function formatValue(value) {
  if (typeof value === "boolean") {
    return value ? "Có" : "Không";
  }
  if (typeof value !== "number") {
    return String(value);
  }
  const magnitude = Math.abs(value);
  if (magnitude !== 0 && (magnitude < 0.00001 || magnitude >= 100000000)) {
    return value.toExponential(5);
  }
  return numberFormat.format(value);
}

function paragraph(text, className) {
  const node = document.createElement("p");
  node.append(mathView.notationNode(text));
  if (className) {
    node.className = className;
  }
  return node;
}

function renderMatrix(value, label) {
  const scroll = document.createElement("div");
  scroll.className = "matrix-scroll";
  const table = document.createElement("table");
  table.className = "matrix-table";
  table.setAttribute("aria-label", label);
  const body = table.createTBody();
  for (const row of value) {
    const tableRow = body.insertRow();
    for (const entry of row) {
      tableRow.insertCell().append(mathView.numberNode(entry, formatValue));
    }
  }
  scroll.append(table);
  return scroll;
}

function renderEntries(title, entries) {
  const section = document.createElement("section");
  const heading = document.createElement("h3");
  heading.textContent = title;
  const list = document.createElement("dl");
  list.className = "result-list";
  for (const { label, value } of entries) {
    const labelNode = document.createElement("dt");
    labelNode.append(mathView.notationNode(label));
    const valueNode = document.createElement("dd");
    if (Array.isArray(value)) {
      valueNode.append(renderMatrix(value, label));
    } else {
      if (typeof value === "number") {
        valueNode.append(mathView.numberNode(value, formatValue));
      } else {
        valueNode.append(mathView.notationNode(formatValue(value)));
      }
      if (typeof value === "boolean") {
        valueNode.className = value ? "check-pass" : "check-fail";
      }
    }
    list.append(labelNode, valueNode);
  }
  section.append(heading, list);
  return section;
}

function renderResult(data) {
  result.replaceChildren(paragraph(data.answer, "result-answer"));
  if (data.checks?.length) {
    result.append(renderEntries("Kiểm tra dữ liệu", data.checks));
  }
  if (data.results?.length) {
    result.append(renderEntries("Kết quả phép tính", data.results));
  }
  for (const note of data.notes ?? []) {
    result.append(paragraph(note, "guide"));
  }
}

function resetFeedback(message) {
  pendingRequest?.abort();
  pendingRequest = null;
  errorMessage.hidden = true;
  errorMessage.textContent = "";
  submit.disabled = false;
  result.removeAttribute("aria-busy");
  result.replaceChildren(paragraph(message, "guide"));
}

function loadPreset(preset) {
  const asText = (matrix) => matrix?.map((row) => row.join(" ")).join("\n") ?? "";
  matrixA.value = asText(preset.a);
  matrixB.value = asText(preset.b);
  [matrixA, matrixB].forEach(validateMatrix);
  resetFeedback("Chọn “Kiểm tra và tính” để xem kết quả với dữ liệu hiện tại.");
}

function selectExercise() {
  const exercise = exercises[operation.value];
  document.querySelector("#exercise-question").textContent = exercise.question;
  lessonFormulas.show(document.querySelector("#exercise-formula"),
    document.body.dataset.lessonChapter + "/" + operation.value);
  const conditions = exercise.conditions.map((condition) => {
    const item = document.createElement("li");
    item.textContent = condition;
    return item;
  });
  document.querySelector("#exercise-conditions").replaceChildren(...conditions);
  document.querySelector("#matrix-a-label").textContent = exercise.labelA ?? "Ma trận A";
  document.querySelector("#matrix-b-label").textContent = exercise.labelB ?? "Ma trận B";
  matrixBField.hidden = !exercise.b;
  matrixB.disabled = !exercise.b;
  matrixB.required = Boolean(exercise.b);
  edgeButton.textContent = exercise.edgeLabel;
  loadPreset(exercise);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const a = validateMatrix(matrixA);
  const b = validateMatrix(matrixB);
  if (!a || !b) {
    (a ? matrixB : matrixA).focus();
    return;
  }
  resetFeedback("Đang kiểm tra dữ liệu…");
  const request = new AbortController();
  pendingRequest = request;
  try {
    const body = { operation: operation.value, a };
    if (!matrixB.disabled) {
      body.b = b;
    }
    submit.disabled = true;
    result.setAttribute("aria-busy", "true");
    const response = await fetch("api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
      signal: request.signal,
    });
    const data = await response.json();
    if (pendingRequest !== request) {
      return;
    }
    if (!response.ok) {
      throw new Error(data.error ?? "Phép tính chưa thực hiện được. Hãy kiểm tra lại dữ liệu.");
    }
    renderResult(data);
  } catch (error) {
    if (pendingRequest !== request) {
      return;
    }
    const message = error instanceof TypeError || error instanceof SyntaxError
      ? "Chưa kết nối được với máy chủ dự án. Hãy kiểm tra máy chủ rồi thử lại."
      : error.message;
    result.replaceChildren();
    errorMessage.textContent = message;
    errorMessage.hidden = false;
  } finally {
    if (pendingRequest === request) {
      pendingRequest = null;
      submit.disabled = false;
      result.removeAttribute("aria-busy");
    }
  }
});

operation.addEventListener("change", selectExercise);
exampleButton.addEventListener("click", () => loadPreset(exercises[operation.value]));
edgeButton.addEventListener("click", () => loadPreset(exercises[operation.value].edge));
for (const input of [matrixA, matrixB]) {
  input.addEventListener("input", () => {
    validateMatrix(input);
    resetFeedback("Dữ liệu đã thay đổi. Kiểm tra lại để xem kết quả.");
  });
}
selectExercise();
