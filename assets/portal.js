const chapters = {
  "chuong-1": ["ch1_linear_algebra", "Chương 1 — Ma trận và định thức"],
  "chuong-2": ["ch2_vector_spaces", "Chương 2 — Không gian vector"],
  "chuong-3": ["ch3_matrix_calculus", "Chương 3 — Giải tích ma trận"],
  "chuong-5": ["ch5_optimization", "Chương 5 — Các bài toán tối ưu", "?bai=thuyen-dao"],
  "chuong-6": ["ch6_estimation", "Chương 6 — Đặc trưng mẫu và ước lượng"],
};

const chapterView = document.querySelector("#chapter-view");
const workspace = document.querySelector("#workspace");
const overview = document.querySelector("#overview");
let bodyObserver;

chapterView.addEventListener("load", () => {
  bodyObserver?.disconnect();
  const body = chapterView.contentDocument?.body;
  if (!body || workspace.hidden) return;
  // The outer page handles scrolling when an exercise expands its result.
  body.style.minHeight = "0";
  const resize = () => {
    const styles = chapterView.contentWindow.getComputedStyle(body);
    const margin = parseFloat(styles.marginTop) + parseFloat(styles.marginBottom);
    const height = Math.max(450, Math.ceil(body.getBoundingClientRect().height + margin + 2));
    chapterView.style.height = `${height}px`;
  };
  resize();
  bodyObserver = new ResizeObserver(resize);
  bodyObserver.observe(body);
});

function route() {
  const hash = location.hash.slice(1);
  // Preserve the skip link as a native jump to the current main region.
  if (hash === "noi-dung") return;
  const chapter = Object.hasOwn(chapters, hash) ? chapters[hash] : null;
  workspace.hidden = !chapter;
  overview.hidden = Boolean(chapter);
  for (const anchor of document.querySelectorAll(".bar nav a")) {
    if (anchor.hash === (chapter ? `#${hash}` : "#trang-chu")) {
      anchor.setAttribute("aria-current", "page");
    } else {
      anchor.removeAttribute("aria-current");
    }
  }
  if (chapter) {
    const [folder, title, query = ""] = chapter;
    const url = `/chapters/${folder}/main.html${query}`;
    if (chapterView.getAttribute("src") !== url) {
      bodyObserver?.disconnect();
      chapterView.style.height = "";
      chapterView.title = title;
      chapterView.src = url;
    }
    document.querySelector("#direct-link").href = url;
    document.title = `${title} | Phương pháp toán cho Máy học`;
  } else {
    document.title = "Phương pháp toán cho Máy học";
  }
  window.scrollTo(0, 0);
}

window.addEventListener("hashchange", route);
route();

function drawDiagram() {
  const canvas = document.querySelector("#diagram");
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const {width, height} = canvas;
  const shade = ctx.createLinearGradient(0, 0, width, height);
  shade.addColorStop(0, "#123c34");
  shade.addColorStop(1, "#1c5748");
  ctx.fillStyle = shade;
  ctx.fillRect(0, 0, width, height);

  ctx.strokeStyle = "#296052";
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let x = 10; x < width; x += 28) {
    ctx.moveTo(x, 0);
    ctx.lineTo(x, height);
  }
  for (let y = 4; y < height; y += 28) {
    ctx.moveTo(0, y);
    ctx.lineTo(width, y);
  }
  ctx.stroke();

  ctx.strokeStyle = "#5d9d86";
  ctx.lineWidth = 1.5;
  for (let radius = 36; radius <= 186; radius += 25) {
    ctx.beginPath();
    ctx.ellipse(333, 207, radius * 1.45, radius * .65, -.43, 0, 2 * Math.PI);
    ctx.stroke();
  }
  const points = [[108, 115], [216, 136], [263, 195], [313, 180], [333, 207]];
  ctx.beginPath();
  for (const [i, [x, y]] of points.entries()) {
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.strokeStyle = "#d1f2ad";
  ctx.lineWidth = 3;
  ctx.stroke();
  ctx.fillStyle = "#d1f2ad";
  for (const [x, y] of points) {
    ctx.beginPath();
    ctx.arc(x, y, 5, 0, 2 * Math.PI);
    ctx.fill();
  }
  ctx.beginPath();
  ctx.strokeStyle = "#d1f2ad";
  ctx.lineWidth = 1;
  ctx.arc(333, 207, 13, 0, 2 * Math.PI);
  ctx.stroke();
}

drawDiagram();
