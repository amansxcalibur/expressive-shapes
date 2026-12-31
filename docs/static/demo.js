import { getCurves } from "./rounding.js";

const PLAY_SECONDS = 2;
const KEYS = { ArrowLeft: [-2, 0], ArrowRight: [2, 0], ArrowUp: [0, -2], ArrowDown: [0, 2] };

const corners = document.getElementById("Corners");
const rounding = document.getElementById("Rounding");
const curves = document.getElementById("Curves");
const morph = document.getElementById("Morphing");
const handles = [...corners.querySelectorAll(".handle")];
const { radius, smoothing } = rounding.querySelector("fieldset").elements;
const { number } = curves.querySelector("fieldset").elements;
const { progress, degrees, best } = morph.querySelector("fieldset").elements;
const shape = document.getElementById("morph-shape");
const play = document.getElementById("play");

handles.forEach(makeDraggable);
for (const input of [radius, smoothing]) input.addEventListener("input", drawRounding);
drawRounding(); // the browser may have kept old slider positions

// a drawing for every curve and twist, made by demo.py
const figures = await (await fetch("demo.json")).json();
number.addEventListener("input", drawCurve);
degrees.addEventListener("input", () => (best.checked = false));
for (const input of [progress, degrees, best]) input.addEventListener("input", drawMorph);
play.addEventListener("click", togglePlay);
drawCurve();
drawMorph();

document.querySelectorAll("fieldset").forEach((fieldset) => (fieldset.disabled = false));
document.body.classList.add("ready");

function makeDraggable(handle) {
    const moveTo = (x, y) => {
        handle.setAttribute("cx", Math.min(100, Math.max(0, x)));
        handle.setAttribute("cy", Math.min(100, Math.max(0, y)));
        drawCorners();
    };
    handle.addEventListener("pointerdown", (event) => handle.setPointerCapture(event.pointerId));
    handle.addEventListener("pointermove", (event) => {
        if (!handle.hasPointerCapture(event.pointerId)) return;
        const point = new DOMPoint(event.clientX, event.clientY);
        const { x, y } = point.matrixTransform(handle.ownerSVGElement.getScreenCTM().inverse());
        moveTo(x, y);
    });
    handle.addEventListener("keydown", (event) => {
        const step = KEYS[event.key];
        if (!step) return;
        event.preventDefault();
        moveTo(handle.cx.baseVal.value + step[0], handle.cy.baseVal.value + step[1]);
    });
}

function drawCorners() {
    const { radius, smoothing } = corners.querySelector("svg").dataset;
    const points = handles.map((h) => [h.getAttribute("cx") / 100, h.getAttribute("cy") / 100]);
    setPaths(corners, getOutline(points, +radius, +smoothing), `M${scale(points).join("L")}Z`);
    setNumbers(corners, points.flat());
}

function drawRounding() {
    const points = JSON.parse(rounding.querySelector("svg").dataset.points);
    const values = [radius.valueAsNumber, smoothing.valueAsNumber];
    setPaths(rounding, getOutline(points, ...values), getOutline(points, values[0], 0));
    setNumbers(rounding, values);
}

function setPaths(section, ...paths) {
    section.querySelectorAll("path").forEach((path, i) => path.setAttribute("d", paths[i]));
}

function setNumbers(section, numbers) {
    section.querySelectorAll("pre span").forEach((span, i) => (span.textContent = numbers[i].toFixed(2)));
}

function getOutline(...shape) {
    const curves = getCurves(...shape).map(scale);
    return `M${curves[0][0]}${curves.map(([, ...rest]) => `C${rest}`).join("")}Z`;
}

function scale(points) {
    return points.map(([x, y]) => [x * 100, y * 100]);
}

function drawCurve() {
    show(figures.Curves[number.value]);
}

function drawMorph() {
    const { steps, ...rest } = figures.Morphing[best.checked ? "best" : degrees.valueAsNumber];
    const position = progress.valueAsNumber * (steps.length - 1);
    const index = Math.min(Math.floor(position), steps.length - 2);
    show(rest);
    shape.setAttribute("d", mix(steps[index], steps[index + 1], position - index));
    document.getElementById("progress").textContent = progress.valueAsNumber.toFixed(2);
}

function show(contents) {
    for (const [id, content] of Object.entries(contents)) {
        const element = document.getElementById(id);
        if (element.source !== content) element.innerHTML = element.source = content;
    }
}

// the steps are close together, so go straight from one to the next
function mix(start, end, amount) {
    const ends = end.match(/-?[\d.]+/g);
    let i = 0;
    return start.replace(/-?[\d.]+/g, (value) => +value + (ends[i++] - value) * amount);
}

function togglePlay() {
    const playing = play.textContent === "Play";
    play.textContent = playing ? "Pause" : "Play";
    if (!playing) return;

    const began = performance.now() - progress.valueAsNumber * PLAY_SECONDS * 1000;
    requestAnimationFrame(function step(now) {
        if (play.textContent === "Play") return;
        const t = ((now - began) / 1000 / PLAY_SECONDS) % 2;
        progress.value = t < 1 ? t : 2 - t; // there and back
        drawMorph();
        requestAnimationFrame(step);
    });
}
