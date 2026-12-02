"use strict";

const mathView = (() => {
    const realPattern = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;
    const mathNamespace = "http://www.w3.org/1998/Math/MathML";
    const maxDenominator = 100;

    function parseReal(token) {
        const parts = token.split("/");
        if (parts.length > 2 || !parts.every((part) => realPattern.test(part))) {
            throw new Error(`“${token}” sai định dạng. Dùng dấu chấm cho số thập phân, hoặc nhập phân số như 2/3.`);
        }
        const [numerator, denominator = 1] = parts.map(Number);
        if (denominator === 0) throw new Error(`“${token}” có mẫu số bằng 0.`);
        const number = numerator / denominator;
        if (![numerator, denominator, number].every(Number.isFinite)) {
            throw new Error(`“${token}” nằm ngoài phạm vi số hữu hạn.`);
        }
        return number;
    }

    function symbol(tag, text) {
        const node = document.createElementNS(mathNamespace, tag);
        if (text !== undefined) node.textContent = text;
        return node;
    }

    function superscript(base, exponent) {
        const power = symbol("msup");
        power.append(base, symbol("mn", exponent.replace("-", "−")));
        return power;
    }

    function numberNode(value, formatNumber, fractions = true) {
        if (fractions && typeof value === "number" && Number.isFinite(value) && !Number.isInteger(value)) {
            // Show only simple ratios that round to the exact value received.
            for (let denominator = 2; denominator <= maxDenominator; denominator++) {
                const numerator = Math.round(value * denominator);
                if (!Number.isSafeInteger(numerator) || numerator / denominator !== value) continue;
                const math = document.createElementNS(mathNamespace, "math");
                const fraction = document.createElementNS(mathNamespace, "mfrac");
                const top = document.createElementNS(mathNamespace, "mn");
                const bottom = document.createElementNS(mathNamespace, "mn");
                top.textContent = String(numerator).replace("-", "−");
                bottom.textContent = String(denominator);
                fraction.append(top, bottom);
                math.append(fraction);
                return math;
            }
        }
        const formatted = String(formatNumber(value));
        const scientific = /^([+-]?\d+(?:[.,]\d+)?)[eE]([+-]?\d+)$/.exec(formatted);
        if (scientific) {
            const math = symbol("math");
            const product = symbol("mrow");
            product.append(
                symbol("mn", scientific[1].replace("-", "−").replace(".", ",")),
                symbol("mo", "×"),
                superscript(symbol("mn", "10"), String(Number(scientific[2]))),
            );
            math.append(product);
            return math;
        }
        return document.createTextNode(formatted);
    }

    function notationNode(value) {
        const text = String(value);
        const fragment = document.createDocumentFragment();
        const powers = /(\([^()]+\)|[\p{L}][\p{L}\d]*|\d+)\^([+-]?\d+)/gu;
        let start = 0;
        for (const match of text.matchAll(powers)) {
            fragment.append(text.slice(start, match.index));
            const math = symbol("math");
            const base = match[1];
            const subscript = /^([A-Za-z])(\d+)$/.exec(base);
            let baseNode;
            if (subscript) {
                baseNode = symbol("msub");
                baseNode.append(symbol("mi", subscript[1]), symbol("mn", subscript[2]));
            } else {
                const tag = base.startsWith("(") ? "mtext" : /^\d+$/.test(base) ? "mn" : "mi";
                baseNode = symbol(tag, base);
            }
            math.append(superscript(baseNode, match[2]));
            fragment.append(math);
            start = match.index + match[0].length;
        }
        fragment.append(text.slice(start));
        return fragment;
    }

    function fieldError(control, message, value) {
        if (value) control.setAttribute("aria-invalid", "true");
        else control.removeAttribute("aria-invalid");
        if (message.textContent !== value) message.textContent = value;
    }

    return { parseReal, numberNode, notationNode, fieldError };
})();
