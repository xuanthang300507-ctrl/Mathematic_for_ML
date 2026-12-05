"use strict";

const exercises = JSON.parse(document.querySelector("#exercise-data").textContent);
const form = document.querySelector("#matrix-form");
const operation = document.querySelector("#operation");
const result = document.querySelector("#matrix-result");
const errorMessage = document.querySelector("#form-error");
const submit = form.querySelector('button[type="submit"]');
const exampleButton = document.querySelector("#load-example");
const edgeButton = document.querySelector("#load-edge");

const MAX_SIZE = 12;
const numberFormat = new Intl.NumberFormat("vi-VN", { maximumSignificantDigits: 8 });
let pendingRequest = null;

const matrices = ["a", "b"].map((id) => ({
  id,
  name: id.toUpperCase(),
  block: document.querySelector(`#matrix-${id}-container`),
  grid: document.querySelector(`#matrix-${id}-grid`),
  rows: document.querySelector(`#rows-${id}`),
  cols: document.querySelector(`#cols-${id}`),
  error: document.querySelector(`#matrix-${id}-error`),
}));
const [matrixA, matrixB] = matrices;

function cellsOf(matrix) {
  return [...matrix.grid.querySelectorAll(".matrix-cell-input")];
}

function currentValues(matrix) {
  const columns = Number(matrix.grid.dataset.cols) || 0;
  const values = [];
  cellsOf(matrix).forEach((cell, index) => {
    const row = Math.floor(index / columns);
    (values[row] ??= []).push(cell.value);
  });
  return values;
}

function parseSize(input, label) {
  const text = input.value.trim();
  if (!/^\d+$/.test(text) || Number(text) < 1 || Number(text) > MAX_SIZE) {
    throw new Error(`${label} phải là số nguyên từ 1 đến ${MAX_SIZE}.`);
  }
  return Number(text);
}

function buildGrid(matrix, rows, cols, values = []) {
  const grid = document.createElement("div");
  grid.className = "matrix-grid";
  grid.style.gridTemplateColumns = `repeat(${cols}, auto)`;
  grid.setAttribute("role", "group");
  grid.setAttribute("aria-label", `Các phần tử của ma trận ${matrix.name}`);
  for (let i = 0; i < rows; i++) {
    for (let j = 0; j < cols; j++) {
      const name = `${matrix.name}${i + 1}${j + 1}`;
      const cell = document.createElement("div");
      cell.className = "matrix-cell";
      const label = document.createElement("span");
      label.className = "matrix-cell-label";
      label.textContent = name;
      label.setAttribute("aria-hidden", "true");
      const input = document.createElement("input");
      input.className = "matrix-cell-input";
      input.type = "text";
      input.inputMode = "decimal";
      input.autocomplete = "off";
      input.spellcheck = false;
      input.value = values[i]?.[j] ?? "0";
      input.setAttribute("aria-label", `Phần tử ${name}`);
      input.dataset.row = i;
      input.dataset.col = j;
      cell.append(label, input);
      grid.append(cell);
    }
  }
  matrix.grid.dataset.rows = rows;
  matrix.grid.dataset.cols = cols;
  matrix.grid.replaceChildren(grid);
}

function setMatrix(matrix, values) {
  matrix.rows.value = values.length;
  matrix.cols.value = values[0].length;
  [matrix.rows, matrix.cols].forEach((input) => input.removeAttribute("aria-invalid"));
  matrix.error.textContent = "";
  buildGrid(matrix, values.length, values[0].length, values.map((row) => row.map(String)));
}

function resizeMatrix(matrix) {
  try {
    const rows = parseSize(matrix.rows, "Số hàng");
    const cols = parseSize(matrix.cols, "Số cột");
    const previous = currentValues(matrix);
    matrix.rows.removeAttribute("aria-invalid");
    matrix.cols.removeAttribute("aria-invalid");
    matrix.error.textContent = "";
    buildGrid(matrix, rows, cols, previous);
  } catch (error) {
    matrix.rows.setAttribute("aria-invalid", String(!/^\d+$/.test(matrix.rows.value.trim())
      || Number(matrix.rows.value) < 1 || Number(matrix.rows.value) > MAX_SIZE));
    matrix.cols.setAttribute("aria-invalid", String(!/^\d+$/.test(matrix.cols.value.trim())
      || Number(matrix.cols.value) < 1 || Number(matrix.cols.value) > MAX_SIZE));
    matrix.error.textContent = error.message;
  }
  resetFeedback("Kích cỡ đã thay đổi. Điền các phần tử rồi chọn “Kiểm tra và tính”.");
}

function parseNumber(token, label) {
  const value = mathView.parseReal(token);
  if (Number.isInteger(value) && !Number.isSafeInteger(value)) {
    throw new Error(`${label} có giá trị “${token}” vượt độ chính xác số nguyên của trình duyệt.`);
  }
  return value;
}

function readMatrix(matrix) {
  const rows = Number(matrix.grid.dataset.rows);
  const cols = Number(matrix.grid.dataset.cols);
  if (matrix.rows.getAttribute("aria-invalid") === "true" || matrix.cols.getAttribute("aria-invalid") === "true") {
    return null;
  }
  const value = Array.from({ length: rows }, () => Array(cols).fill(0));
  const problems = [];
  for (const cell of cellsOf(matrix)) {
    const name = cell.getAttribute("aria-label").replace("Phần tử ", "");
    const text = cell.value.trim();
    cell.removeAttribute("aria-invalid");
    try {
      if (!text) throw new Error(`Ô ${name} đang trống.`);
      value[cell.dataset.row][cell.dataset.col] = parseNumber(text, `Ô ${name}`);
    } catch (error) {
      cell.setAttribute("aria-invalid", "true");
      problems.push(`Ô ${name}: ${error.message.replace(`Ô ${name} `, "")}`);
    }
  }
  if (problems.length) {
    const extra = problems.length > 1 ? ` (và ${problems.length - 1} ô khác)` : "";
    matrix.error.textContent = problems[0] + extra;
    cellsOf(matrix).find((cell) => cell.getAttribute("aria-invalid") === "true").focus();
    return null;
  }
  matrix.error.textContent = "";
  return value;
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
  setMatrix(matrixA, preset.a);
  if (preset.b) setMatrix(matrixB, preset.b);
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
  matrixA.block.querySelector("legend").textContent = exercise.labelA ?? "Ma trận A";
  matrixB.block.querySelector("legend").textContent = exercise.labelB ?? "Ma trận B";
  matrixB.block.hidden = !exercise.b;
  edgeButton.textContent = exercise.edgeLabel;
  loadPreset(exercise);
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const a = readMatrix(matrixA);
  const b = matrixB.block.hidden ? undefined : readMatrix(matrixB);
  if (!a || b === null) {
    return;
  }
  resetFeedback("Đang kiểm tra dữ liệu…");
  const request = new AbortController();
  pendingRequest = request;
  try {
    const body = { operation: operation.value, a };
    if (b) {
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
for (const matrix of matrices) {
  matrix.rows.addEventListener("change", () => resizeMatrix(matrix));
  matrix.cols.addEventListener("change", () => resizeMatrix(matrix));
  matrix.grid.addEventListener("input", (event) => {
    event.target.removeAttribute("aria-invalid");
    matrix.error.textContent = "";
    resetFeedback("Dữ liệu đã thay đổi. Kiểm tra lại để xem kết quả.");
  });
}
selectExercise();
