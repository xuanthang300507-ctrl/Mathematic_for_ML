"use strict";

const lessonFormulas = (() => {
    // These helpers build MathML from the fixed formulas below.
    function atom(value) {
        const text = String(value);
        if (text.startsWith("<m")) return text;
        if (/^[−-]?\d+(?:[.,]\d+)?$/.test(text)) return `<mn>${text}</mn>`;
        if (/^[=+−×≤≥<>∈≠∼≈→,;()|\[\]‖∑∏∂∇±⋅]+$/u.test(text)) {
            const escaped = text.replaceAll("<", "&lt;").replaceAll(">", "&gt;");
            return `<mo>${escaped}</mo>`;
        }
        return `<mi>${text}</mi>`;
    }

    const row = (...parts) => `<mrow>${parts.map(atom).join("")}</mrow>`;
    const sub = (base, index) => `<msub>${atom(base)}${atom(index)}</msub>`;
    const sup = (base, exponent) => `<msup>${atom(base)}${atom(exponent)}</msup>`;
    const frac = (top, bottom) => `<mfrac>${atom(top)}${atom(bottom)}</mfrac>`;
    const sqrt = (value) => `<msqrt>${atom(value)}</msqrt>`;
    const sum = (index, to) => `<munderover><mo>∑</mo>${atom(index)}${atom(to)}</munderover>`;
    const parens = (...parts) => row("(", ...parts, ")");
    const squared = (value) => sup(value, 2);
    const transpose = (value) => sup(value, "T");
    const norm2 = (...parts) => squared(sub(row("‖", ...parts, "‖"), 2));
    const xBar = "<mover><mi>x</mi><mo>¯</mo></mover>";
    const hat = (value) => `<mover accent="true">${atom(value)}<mo>ˆ</mo></mover>`;
    const x1 = sub("x", 1), x2 = sub("x", 2), xi = sub("x", "i");
    const k = sub("x", "k");
    const variance = squared("s");
    const q = sub("q", "c");
    const sampleF = row("f", parens(x1, ",", x2), "=", sup(x1, 3), "+", 3, squared(x2));
    const betaPosterior = row("p", "|", "m", ",", "n", "∼", "Beta",
        parens("α", "+", "m", ",", "β", "+", "n", "−", "m"));

    const cards = {
        "1/multiply": ["Nhân ma trận", "Hàng i của A nhân với cột j của B. r là số cột của A và số hàng của B.",
            row(sub("C", "ij"), "=", sum(row("k", "=", 1), "r"), sub("a", "ik"), sub("b", "kj"))],
        "1/inverse": ["Điều kiện khả nghịch", "Ma trận vuông khả nghịch khi định thức khác 0. Nhân theo cả hai thứ tự đều thu được ma trận đơn vị.",
            row("det", parens("A"), "≠", 0, ",", "A", sup("A", "−1"), "=", sup("A", "−1"), "A", "=", "I")],
        "1/determinant": ["Khai triển theo một hàng", "M bỏ hàng i và cột j khỏi A. Dấu của mỗi phần bù đổi theo tổng i + j.",
            row("det", parens("A"), "=", sum(row("j", "=", 1), "n"),
                sup(parens("−", 1), row("i", "+", "j")), sub("a", "ij"), "det", parens(sub("M", "ij")))],
        "1/recognize": ["Đối xứng và tam giác", "Đối xứng qua đường chéo chính. Với tam giác trên, mọi phần tử dưới đường chéo bằng 0.",
            row("A", "=", transpose("A"), ",", sub("a", "ij"), "=", 0, "(", "i", ">", "j", ")")],
        "2/basis": ["Cơ sở và số chiều", "Với các vector viết theo hàng, cột đếm số chiều của không gian. Hạng đếm số vector độc lập.",
            row("rank", parens("A"), "=", "m", "=", "n")],
        "2/orthonormalize": ["Gram–Schmidt", "Bỏ các hình chiếu lên vector trực chuẩn đã có, sau đó chia cho độ dài của phần còn lại.",
            row(sub("u", "k"), "=", sub("v", "k"), "−", sum(row("j", "=", 1), row("k", "−", 1)),
                parens(transpose(sub("q", "j")), sub("v", "k")), sub("q", "j")),
            row(sub("q", "k"), "=", frac(sub("u", "k"), sub(row("‖", sub("u", "k"), "‖"), 2)), ",", transpose("Q"), "Q", "=", "I")],
        "2/subspaces": ["Hạng và hạt nhân", "Ảnh do các cột của A sinh ra. Hạt nhân gồm các vector giải Ax = 0. Tổng số chiều bằng số cột n.",
            row("dim", parens("Im", "A"), "+", "dim", parens("Ker", "A"), "=", "n")],
        "2/change-basis": ["Đổi tọa độ từ S sang B", "Hai ma trận cơ sở chứa các vector dưới dạng cột. C nhân với tọa độ theo S để được tọa độ theo B.",
            row("C", "=", sup("B", "−1"), "S", ",", sub(row("[", "u", "]"), "B"), "=", "C", sub(row("[", "u", "]"), "S"))],
        "2/diagonalize": ["Chéo hóa trực giao", "Mỗi cột của Q là một vector riêng chuẩn hóa. D chứa các trị riêng tương ứng trên đường chéo.",
            row("A", "=", "Q", "D", transpose("Q"), ",", transpose("Q"), "Q", "=", "I")],
        "2/cholesky": ["Khai triển Cholesky", "A đối xứng xác định dương thì L là ma trận tam giác dưới có đường chéo dương.",
            row("A", "=", "L", transpose("L"), ",", sub("l", "ii"), ">", 0)],
        "3/gradient": ["Sai phân trung tâm", "Dịch điểm theo hướng cơ sở eᵢ hai phía. h là độ dài bước.",
            sampleF,
            row(sub(parens("∇", "f"), "i"), "≈", frac(row("f", parens("x", "+", "h", sub("e", "i")), "−",
                "f", parens("x", "−", "h", sub("e", "i"))), row(2, "h")))],
        "3/hessian": ["Ma trận đạo hàm bậc hai", "Phần tử Hᵢⱼ đo độ thay đổi của đạo hàm theo hai hướng. Dấu trị riêng cho biết độ cong tại điểm.",
            sampleF, row(sub("H", "ij"), "=", frac(row(squared("∂"), "f"), row("∂", sub("x", "i"), "∂", sub("x", "j"))))],
        "3/taylor": ["Taylor bậc hai", "Δ là độ dịch từ tâm x₀ đến điểm x. Bậc hai bổ sung độ cong H tại tâm khai triển.",
            sampleF, row("f", parens("x"), "≈", "f", parens(sub("x", 0)), "+", transpose("g"), "Δ", "+",
                frac(1, 2), transpose("Δ"), "H", "Δ")],
        "3/regression": ["Sai số bình phương và gradient", "Xw là vector dự đoán. Gradient bằng 0 tại nghiệm cực tiểu của SSE.",
            row("SSE", parens("w"), "=", norm2("X", "w", "−", "y"), ",", "∇", "SSE", "=", 2, transpose("X"), parens("X", "w", "−", "y"))],
        "5/convex": ["Điều kiện lồi", "Giá trị trên đoạn nối thấp hơn hoặc bằng nội suy tuyến tính. Với hàm khả vi hai lần trên miền lồi, Hessian bán xác định dương là tiêu chuẩn tương đương.",
            row("f", parens("t", "x", "+", parens(1, "−", "t"), "y"), "≤",
                "t", "f", parens("x"), "+", parens(1, "−", "t"), "f", parens("y"), ",", 0, "≤", "t", "≤", 1)],
        "5/sylvester": ["Tiêu chuẩn Sylvester", "Ma trận đối xứng xác định dương khi các định thức con chính dẫn đầu đều dương. Bán xác định dương cần kiểm tra mọi định thức con chính.",
            row(sub("Δ", "k"), "=", "det", parens(sub("A", "k")), ">", 0, ",", "k", "=", 1, ",", "…", ",", "n")],
        "5/descent": ["Gradient descent và momentum", "η là độ dài bước và β là mức giữ vận tốc. Chọn β = 0 để thu được bước gradient thông thường.",
            row(sub("v", row("k", "+", 1)), "=", "β", sub("v", "k"), "−", sub("η", "k"), "∇", "f", parens(k)),
            row(sub("x", row("k", "+", 1)), "=", k, "+", sub("v", row("k", "+", 1)))],
        "5/lp": ["Quy hoạch tuyến tính", "Chi phí và các ràng buộc đều tuyến tính theo x. Dùng biến bù để chuyển bất đẳng thức sang đẳng thức khi lập dạng chuẩn.",
            row("min", transpose("c"), "x", ",", "A", "x", "=", "b", ",", "x", "≥", 0)],
        "5/transport": ["Nhà xuất bản và vận tải", "xᵢⱼ là lượng chuyển từ nguồn i đến đích j. Các tổng theo hàng và theo cột dùng để kiểm tra cung và cầu.",
            row("min", "∑", "∑", sub("c", "ij"), sub("x", "ij"))],
        "5/cutting": ["Cắt thanh", "Mỗi cột của A là một mẫu cắt. xⱼ đếm số thanh dùng mẫu j. MILP yêu cầu số thanh nguyên.",
            row("min", "∑", sub("x", "j"), ",", "A", "x", "≥", "d", ",", "x", "≥", 0)],
        "5/lagrange": ["Điều kiện dừng", "Với ràng buộc h(x) = 0, λ cân bằng gradient của hàm mục tiêu với gradient của ràng buộc.",
            row("∇", "f", parens("x"), "+", transpose(sub("J", "h")), parens("x"), "λ", "=", 0, ",", "h", parens("x"), "=", 0)],
        "5/qp": ["Hình chiếu đến đảo", "a là vị trí thuyền. Áp dụng cho miền giao các nửa mặt phẳng. Hessian của mục tiêu là ma trận đơn vị.",
            row("min", frac(1, 2), norm2("x", "−", "a"), ",", "G", "x", "≤", "h")],
        "5/gp": ["Tối thiểu hóa diện tích hộp", "w, h, d là ba kích thước dương. Đổi từng kích thước sang logarit để giải với thể tích V cho trước.",
            row("min", 2, parens("w", "h", "+", "w", "d", "+", "h", "d"), ",", "w", "h", "d", "=", "V")],
        "6/statistics/sample": ["Trung bình và phương sai", "n là cỡ mẫu. d bằng 0 hoặc 1 theo mẫu số đã chọn.",
            row(xBar, "=", frac(row("∑", xi), "n"), ",", variance, "=", frac(row("∑", squared(parens(xi, "−", xBar))), row("n", "−", "d")))],
        "6/statistics/frequency": ["Trung bình có trọng số", "fᵢ là số lần quan sát được giá trị xᵢ. Tần suất là phần của tổng số quan sát.",
            row(xBar, "=", frac(row("∑", sub("f", "i"), xi), row("∑", sub("f", "i"))))],
        "6/statistics/grouped": ["Trung điểm của nhóm", "Thay mỗi quan sát bằng trung điểm nhóm mᵢ để xấp xỉ trung bình từ tần số fᵢ.",
            row(sub("m", "i"), "=", frac(row(sub("a", "i"), "+", sub("b", "i")), 2), ",",
                xBar, "≈", frac(row("∑", sub("f", "i"), sub("m", "i")), row("∑", sub("f", "i"))))],
        "6/statistics/vector": ["Hiệp phương sai mẫu", "Xc là dữ liệu đã trừ trung bình từng cột. Sᵢⱼ dương nếu hai biến có xu hướng tăng cùng nhau.",
            row("S", "=", frac(row(transpose(sub("X", "c")), sub("X", "c")), row("n", "−", "d")))],
        "6/intervals/student": ["Cận Student cho trung bình", "q là phân vị Student với n − 1 bậc tự do. Dấu trừ cho cận dưới, dấu cộng cho cận trên.",
            row(xBar, "±", q, frac("s", sqrt("n")))],
        "6/intervals/known": ["Cận chuẩn khi biết độ lệch chuẩn", "q là phân vị của chuẩn tắc. Chọn dấu trừ cho cận dưới hoặc dấu cộng cho cận trên.",
            row(xBar, "±", q, frac("σ", sqrt("n")))],
        "6/intervals/variance": ["Thống kê dùng để lập cận phương sai", "Lấy phân vị χ² với n − 1 bậc tự do để suy ra cận của σ².",
            row(frac(row(parens("n", "−", 1), variance), squared("σ")), "∼", sub(squared("χ"), row("n", "−", 1)))],
        "6/intervals/wilson": ["Khoảng Wilson cho tỷ lệ", "p̂ là tỷ lệ thành công quan sát được. Hai nghiệm của phương trình biên cho hai cận ứng viên.",
            row(hat("p"), "=", frac("m", "n"), ",", squared(parens(hat("p"), "−", "p")), "≤",
                frac(row(squared(q), "p", parens(1, "−", "p")), "n"))],
        "6/regression": ["Nghiệm OLS và MAP", "MAP thêm mức điều chuẩn σ²/τ². Ở bài này, cả hệ số chặn cũng được điều chuẩn.",
            row(sub(hat("w"), "OLS"), "=", sup(parens(transpose("X"), "X"), "−1"), transpose("X"), "y"),
            row(sub(hat("w"), "MAP"), "=", sup(parens(transpose("X"), "X", "+",
                frac(squared("σ"), squared("τ")), "I"), "−1"), transpose("X"), "y")],
        "6/mle/normal": ["MLE của phân phối chuẩn", "Trung bình đặt tại tâm mẫu. MLE phương sai chia cho n.",
            row(hat("μ"), "=", xBar, ",", squared(hat("σ")), "=", frac(row("∑", squared(parens(xi, "−", xBar))), "n"))],
        "6/mle/multivariate": ["MLE chuẩn nhiều chiều", "Xc là dữ liệu đã trừ trung bình. Hiệp phương sai đầy đủ cần xác định dương.",
            row(hat("Σ"), "=", frac(row(transpose(sub("X", "c")), sub("X", "c")), "n"))],
        "6/mle/poisson": ["MLE tốc độ Poisson", "Tốc độ ước lượng bằng số đếm trung bình trong một khoảng quan sát.",
            row(hat("λ"), "=", xBar)],
        "6/mle/exponential": ["MLE tốc độ phân phối mũ", "Tốc độ là nghịch đảo của thời gian chờ trung bình.",
            row(hat("λ"), "=", frac(1, xBar))],
        "6/mle/binomial": ["MLE xác suất nhị thức", "Mỗi nhóm có T phép thử. Chia tổng số thành công cho tổng nT phép thử.",
            row(hat("p"), "=", frac(row("∑", xi), row("n", "T")))],
        "6/mle/categorical": ["MLE xác suất theo nhóm", "nⱼ là số quan sát thuộc nhóm j. Các xác suất cộng lại bằng 1.",
            row(sub(hat("p"), "j"), "=", frac(sub("n", "j"), "n"), ",", "∑", sub(hat("p"), "j"), "=", 1)],
        "6/map": ["Hậu nghiệm Beta–Bernoulli", "Cộng số thành công vào α và số thất bại vào β. Nếu cả hai tham số mới lớn hơn 1, mode nằm bên trong (0, 1).",
            betaPosterior],
        "6/experiments/coverage": ["Độ phủ thực nghiệm", "N là số mẫu mô phỏng. Cᵢ là khoảng thu được từ mẫu thứ i và θ là tham số thật.",
            row(hat("c"), "=", frac(row("∑", sub("1", row("θ", "∈", sub("C", "i")))), "N"))],
        "6/experiments/bias": ["Độ chệch của ước lượng", "Lấy trung bình nhiều lần ước lượng rồi trừ giá trị tham số dùng để sinh mẫu.",
            row("Bias", parens(hat("θ")), "=", "E", row("[", hat("θ"), "]"), "−", "θ")],
        "6/experiments/rmse": ["Căn sai số bình phương trung bình", "Với trung bình mẫu độc lập, RMSE lý thuyết bằng sai số chuẩn.",
            row("RMSE", parens(xBar), "=", frac("σ", sqrt("n")))],
        "6/experiments/prior": ["MAP và tiên nghiệm", "Cùng một tiên nghiệm Beta, các số đếm lớn dần khiến ảnh hưởng của α và β nhỏ đi.",
            betaPosterior],
    };

    function show(target, key) {
        const [title, caption, ...equations] = cards[key];
        target.classList.add("formula-card");
        target.innerHTML = `<h3>${title}</h3>${equations.map((equation) =>
            `<div class="formula-expression"><math>${equation}</math></div>`).join("")}<p>${caption}</p>`;
    }

    return { show };
})();
