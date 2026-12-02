"use strict";

const point = { name: "point", label: "Điểm x", kind: "vector", example: "2, 1" };
const step = { name: "step", label: "Bước sai phân h", kind: "number", example: "0.01" };

const lessons = {
    gradient: {
        question: "Sai phân nào gần gradient giải tích hơn?",
        conditions: [
            "Gradient của hàm mẫu có hai thành phần, một cho mỗi tọa độ của x.",
            "Bước h cần dương và đủ lớn để máy phân biệt x với điểm sau khi dịch h.",
        ],
        fields: [point, step],
    },
    hessian: {
        question: "Hessian cho biết gì về độ cong tại điểm này?",
        conditions: [
            "Hessian của hàm mẫu tại x có đường chéo (6x₁, 6) và đạo hàm hỗn hợp bằng 0.",
            "Thử x₁ dương, bằng 0 và âm để thấy từng trường hợp của dấu trị riêng.",
        ],
        fields: [{ ...point, example: "-0.5, 1" }, { ...step, example: "0.001" }],
    },
    taylor: {
        question: "Taylor bậc nào xấp xỉ tốt hơn tại điểm đã chọn?",
        conditions: [
            "Tâm x₀ và điểm x đều cần hai tọa độ.",
            "Đạo hàm để lập đa thức Taylor được lấy tại x₀. Xấp xỉ có ý nghĩa nhất khi x gần tâm.",
        ],
        fields: [
            { ...point, name: "center", label: "Tâm x₀", example: "1, 1" },
            { ...point, example: "1.1, 0.9" },
        ],
    },
    regression: {
        question: "Nên thay đổi hệ số theo hướng nào để giảm SSE?",
        conditions: [
            "Mỗi hàng của X là một mẫu, mỗi cột là một đặc trưng.",
            "y có một phần tử cho mỗi hàng của X. w có một hệ số cho mỗi cột của X.",
        ],
        fields: [
            { name: "design", label: "Ma trận đặc trưng X", kind: "matrix", example: "1, 1\n1, 2\n1, 3" },
            { name: "targets", label: "Vector quan sát y", kind: "vector", example: "2, 4, 5" },
            { name: "weights", label: "Vector hệ số w", kind: "vector", example: "0, 1" },
        ],
    },
};

const form = document.querySelector("#calculus-form");
const operation = document.querySelector("#operation");
const fields = document.querySelector("#operation-fields");
const statusPanel = document.querySelector("#calculation-status");
const errorPanel = document.querySelector("#form-error");
const details = document.querySelector("#calculation-details");
const calculateButton = document.querySelector("#calculate-button");
const blankStatus = statusPanel.textContent;
const numberFormat = new Intl.NumberFormat("vi-VN", { maximumSignificantDigits: 7 });
let activeRequest = null;

function displayNumber(value) {
    if (value === 0) return "0";
    if (Math.abs(value) < 1e-5 || Math.abs(value) >= 1e7) return value.toExponential(5);
    return numberFormat.format(value);
}

function element(tag, text) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
}

function items(container, list) {
    container.replaceChildren(...list.map((text) => element("li", text)));
}

function renderFields() {
    const lesson = lessons[operation.value];
    document.querySelector("#lesson-question").textContent = lesson.question;
    lessonFormulas.show(document.querySelector("#lesson-formula"), "3/" + operation.value);
    items(document.querySelector("#lesson-conditions"), lesson.conditions);
    const inputFields = lesson.fields.map((field) => {
        const group = element("div");
        group.className = "field";
        const label = element("label", field.label);
        const control = element(field.kind === "matrix" ? "textarea" : "input");
        control.id = "input-" + field.name;
        label.htmlFor = control.id;
        control.name = field.name;
        control.value = field.example;
        control.required = true;
        control.spellcheck = false;
        if (field.kind === "matrix") {
            control.rows = 3;
        } else {
            control.type = "text";
            if (field.kind === "number") control.inputMode = "decimal";
        }
        const hint = {
            matrix: "Mỗi mẫu một dòng. Tách các cột bằng dấu cách hoặc dấu phẩy. Ví dụ 1/2, 0.5.",
            vector: "Tách các phần tử bằng dấu cách hoặc dấu phẩy. Ví dụ 2/3, 1.",
            number: "Ví dụ 0.01, 1e-2 hoặc 1/100.",
        }[field.kind];
        const caption = element("small", hint);
        caption.id = "hint-" + field.name;
        const error = element("small");
        error.className = "field-error";
        error.id = "error-" + field.name;
        error.setAttribute("aria-live", "polite");
        control.setAttribute("aria-describedby", `${caption.id} ${error.id}`);
        group.append(label, control, caption, error);
        return group;
    });
    fields.replaceChildren(...inputFields);
}

function resetResult() {
    activeRequest?.abort();
    activeRequest = null;
    calculateButton.disabled = false;
    details.hidden = true;
    errorPanel.hidden = true;
    statusPanel.textContent = blankStatus;
}

function reloadExample() {
    resetResult();
    renderFields();
}

function parseVector(value) {
    return value.trim().split(/(?:\s*,\s*|\s+)/).map(mathView.parseReal);
}

function parseInput(field, value) {
    if (!value) throw new Error("Ô này cần có dữ liệu.");
    if (field.kind === "number") {
        const number = mathView.parseReal(value);
        if (field.name === "step" && number <= 0) throw new Error("Bước sai phân h phải lớn hơn 0.");
        return number;
    }
    if (field.kind === "matrix") {
        let width;
        return value.split(/\r?\n/).map((row, index) => {
            try {
                const values = parseVector(row);
                width ??= values.length;
                if (values.length !== width) throw new Error(`Cần ${width} phần tử như hàng đầu.`);
                return values;
            } catch (error) {
                throw new Error(`Hàng ${index + 1}: ${error.message}`);
            }
        });
    }
    const vector = parseVector(value);
    if ((field.name === "point" || field.name === "center") && vector.length !== 2) {
        throw new Error("Nhập đúng hai tọa độ.");
    }
    return vector;
}

function validateInputs() {
    const data = { operation: operation.value };
    const errors = new Map();
    const controls = new Map();
    for (const field of lessons[operation.value].fields) {
        const control = form.elements.namedItem(field.name);
        controls.set(field.name, control);
        try {
            data[field.name] = parseInput(field, control.value.trim());
        } catch (error) {
            errors.set(field.name, error.message);
        }
    }
    if (data.design) {
        if (data.targets && data.targets.length !== data.design.length) {
            errors.set("targets", `Vector y cần ${data.design.length} phần tử, bằng số hàng của X.`);
        }
        if (data.weights && data.weights.length !== data.design[0].length) {
            errors.set("weights", `Vector w cần ${data.design[0].length} phần tử, bằng số cột của X.`);
        }
    }
    for (const [name, control] of controls) {
        mathView.fieldError(control, document.querySelector("#error-" + name), errors.get(name) ?? "");
    }
    return { data, firstInvalid: controls.get(errors.keys().next().value) };
}

function resultElement(value) {
    if (!Array.isArray(value)) {
        const result = element("span");
        result.append(typeof value === "number"
            ? mathView.numberNode(value, displayNumber, false)
            : mathView.notationNode(value));
        return result;
    }
    if (!Array.isArray(value[0])) {
        const vector = element("span");
        vector.append("[");
        value.forEach((number, index) => {
            if (index) vector.append(" · ");
            vector.append(mathView.numberNode(number, displayNumber));
        });
        vector.append("]");
        return vector;
    }
    const table = element("table");
    table.className = "matrix-table";
    const body = element("tbody");
    for (const row of value) {
        const line = element("tr");
        const cells = row.map((number) => {
            const cell = element("td");
            cell.append(mathView.numberNode(number, displayNumber));
            return cell;
        });
        line.append(...cells);
        body.append(line);
    }
    table.append(body);
    const wrapper = element("div");
    wrapper.className = "matrix-scroll";
    wrapper.append(table);
    return wrapper;
}

function renderRows(container, rows) {
    const entries = rows.map(({ label, value }) => {
        const term = element("dt", label);
        const description = element("dd");
        description.append(resultElement(value));
        const group = element("div");
        group.append(term, description);
        return group;
    });
    container.replaceChildren(...entries);
}

function renderResult(result) {
    document.querySelector("#result-question").textContent = result.question;
    document.querySelector("#result-answer").textContent = result.answer;
    renderRows(document.querySelector("#result-checks"), result.checks);
    renderRows(document.querySelector("#result-values"), result.results);
    items(document.querySelector("#result-notes"), result.notes);
    details.hidden = false;
    statusPanel.textContent = "Đã tính xong.";
}

async function calculate(event) {
    event.preventDefault();
    const { data, firstInvalid } = validateInputs();
    if (firstInvalid) {
        firstInvalid.focus();
        return;
    }
    resetResult();
    const request = new AbortController();
    activeRequest = request;
    calculateButton.disabled = true;
    statusPanel.textContent = "Đang tính…";
    try {
        const response = await fetch("api/calculate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(data),
            signal: request.signal,
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || result.message || "Máy chủ gặp lỗi khi tính toán.");
        if (!request.signal.aborted) renderResult(result);
    } catch (error) {
        if (request.signal.aborted) return;
        statusPanel.textContent = "";
        errorPanel.textContent = error instanceof TypeError || error instanceof SyntaxError
            ? "Không nhận được dữ liệu tính toán. Hãy kiểm tra máy chủ và thử lại."
            : error.message;
        errorPanel.hidden = false;
    } finally {
        if (activeRequest === request) {
            activeRequest = null;
            calculateButton.disabled = false;
        }
    }
}

operation.addEventListener("change", reloadExample);
document.querySelector("#example-button").addEventListener("click", () => {
    reloadExample();
    statusPanel.textContent = "Đã nạp dữ liệu mẫu.";
});
fields.addEventListener("input", () => {
    validateInputs();
    if (details.hidden && errorPanel.hidden && !activeRequest) return;
    resetResult();
    statusPanel.textContent = "Dữ liệu đã đổi. Tính lại để xem kết quả mới.";
});
form.addEventListener("submit", calculate);
renderFields();
