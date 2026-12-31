// a copy of corner_rounding.py for the demo page, checked by tests/test_demo.py
// points are [x, y] pairs, used as complex numbers
const MAX_EASE = (70 * Math.PI) / 180;
const MIN_TURN = 1e-3;

const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, b) => [a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0]];
const scale = (a, k) => [a[0] * k, a[1] * k];
const flip = (a) => [a[0], -a[1]];
const turnBy = (angle) => [Math.cos(angle), Math.sin(angle)];

// returns the curves of the outline, each as [p0, p1, p2, p3]
export function getCurves(points, radius, smoothing) {
    const n = points.length;
    const before = (i) => (i + n - 1) % n;
    const edges = points.map((p, i) => sub(points[(i + 1) % n], p));
    const lengths = edges.map((e) => Math.hypot(...e));
    const tiny = 1e-9 * lengths.reduce((a, b) => a + b);

    const turns = edges.map((edge, i) => {
        if (lengths[i] <= tiny || lengths[before(i)] <= tiny) return 0;
        const [x, y] = mul(edge, flip(edges[before(i)]));
        return Math.atan2(y, x);
    });
    const shapes = turns.map((turn) => {
        const size = Math.abs(turn);
        return radius > 0 && size > MIN_TURN && size < Math.PI - MIN_TURN ? getCorner(size, smoothing) : null;
    });
    const cuts = shareEdges(shapes.map((s) => (s ? radius * s.reach : 0)), lengths);

    const corners = points.map((point, i) => {
        if (!shapes[i] || cuts[i] <= tiny) return [[point, point, point, point]];
        const heading = scale(edges[before(i)], 1 / lengths[before(i)]);
        const start = sub(point, scale(heading, cuts[i]));
        const step = scale(heading, cuts[i] / shapes[i].reach);
        return shapes[i].curves.map((curve) =>
            curve.map((w) => add(start, mul(step, turns[i] < 0 ? flip(w) : w))),
        );
    });
    return corners.flatMap((curves, i) => {
        const start = curves.at(-1)[3];
        const end = corners[(i + 1) % n][0][0];
        return [...curves, [start, start, end, end]];
    });
}

function shareEdges(wanted, edges) {
    const n = wanted.length;
    const given = wanted.map((w) => (w > 0 ? null : 0));
    while (given.includes(null)) {
        const stops = given.map((g) => (g === null ? 1 : Infinity));
        edges.forEach((length, i) => {
            const ends = [i, (i + 1) % n];
            const growing = ends.filter((k) => given[k] === null);
            const room = length - ends.reduce((sum, k) => sum + given[k], 0);
            const share = Math.max(0, room / growing.reduce((sum, k) => sum + wanted[k], 0));
            for (const k of growing) stops[k] = Math.min(stops[k], share);
        });
        const share = Math.min(...stops);
        stops.forEach((stop, k) => {
            if (stop <= share + 1e-12) given[k] = wanted[k] * share;
        });
    }
    return given;
}

function getCorner(turn, smoothing) {
    const ease = Math.min((smoothing * turn) / 2, MAX_EASE);
    const center = add(getEaseEnd(ease, 1 + smoothing), mul([0, 1], turnBy(ease)));
    const size = (1 / Math.cos(turn / 2) - 1) / (center[1] / Math.cos(turn / 2) - 1);
    const reach = size * (center[0] + center[1] * Math.tan(turn / 2));

    const end = turn - ease;
    const sweep = end - ease;
    const handle = (4 / 3) * Math.tan(sweep / 4);
    const p0 = sub(center, mul([0, 1], turnBy(ease)));
    const p3 = sub(center, mul([0, 1], turnBy(end)));
    const arc = [p0, add(p0, scale(turnBy(ease), handle)), sub(p3, scale(turnBy(end), handle)), p3];
    let curves = [arc];
    if (ease >= 1e-6) {
        const toArc = p0[1] / Math.sin(ease);
        const handle2 = p0[0] - toArc * Math.cos(ease);
        const bend = sweep > 1e-4 ? ((2 / 3) * (1 - Math.cos(sweep) - handle * Math.sin(sweep))) / handle ** 2 : 1;
        const handle1 = handle2 - (1.5 * bend * toArc ** 2) / Math.sin(ease);
        const easeIn = [[0, 0], [handle1, 0], [handle2, 0], p0];
        const mirror = turnBy(turn);
        const exit = add(p3, mul(flip(p0), mirror));
        curves = [easeIn, arc, easeIn.map((w) => sub(exit, mul(flip(w), mirror))).reverse()];
    }
    return { reach, curves: curves.map((curve) => curve.map((w) => scale(w, size))) };
}

function getEaseEnd(angle, power) {
    let total = [0, 0];
    let term = [(power + 1) * angle, 0];
    for (let k = 0; k < 16; k++) {
        total = add(total, scale(term, 1 / (k * (power + 1) + 1)));
        term = mul(term, [0, angle / (k + 1)]);
    }
    return total;
}
