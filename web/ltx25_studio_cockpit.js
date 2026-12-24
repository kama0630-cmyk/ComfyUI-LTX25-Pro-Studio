import { app } from "../../scripts/app.js";

const PRESET_CARDS = [
    {
        label: "⚡ Fast 3st",
        sub: "Official · euler_a",
        activeBg: "#1d6fd6",
        border: "#66b2ff",
    },
    {
        label: "🎬 Cinema 8st",
        sub: "8st Dialogue",
        activeBg: "#d48806",
        border: "#ffd666",
    },
    {
        label: "💎 Crisp 6st",
        sub: "CRF 14 · Sharp",
        activeBg: "#0d9488",
        border: "#5eead4",
    },
    {
        label: "🔥 Action 8st",
        sub: "Balanced Motion",
        activeBg: "#1a9c5b",
        border: "#5ce09e",
    },
    {
        label: "🛠️ Pro / Dev",
        sub: "Full Manual",
        activeBg: "#8842c8",
        border: "#d3adf7",
    },
];

const MODE_CARDS = [
    { label: "✍️ T2V", sub: "Text+Aud", m1: 4, m2: 4, m3: 4, ma: 4, enc: 4, mv: 4, activeBg: "#3b4757", border: "#94a3b8" },
    { label: "🖼️ I2V", sub: "1 Image", m1: 0, m2: 4, m3: 4, ma: 4, enc: 4, mv: 4, activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "🔀 FLF", sub: "Start→End", m1: 0, m2: 4, m3: 0, ma: 4, enc: 4, mv: 4, activeBg: "#d48806", border: "#ffd666" },
    { label: "🔁 Loop", sub: "Start=End", m1: 0, m2: 4, m3: 4, ma: 4, enc: 4, mv: 4, activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "🎙️ A2V", sub: "Lipsync", m1: 0, m2: 4, m3: 4, ma: 0, enc: 0, mv: 4, activeBg: "#b83280", border: "#f687b3" },
    { label: "🎞️ Multi", sub: "S / M / E", m1: 0, m2: 0, m3: 0, ma: 4, enc: 4, mv: 4, activeBg: "#8842c8", border: "#d3adf7" },
    { label: "🧩 Ingred", sub: "Char+BG", m1: 0, m2: 0, m3: 0, ma: 4, enc: 4, mv: 4, activeBg: "#0d9488", border: "#5eead4" },
    { label: "🕺 V2V", sub: "Motion/Ctrl", m1: 0, m2: 4, m3: 4, ma: 4, enc: 4, mv: 0, activeBg: "#c2410c", border: "#fdba74" },
];

const V2V_CONTROL_CARDS = [
    { label: "🎥 Raw", sub: "Direct Mot", tag: null, activeBg: "#c2410c", border: "#fdba74" },
    { label: "🦴 Pose", sub: "DWPreproc", tag: "[M-VP]", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "🌫️ Depth", sub: "DepthAnyV2", tag: "[M-VD]", activeBg: "#0d9488", border: "#5eead4" },
    { label: "✏️ Canny", sub: "Edge Map", tag: "[M-VC]", activeBg: "#8842c8", border: "#d3adf7" },
];

const ASPECT_CARDS = [
    { label: "🔄 Auto", sub: "From Img", value: "Auto from Image", activeBg: "#3b4757", border: "#94a3b8" },
    { label: "📱 3:4 768", sub: "768×1024", value: "3:4 Portrait (768x1024)", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "👑 3:4 1K", sub: "1024×1280", value: "3:4 Flagship (1024x1280)", activeBg: "#d48806", border: "#ffd666" },
    { label: "📲 9:16", sub: "704×1216", value: "9:16 Reels (704x1216)", activeBg: "#b83280", border: "#f687b3" },
    { label: "🎬 16:9", sub: "1280×704", value: "16:9 Cinema (1280x704)", activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "⬜ 1:1", sub: "896×896", value: "1:1 Square (896x896)", activeBg: "#8842c8", border: "#d3adf7" },
    { label: "🧩 Ingred", sub: "1536×896", value: "16:9 Ingredients (1536x896)", activeBg: "#0d9488", border: "#5eead4" },
];

const DUR_CARDS = [
    { label: "⏱️ 5s (121f)", sub: "Default · 1P", sec: 5, activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "⏱️ 7s (169f)", sub: "2P Dialogue", sec: 7, activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "⏱️ 10s (241f)", sub: "Long Shot", sec: 10, activeBg: "#d48806", border: "#ffd666" },
];

const STAGE_CARDS = [
    { label: "⚡ Stage 1 Fast", sub: "Base 1x · 24fps", fps: 24, activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "👑 Stage 2 Crisp", sub: "2x Spatial · 24fps", fps: 24, activeBg: "#d48806", border: "#ffd666" },
    { label: "🚀 Stage 2+ Ultra", sub: "2x Spat+Temp · 48fps", fps: 48, activeBg: "#1a9c5b", border: "#5ce09e" },
];

const ACCEL_CARDS = [
    { label: "⚖️ Balanced", sub: "FFN + sol-attn", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "🎙️ Pure Clean", sub: "Dense · Max Detail", activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "🎯 NAG Pro", sub: "Neg Control", activeBg: "#8842c8", border: "#d3adf7" },
    { label: "🛡️ Native", sub: "Zero Patches", activeBg: "#3b4757", border: "#94a3b8" },
];

const AUDIO_CARDS = [
    { label: "🔊 Native", sub: "LTX 48kHz", bgmOn: false, extOn: false, activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "🎵 AI BGM", sub: "ACE-Step", bgmOn: true, extOn: false, activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "🎚️ Mix", sub: "Native+BGM", bgmOn: true, extOn: false, activeBg: "#8842c8", border: "#d3adf7" },
    { label: "📂 Ext/A2V", sub: "WAV / Voice", bgmOn: false, extOn: true, activeBg: "#d48806", border: "#ffd666" },
    { label: "🔇 Silent", sub: "Audio Off", bgmOn: false, extOn: false, activeBg: "#3b4757", border: "#94a3b8" },
];

const SPEAKER_CARDS = [
    { label: "🔇 Off", sub: "Scene Only", minDur: null, activeBg: "#3b4757", border: "#94a3b8" },
    { label: "🎙️ Solo 1P", sub: "Single Voice", minDur: null, activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "👥 Dual 2P", sub: "Turn-Taking", minDur: 7, activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "✍️ Multi Pro", sub: "Free Script", minDur: null, activeBg: "#8842c8", border: "#d3adf7" },
];

const SHOT_MOVE_CARDS = [
    { label: "Auto", sub: "No Hint", value: "Auto (No Hint)", activeBg: "#3b4757", border: "#94a3b8" },
    { label: "Static", sub: "Tripod Lock", value: "Static (Locked-Off Tripod)", activeBg: "#1d6fd6", border: "#66b2ff" },
    { label: "Push-In", sub: "Dolly In", value: "Slow Push-In (Dolly In)", activeBg: "#1a9c5b", border: "#5ce09e" },
    { label: "Pull-Out", sub: "Dolly Out", value: "Slow Pull-Out (Dolly Out)", activeBg: "#d48806", border: "#ffd666" },
    { label: "Orbit", sub: "Around", value: "Orbit Around Subject", activeBg: "#8842c8", border: "#d3adf7" },
    { label: "Handheld", sub: "Natural", value: "Handheld Natural", activeBg: "#b83280", border: "#f687b3" },
    { label: "Tracking", sub: "Follow", value: "Tracking Follow", activeBg: "#0d9488", border: "#5eead4" },
];

const PRESET_CUSTOM_WIDGETS = [
    "custom_s1_sampler",
    "custom_s2_sampler",
    "custom_s1_sigmas",
    "custom_s2_sigmas",
    "custom_video_cfg",
    "custom_audio_cfg",
    "custom_img_strength_s1",
    "custom_img_strength_s2",
    "custom_crf",
];

function drawRoundRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    if (typeof ctx.roundRect === "function") {
        ctx.roundRect(x, y, w, h, r);
    } else {
        ctx.moveTo(x + r, y);
        ctx.lineTo(x + w - r, y);
        ctx.quadraticCurveTo(x + w, y, x + w, y + r);
        ctx.lineTo(x + w, y + h - r);
        ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
        ctx.lineTo(x + r, y + h);
        ctx.quadraticCurveTo(x, y + h, x, y + h - r);
        ctx.lineTo(x, y + r);
        ctx.quadraticCurveTo(x, y, x + r, y);
    }
    ctx.closePath();
}

function getIndexByPrefix(widget, maxNum = 8, zeroBased = false) {
    if (!widget) return 0;
    const values = widget.options?.values || [];
    const idx = values.indexOf(widget.value);
    if (idx >= 0) return idx;
    const m = String(widget.value || "").match(/^([0-9]+)\s*:/);
    if (!m) return 0;
    const num = Number(m[1]);
    const raw = zeroBased ? num : num - 1;
    return Math.min(maxNum - 1, Math.max(0, raw));
}

function setWidgetHidden(widget, hidden) {
    if (!widget) return;
    try {
        if (widget._ltxOrigType === undefined) {
            widget._ltxOrigType = widget.type;
            widget._ltxOrigComputeSize = widget.computeSize;
        }
        if (hidden) {
            widget.type = "ltx_hidden";
            widget.computeSize = () => [0, -4];
            widget.hidden = true;
            if (widget.inputEl?.style) widget.inputEl.style.display = "none";
            if (widget.element?.style) widget.element.style.display = "none";
        } else {
            widget.type = widget._ltxOrigType;
            widget.computeSize = widget._ltxOrigComputeSize;
            widget.hidden = false;
            if (widget.inputEl?.style) widget.inputEl.style.display = "";
            if (widget.element?.style) widget.element.style.display = "";
        }
    } catch (_err) {}
}

function syncPresetFolding(node) {
    try {
        const presetW = node?.widgets?.find((w) => w.name === "preset");
        if (!presetW) return;
        const isCustom = String(presetW.value || "").startsWith("5:");
        for (const w of node.widgets || []) {
            if (PRESET_CUSTOM_WIDGETS.includes(w.name)) {
                setWidgetHidden(w, !isCustom);
            }
        }
        node.setDirtyCanvas?.(true, true);
    } catch (_err) {}
}

function syncDialogueFolding(node) {
    try {
        const spkW = node?.widgets?.find((w) => w.name === "speaker_mode");
        if (!spkW) return;
        const modeStr = String(spkW.value || "0:");
        const isOff = modeStr.startsWith("0:");
        const isSolo = modeStr.startsWith("1:");
        const isDual = modeStr.startsWith("2:");
        const isMulti = modeStr.startsWith("3:");

        const showSet = new Set(["__ltx25_speaker_led", "speaker_mode", "custom_audio_prompt"]);
        if (isOff) {
            showSet.add("ambience_cue");
        } else if (isSolo) {
            ["language", "speaker_a_cue", "voice_a", "acting_tone", "dialogue_a", "mic_space", "ambience_cue"].forEach((k) => showSet.add(k));
        } else if (isDual) {
            [
                "language", "speaker_a_cue", "voice_a", "acting_tone", "dialogue_a",
                "speaker_b_cue", "voice_b", "dialogue_b", "mic_space", "ambience_cue",
            ].forEach((k) => showSet.add(k));
        } else if (isMulti) {
            // Pro free script: only LED + selector + custom_audio_prompt
        }

        for (const w of node.widgets || []) {
            if (w.name === "__ltx25_speaker_led" || w.name === "speaker_mode") continue;
            setWidgetHidden(w, !showSet.has(w.name));
        }
        node.setDirtyCanvas?.(true, true);
    } catch (_err) {}
}

function setWidgetValue(node, name, value) {
    if (!node?.widgets || value == null) return;
    const w = node.widgets.find((item) => item?.name === name);
    if (!w) return;
    w.value = value;
    w.callback?.(w.value);
    node.setDirtyCanvas?.(true, true);
}

function setWidgetIndex(node, name, idx) {
    if (!node?.widgets || idx == null) return;
    const w = node.widgets.find((item) => item?.name === name);
    const vals = w?.options?.values || [];
    if (w && vals[idx] != null) {
        w.value = vals[idx];
        w.callback?.(w.value);
        node.setDirtyCanvas?.(true, true);
    }
}

function escapeRegExp(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

// EXACT bracket-tag matcher: "[M-1]" matches "[M-1] ..." and NEVER "[M-10] ..."!
function findNodesByExactTag(graph, tag) {
    if (!graph?._nodes) return [];
    const re = new RegExp(`(^|\\s)${escapeRegExp(tag)}(?=\\s|$)`);
    return graph._nodes.filter((n) => re.test(String(n?.title || "")));
}

function findNodesByType(graph, typeName) {
    if (!graph?._nodes) return [];
    return graph._nodes.filter((n) => n?.type === typeName);
}

function syncV2VPreprocessors(graph, v2vModeActive) {
    if (!graph?._nodes) return;
    let activeTag = null;
    if (v2vModeActive) {
        for (const vc of findNodesByType(graph, "LTX25StudioV2VControl")) {
            const cw = vc.widgets?.find((w) => w.name === "control_type");
            const idx = getIndexByPrefix(cw, V2V_CONTROL_CARDS.length);
            activeTag = V2V_CONTROL_CARDS[idx]?.tag || null;
        }
    }
    for (const tag of ["[M-VP]", "[M-VD]", "[M-VC]"]) {
        const mode = v2vModeActive && activeTag === tag ? 0 : 4;
        for (const n of findNodesByExactTag(graph, tag)) {
            n.mode = mode;
        }
    }
}

function ensureIngredientRouterAlwaysActive(graph) {
    // Hard safety guard: #413 (LTX25StudioIngredientSheet) must NEVER be bypassed
    // because it routes Stage 1/2 prompts & samplers for all 8 modes.
    for (const ing of findNodesByType(graph, "LTX25StudioIngredientSheet")) {
        if (ing.mode !== 0) {
            ing.mode = 0;
        }
    }
}

function applyModeToGraph(graph, idx, card) {
    for (const kp of findNodesByType(graph, "LTX25StudioKeyframePrep")) {
        setWidgetIndex(kp, "mode", idx);
    }
    for (const gb of findNodesByType(graph, "LTX25StudioGuideBuilder")) {
        setWidgetIndex(gb, "mode", idx);
    }
    for (const ar of findNodesByType(graph, "LTX25StudioAudioLatentRouter")) {
        setWidgetIndex(ar, "mode", idx);
    }
    for (const ing of findNodesByType(graph, "LTX25StudioIngredientSheet")) {
        setWidgetIndex(ing, "mode", idx);
        ing.mode = 0;
        if (idx === 6) {
            const lw = ing.widgets?.find((w) => w?.name === "ingredients_lora");
            const vals = lw?.options?.values;
            if (lw && Array.isArray(vals) && String(lw.value || "") === "None (Disabled)") {
                const autoPick = vals.find((v) => String(v).toLowerCase().includes("ic-lora-ingredients"));
                if (autoPick) {
                    setWidgetValue(ing, "ingredients_lora", autoPick);
                }
            }
        }
    }
    for (const vc of findNodesByType(graph, "LTX25StudioV2VControl")) {
        setWidgetIndex(vc, "mode", idx);
        vc.mode = 0;
    }

    for (const n of findNodesByExactTag(graph, "[M-1]")) n.mode = card.m1;
    for (const n of findNodesByExactTag(graph, "[M-2]")) n.mode = card.m2;
    for (const n of findNodesByExactTag(graph, "[M-3]")) n.mode = card.m3;
    for (const n of findNodesByExactTag(graph, "[M-A]")) n.mode = card.ma;
    for (const n of findNodesByExactTag(graph, "[M-V]")) n.mode = card.mv;
    for (const n of findNodesByType(graph, "LTXVAudioVAEEncode")) n.mode = card.enc;

    syncV2VPreprocessors(graph, idx === 7);

    // Smart auto-linking for Ingredients (idx=6), A2V (idx=4), Loop (idx=3), T2V/I2V (idx=0/1), V2V (idx=7)
    if (idx === 6) {
        for (const az of findNodesByType(graph, "LTX25StudioAutoSize")) {
            setWidgetValue(az, "aspect_preset", "16:9 Ingredients (1536x896)");
            const dw = az.widgets?.find((item) => item?.name === "duration_sec");
            if (dw && Number(dw.value || 5) > 5) {
                setWidgetValue(az, "duration_sec", 5);
            }
        }
        for (const sr of findNodesByType(graph, "LTX25StudioStageRouter")) {
            setWidgetIndex(sr, "stage_mode", 1);
        }
        for (const lm of findNodesByType(graph, "LTX25StudioLoopSeamMaster")) {
            setWidgetValue(lm, "loop_mode", "Off");
            lm.mode = 4;
        }
        const extActive = findNodesByExactTag(graph, "[D-8]").some((n) => n.mode === 0);
        if (!extActive) {
            for (const am of findNodesByType(graph, "LTX25StudioAudioMaster")) {
                const aw = am.widgets?.find((item) => item?.name === "audio_mode");
                if (aw && String(aw.value || "").startsWith("4:")) {
                    setWidgetIndex(am, "audio_mode", 0);
                }
            }
        }
        syncOutputFps(graph);
    } else if (idx === 4) {
        for (const am of findNodesByType(graph, "LTX25StudioAudioMaster")) {
            setWidgetIndex(am, "audio_mode", 3);
        }
        for (const extNode of findNodesByExactTag(graph, "[D-8]")) {
            extNode.mode = 4;
        }
    } else if (idx === 3) {
        for (const lm of findNodesByType(graph, "LTX25StudioLoopSeamMaster")) {
            lm.mode = 0;
            setWidgetValue(lm, "loop_mode", "Crossfade Seam");
            setWidgetValue(lm, "seam_frames", 8);
        }
    } else if (idx === 0 || idx === 1 || idx === 7) {
        const extActive = findNodesByExactTag(graph, "[D-8]").some((n) => n.mode === 0);
        if (!extActive) {
            for (const am of findNodesByType(graph, "LTX25StudioAudioMaster")) {
                const aw = am.widgets?.find((item) => item?.name === "audio_mode");
                if (aw && String(aw.value || "").startsWith("4:")) {
                    setWidgetIndex(am, "audio_mode", 0);
                }
            }
        }
        for (const lm of findNodesByType(graph, "LTX25StudioLoopSeamMaster")) {
            setWidgetValue(lm, "loop_mode", "Off");
            lm.mode = 4;
        }
    }
    ensureIngredientRouterAlwaysActive(graph);
}

function syncOutputFps(graph) {
    const stageNodes = findNodesByType(graph, "LTX25StudioStageRouter");
    let temporalOn = false;
    for (const sn of stageNodes) {
        const w = sn.widgets?.find((item) => item?.name === "stage_mode");
        if (w && String(w.value || "").startsWith("3:")) {
            temporalOn = true;
        }
    }
    const rifeNodes = findNodesByType(graph, "FrameInterpolate");
    const rifeActive = rifeNodes.some((n) => n.mode === 0);
    const targetFps = temporalOn || rifeActive ? 48 : 24;
    for (const vc of findNodesByType(graph, "VHS_VideoCombine")) {
        setWidgetValue(vc, "frame_rate", targetFps);
    }
}

function buildLedRowWidget(node, name, cards, getActiveIdx, onSelect, height = 56, cols = null) {
    const numCols = cols && cols > 0 ? cols : cards.length;
    const numRows = Math.ceil(cards.length / numCols);
    let lastDrawY = 0;
    return {
        name,
        type: "ltx25_led_deck",
        value: "",
        serialize: false,
        computeSize(width) {
            return [width || 360, height];
        },
        draw(ctx, nd, widgetWidth, y, widgetHeight) {
            lastDrawY = y;
            const padX = 10;
            const gapX = 5;
            const gapY = 5;
            const cw = Math.max(36, (widgetWidth - padX * 2 - gapX * (numCols - 1)) / numCols);
            const ch = Math.max(30, (widgetHeight - 8 - gapY * (numRows - 1)) / numRows);
            const activeIdx = getActiveIdx();

            ctx.save();
            for (let i = 0; i < cards.length; i++) {
                const c = cards[i];
                const isAct = i === activeIdx;
                const r = Math.floor(i / numCols);
                const col = i % numCols;
                const x = padX + col * (cw + gapX);
                const cy = y + 4 + r * (ch + gapY);
                drawRoundRect(ctx, x, cy, cw, ch, 8);
                ctx.fillStyle = isAct ? c.activeBg : "#1e2430";
                ctx.fill();
                ctx.lineWidth = isAct ? 2 : 1;
                ctx.strokeStyle = isAct ? c.border : "#3a4354";
                ctx.stroke();

                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillStyle = isAct ? "#ffffff" : "#cbd5e1";
                ctx.font = numCols >= 6 ? "bold 11px sans-serif" : "bold 12px sans-serif";
                ctx.fillText(c.label, x + cw / 2, cy + ch * 0.36, cw - 6);
                ctx.fillStyle = isAct ? "rgba(255,255,255,0.88)" : "#94a3b8";
                ctx.font = numCols >= 6 ? "9px sans-serif" : "10px sans-serif";
                ctx.fillText(c.sub, x + cw / 2, cy + ch * 0.72, cw - 6);
            }
            ctx.restore();
        },
        mouse(event, pos, nd) {
            if (event.type !== "pointerdown") return false;
            const padX = 10;
            const gapX = 5;
            const gapY = 5;
            const w = nd.size?.[0] || 360;
            const cw = Math.max(36, (w - padX * 2 - gapX * (numCols - 1)) / numCols);
            const ch = Math.max(30, (height - 8 - gapY * (numRows - 1)) / numRows);
            const col = Math.floor((pos[0] - padX) / (cw + gapX));
            const baseY = typeof this.last_y === "number" ? this.last_y : lastDrawY;
            const relY = pos[1] - baseY;
            const row = numRows > 1 ? Math.floor((relY - 4) / (ch + gapY)) : 0;
            if (col < 0 || col >= numCols || row < 0 || row >= numRows) return false;
            const idx = row * numCols + col;
            if (idx >= 0 && idx < cards.length) {
                onSelect(idx, cards[idx]);
                nd.setDirtyCanvas?.(true, true);
                app.graph?.setDirtyCanvas?.(true, true);
                return true;
            }
            return false;
        },
    };
}

const SHOT_CLASSIC_WIDGETS = [
    "shot_size",
    "camera_move",
    "camera_angle",
    "lens",
    "light_time",
    "light_direction",
    "light_mood",
];

const LIGHT_TEMP_PRESETS = [
    { key: "off", label: "Off", rgb: [180, 192, 210], hex: "#94a3b8", bg: "#334155" },
    { key: "gold", label: "☀ Gold", rgb: [255, 198, 108], hex: "#fbbf24", bg: "#b45309" },
    { key: "studio", label: "💡 Studio", rgb: [242, 246, 255], hex: "#e2e8f0", bg: "#475569" },
    { key: "blue", label: "🌙 Blue", rgb: [120, 178, 255], hex: "#60a5fa", bg: "#1d4ed8" },
    { key: "neon", label: "🟣 Neon", rgb: [224, 112, 255], hex: "#e879f9", bg: "#7e22ce" },
    { key: "candle", label: "🕯 Candle", rgb: [255, 146, 72], hex: "#fb923c", bg: "#c2410c" },
];

const SHOT_MOVE_PRESETS_3D = {
    "Static (Locked-Off Tripod)": { camA: { az: 0, dist: 2.4, elev: 5 }, camB: { az: 0, dist: 2.4, elev: 5 } },
    "Slow Push-In (Dolly In)": { camA: { az: 0, dist: 3.2, elev: 5 }, camB: { az: 0, dist: 1.35, elev: 5 } },
    "Slow Pull-Out (Dolly Out)": { camA: { az: 0, dist: 1.4, elev: 5 }, camB: { az: 0, dist: 3.6, elev: 8 } },
    "Orbit Around Subject": { camA: { az: -48, dist: 2.6, elev: 8 }, camB: { az: 48, dist: 2.6, elev: 8 } },
    "Handheld Natural": { camA: { az: -15, dist: 2.2, elev: 3 }, camB: { az: 12, dist: 2.0, elev: 6 } },
    "Tracking Follow": { camA: { az: -35, dist: 2.8, elev: 4 }, camB: { az: 35, dist: 2.5, elev: 4 } },
};

function defaultStage3DState() {
    return {
        active: false,
        camA: { az: 0, dist: 2.4, elev: 5 },
        camB: { az: 0, dist: 2.4, elev: 5 },
        fov_mm: 50,
        light: { enabled: false, az: -40, elev: 35, temp: "gold", intensity: 0.75, rim: false },
    };
}

function wrap180Deg(deg) {
    return ((((Number(deg) || 0) + 180) % 360) + 360) % 360 - 180;
}

function loadStage3DState(node) {
    const w = node.widgets?.find((item) => item?.name === "stage_3d_json");
    if (w && String(w.value || "").trim()) {
        try {
            const parsed = JSON.parse(String(w.value));
            if (parsed && typeof parsed === "object") {
                const base = defaultStage3DState();
                return {
                    active: Boolean(parsed.active),
                    camA: { ...base.camA, ...(parsed.camA || {}) },
                    camB: { ...base.camB, ...(parsed.camB || {}) },
                    fov_mm: Number(parsed.fov_mm || 50),
                    light: { ...base.light, ...(parsed.light || {}) },
                };
            }
        } catch (_err) {}
    }
    return defaultStage3DState();
}

function saveStage3DState(node, st) {
    node._ltxStageState = st;
    const raw = st.active ? JSON.stringify(st) : "";
    setWidgetValue(node, "stage_3d_json", raw);
}

function syncShotFolding(node) {
    if (!node?.widgets) return;
    const expanded = Boolean(node._ltxShotExpanded);
    for (const wName of SHOT_CLASSIC_WIDGETS) {
        const w = node.widgets.find((item) => item?.name === wName);
        setWidgetHidden(w, !expanded);
    }
    const jsonW = node.widgets.find((item) => item?.name === "stage_3d_json");
    setWidgetHidden(jsonW, true);
    const minW = Math.max(node.size?.[0] || 1200, 1200);
    const targetH = expanded ? 655 : 455;
    if (node.size && Math.abs((node.size[1] || 0) - targetH) > 8) {
        node.setSize?.([minW, targetH]);
    }
    node.setDirtyCanvas?.(true, true);
}

function distTag(dist) {
    if (dist < 1.0) return "ECU";
    if (dist < 1.55) return "CU";
    if (dist < 2.15) return "MCU";
    if (dist < 2.8) return "MS";
    if (dist < 3.4) return "CW";
    if (dist < 4.05) return "FB";
    return "WS";
}

function azTag(az) {
    const a = wrap180Deg(az);
    const aa = Math.abs(a);
    const side = a < 0 ? "L" : "R";
    if (aa <= 20) return "Front";
    if (aa <= 65) return `3/4-${side}`;
    if (aa <= 115) return `Side-${side}`;
    if (aa <= 155) return `OTS-${side}`;
    return "Back";
}

function buildLiveShotPreviewText(node, st) {
    const fgW = node.widgets?.find((item) => item?.name === "framing_guard");
    const custW = node.widgets?.find((item) => item?.name === "custom_cinematography");
    const fgOn = fgW ? Boolean(fgW.value) : true;
    const customTxt = custW ? String(custW.value || "").trim() : "";
    const parts = [];

    if (st && st.active) {
        const dAz = wrap180Deg(st.camB.az - st.camA.az);
        const dDist = st.camB.dist - st.camA.dist;
        const dElev = st.camB.elev - st.camA.elev;
        const isStatic = Math.abs(dAz) < 6 && Math.abs(dDist) < 0.2 && Math.abs(dElev) < 6;
        const elLabel = st.camA.elev <= -8 ? "low angle" : st.camA.elev >= 12 ? "high angle" : "eye level";
        let camStr = `${distTag(st.camA.dist)} ${azTag(st.camA.az)}, ${elLabel}, ${st.fov_mm}mm`;
        if (isStatic) {
            camStr += " · Static tripod";
        } else {
            const mv = [];
            if (Math.abs(dAz) >= 6) mv.push(`orbit ${dAz > 0 ? "CW" : "CCW"}`);
            if (Math.abs(dDist) >= 0.2) mv.push(dDist < 0 ? `push-in → ${distTag(st.camB.dist)}` : `pull-out → ${distTag(st.camB.dist)}`);
            if (Math.abs(dElev) >= 6) mv.push(dElev > 0 ? "crane up" : "crane down");
            camStr += ` · ${mv.join(" + ")}`;
        }
        parts.push(camStr);
        if (st.light?.enabled) {
            const lInt = st.light.intensity < 0.45 ? "soft" : st.light.intensity < 0.9 ? "balanced" : "dramatic";
            parts.push(`${lInt} ${st.light.temp} light (Az ${Math.round(st.light.az)}° El ${Math.round(st.light.elev)}°${st.light.rim ? " + rim" : ""})`);
        }
    } else {
        const pick = (name) => {
            const w = node.widgets?.find((item) => item?.name === name);
            const v = String(w?.value || "");
            return v && !v.startsWith("Auto") ? v : "";
        };
        const classic = [
            pick("shot_size"),
            pick("camera_move"),
            pick("camera_angle"),
            pick("lens"),
            pick("light_time"),
            pick("light_direction"),
            pick("light_mood"),
        ].filter(Boolean);
        if (classic.length > 0) {
            parts.push(classic.join(", "));
        }
    }

    if (fgOn) parts.push("Framing Guard ON (headroom + no zoom drift)");
    if (customTxt) parts.push(`"${customTxt}"`);
    return parts.length > 0 ? parts.join(" | ") : "Pass-through (scene prompt untouched)";
}

function build3DStageLightWidget(node) {
    const H = 242;
    let lastDrawY = 0;
    let lastW = 1160;
    let dragMode = null; // "camA" | "camB" | "light" | null
    let hitPills = [];
    let stageGeo = null;
    let sphereGeo = null;

    const getState = () => {
        if (!node._ltxStageState) node._ltxStageState = loadStage3DState(node);
        return node._ltxStageState;
    };

    const projectStage = (azDeg, dist, elevY = 0) => {
        const g = stageGeo;
        const rad = (azDeg * Math.PI) / 180;
        const wx = Math.sin(rad) * dist;
        const wz = Math.cos(rad) * dist;
        const normR = dist / 4.6;
        // Slight perspective tilt (front closer = lower y, slightly wider)
        const persp = 1 + (wz / 9.5) * 0.22;
        const sx = g.cx + wx * g.scaleX * persp;
        const sy = g.cy + wz * g.scaleY * persp - elevY * g.scaleZ - (normR * 0);
        return { x: sx, y: sy, depth: wz };
    };

    const unprojectStage = (px, py) => {
        const g = stageGeo;
        const wz = (py - g.cy) / g.scaleY;
        const persp = Math.max(0.65, 1 + (wz / 9.5) * 0.22);
        const wx = (px - g.cx) / (g.scaleX * persp);
        const dist = Math.min(4.5, Math.max(0.6, Math.hypot(wx, wz)));
        const az = Math.round(wrap180Deg((Math.atan2(wx, wz) * 180) / Math.PI));
        return { az, dist: Math.round(dist * 100) / 100 };
    };

    const drawPill = (ctx, x, y, w, h, label, active, activeBg, activeBorder, onClick) => {
        drawRoundRect(ctx, x, y, w, h, 5);
        ctx.fillStyle = active ? activeBg : "#1e2536";
        ctx.fill();
        ctx.lineWidth = active ? 1.5 : 1;
        ctx.strokeStyle = active ? activeBorder : "#374151";
        ctx.stroke();
        ctx.fillStyle = active ? "#ffffff" : "#cbd5e1";
        ctx.font = "bold 10px sans-serif";
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(label, x + w / 2, y + h / 2 + 0.5, w - 4);
        hitPills.push({ x, y, w, h, onClick });
        return x + w + 4;
    };

    const drawStickFigure = (ctx, sx, sy, scale, fill, stroke) => {
        ctx.save();
        ctx.fillStyle = fill;
        ctx.strokeStyle = stroke;
        ctx.lineWidth = 1.4;
        // Shoulders/torso
        drawRoundRect(ctx, sx - 9 * scale, sy - 16 * scale, 18 * scale, 18 * scale, 6 * scale);
        ctx.fill();
        ctx.stroke();
        // Head
        ctx.beginPath();
        ctx.arc(sx, sy - 23 * scale, 6.2 * scale, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        // Front facing nose dot (toward +Z / bottom)
        ctx.fillStyle = "#38bdf8";
        ctx.beginPath();
        ctx.arc(sx, sy - 21 * scale, 1.8 * scale, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
    };

    const isDualMode = () => {
        const dds = findNodesByType(app.graph, "LTX25StudioDialogueDirector");
        for (const dd of dds) {
            const sw = dd.widgets?.find((item) => item?.name === "speaker_mode");
            if (sw && String(sw.value || "").startsWith("2:")) return true;
        }
        return false;
    };

    return {
        name: "__ltx25_3d_stage",
        type: "ltx25_3d_stage_console",
        value: "",
        serialize: false,
        computeSize(width) {
            return [width || 1160, H];
        },
        draw(ctx, _nd, widgetWidth, y) {
            lastDrawY = y;
            lastW = widgetWidth || 1160;
            hitPills = [];
            const st = getState();
            const padX = 10;
            const gap = 10;
            const pW = Math.max(240, (lastW - padX * 2 - gap) / 2);
            const pH = 207;
            const leftX = padX;
            const rightX = padX + pW + gap;
            const pY = y + 4;

            ctx.save();

            // ═══ LEFT PANEL: 3D VIRTUAL STAGE (CAMERA A -> B) ═══
            drawRoundRect(ctx, leftX, pY, pW, pH, 9);
            ctx.fillStyle = "#0f1522";
            ctx.fill();
            ctx.lineWidth = 1.2;
            ctx.strokeStyle = st.active ? "#10b981" : "#2f3a4f";
            ctx.stroke();

            // Header HUD
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.fillStyle = "#e2e8f0";
            ctx.font = "bold 11px sans-serif";
            ctx.fillText("🎥 3D VIRTUAL STAGE (Drag Cam A → B)", leftX + 12, pY + 15);

            const dAz = wrap180Deg(st.camB.az - st.camA.az);
            const dDist = st.camB.dist - st.camA.dist;
            const isStatic = Math.abs(dAz) < 6 && Math.abs(dDist) < 0.2;
            const hudText = st.active
                ? `${azTag(st.camA.az)} ${distTag(st.camA.dist)} → ${isStatic ? "LOCKED" : `${azTag(st.camB.az)} ${distTag(st.camB.dist)}`} · ${st.fov_mm}mm · El ${Math.round(st.camA.elev)}°`
                : "AUTO (Drag A/B or click LED)";
            ctx.textAlign = "right";
            ctx.fillStyle = st.active ? "#34d399" : "#94a3b8";
            ctx.font = "10px sans-serif";
            ctx.fillText(hudText, leftX + pW - 12, pY + 15);

            // Stage floor geometry
            const floorTop = pY + 28;
            const floorBot = pY + pH - 34;
            const stageH = floorBot - floorTop;
            stageGeo = {
                cx: leftX + pW * 0.5,
                cy: floorTop + stageH * 0.52,
                scaleX: Math.min(pW * 0.095, stageH * 0.34) * 1.15,
                scaleY: Math.min(pW * 0.068, stageH * 0.14) * 1.0,
                scaleZ: 0.25,
                left: leftX + 8,
                right: leftX + pW - 8,
                top: floorTop,
                bot: floorBot,
            };

            // Clip stage area
            ctx.save();
            drawRoundRect(ctx, leftX + 6, floorTop, pW - 12, stageH, 6);
            ctx.fillStyle = "#0b101b";
            ctx.fill();
            ctx.clip();

            // Grid lines
            ctx.strokeStyle = "rgba(100,116,139,0.22)";
            ctx.lineWidth = 1;
            for (let g = -4; g <= 4; g++) {
                // simple radial floor cross lines
                ctx.beginPath();
                ctx.moveTo(stageGeo.cx + g * stageGeo.scaleX * 0.9, floorTop);
                ctx.lineTo(stageGeo.cx + g * stageGeo.scaleX * 1.2, floorBot);
                ctx.stroke();
            }
            for (const r of [1.4, 2.4, 3.8]) {
                ctx.beginPath();
                ctx.ellipse(stageGeo.cx, stageGeo.cy, r * stageGeo.scaleX, r * stageGeo.scaleY, 0, 0, Math.PI * 2);
                ctx.strokeStyle = r === 2.4 ? "rgba(56,189,248,0.28)" : "rgba(100,116,139,0.2)";
                ctx.stroke();
                ctx.fillStyle = "rgba(148,163,184,0.6)";
                ctx.font = "9px sans-serif";
                ctx.textAlign = "left";
                ctx.fillText(r === 1.4 ? "CU" : r === 2.4 ? "MS" : "WS", stageGeo.cx + r * stageGeo.scaleX + 3, stageGeo.cy - 2);
            }

            // Subject(s) at center
            if (isDualMode()) {
                drawStickFigure(ctx, stageGeo.cx - 18, stageGeo.cy + 2, 0.95, "#334155", "#94a3b8");
                drawStickFigure(ctx, stageGeo.cx + 18, stageGeo.cy + 2, 0.95, "#334155", "#94a3b8");
            } else {
                drawStickFigure(ctx, stageGeo.cx, stageGeo.cy + 2, 1.05, "#334155", "#cbd5e1");
            }

            const pA = projectStage(st.camA.az, st.camA.dist);
            const pB = projectStage(st.camB.az, st.camB.dist);

            // FOV cone for Cam A
            const dx = stageGeo.cx - pA.x;
            const dy = stageGeo.cy - pA.y;
            const angToCenter = Math.atan2(dy, dx);
            const halfFov = ((st.fov_mm <= 28 ? 30 : st.fov_mm <= 42 ? 22 : st.fov_mm <= 65 ? 16 : 11) * Math.PI) / 180;
            const coneLen = Math.min(95, Math.hypot(dx, dy) * 0.95);
            ctx.beginPath();
            ctx.moveTo(pA.x, pA.y);
            ctx.lineTo(pA.x + Math.cos(angToCenter - halfFov) * coneLen, pA.y + Math.sin(angToCenter - halfFov) * coneLen);
            ctx.lineTo(pA.x + Math.cos(angToCenter + halfFov) * coneLen, pA.y + Math.sin(angToCenter + halfFov) * coneLen);
            ctx.closePath();
            ctx.fillStyle = st.active ? "rgba(16,185,129,0.16)" : "rgba(148,163,184,0.09)";
            ctx.fill();

            // Trajectory curve A -> B
            if (!isStatic) {
                const midAz = wrap180Deg(st.camA.az + dAz * 0.5);
                const midDist = (st.camA.dist + st.camB.dist) * 0.5 + 0.15;
                const pM = projectStage(midAz, midDist);
                ctx.beginPath();
                ctx.moveTo(pA.x, pA.y);
                ctx.quadraticCurveTo(pM.x, pM.y, pB.x, pB.y);
                ctx.strokeStyle = "#f59e0b";
                ctx.lineWidth = 2.2;
                ctx.setLineDash([5, 3]);
                ctx.stroke();
                ctx.setLineDash([]);
            }

            // Camera B handle (amber)
            ctx.beginPath();
            ctx.arc(pB.x, pB.y, isStatic ? 7 : 10, 0, Math.PI * 2);
            ctx.fillStyle = isStatic ? "rgba(245,158,11,0.45)" : "#f59e0b";
            ctx.fill();
            ctx.lineWidth = 1.8;
            ctx.strokeStyle = "#fef3c7";
            ctx.stroke();
            if (!isStatic) {
                ctx.fillStyle = "#0b101b";
                ctx.font = "bold 10px sans-serif";
                ctx.textAlign = "center";
                ctx.textBaseline = "middle";
                ctx.fillText("B", pB.x, pB.y + 0.5);
            }

            // Camera A handle (emerald)
            ctx.beginPath();
            ctx.arc(pA.x, pA.y, 11, 0, Math.PI * 2);
            ctx.fillStyle = st.active ? "#10b981" : "#475569";
            ctx.fill();
            ctx.lineWidth = 2;
            ctx.strokeStyle = st.active ? "#d1fae5" : "#cbd5e1";
            ctx.stroke();
            ctx.fillStyle = "#0b101b";
            ctx.font = "bold 10px sans-serif";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText("A", pA.x, pA.y + 0.5);

            // Compass label
            ctx.fillStyle = "rgba(148,163,184,0.55)";
            ctx.font = "9px sans-serif";
            ctx.textAlign = "center";
            ctx.fillText("BACK", stageGeo.cx, floorTop + 10);
            ctx.fillText("FRONT (0°)", stageGeo.cx, floorBot - 8);
            ctx.restore();

            // Left Bottom Toolbar Pills
            let tx = leftX + 10;
            const ty = pY + pH - 27;
            const elevOpts = [
                { l: "Low", v: -18 },
                { l: "Eye", v: 5 },
                { l: "High", v: 32 },
            ];
            for (const eo of elevOpts) {
                const act = st.active && Math.abs(st.camA.elev - eo.v) < 12;
                tx = drawPill(ctx, tx, ty, 38, 20, eo.l, act, "#0ea5e9", "#7dd3fc", () => {
                    st.active = true;
                    st.camA.elev = eo.v;
                    st.camB.elev = eo.v;
                    saveStage3DState(node, st);
                });
            }
            tx += 5;
            for (const mm of [24, 35, 50, 85]) {
                const act = st.active && st.fov_mm === mm;
                tx = drawPill(ctx, tx, ty, 42, 20, `${mm}mm`, act, "#10b981", "#6ee7b7", () => {
                    st.active = true;
                    st.fov_mm = mm;
                    saveStage3DState(node, st);
                });
            }
            tx += 5;
            tx = drawPill(ctx, tx, ty, 44, 20, "A=B", st.active && isStatic, "#d97706", "#fcd34d", () => {
                st.active = true;
                st.camB = { ...st.camA };
                saveStage3DState(node, st);
            });
            tx = drawPill(ctx, tx, ty, 48, 20, "Reset", false, "#475569", "#94a3b8", () => {
                const fresh = defaultStage3DState();
                saveStage3DState(node, fresh);
                setWidgetValue(node, "camera_move", "Auto (No Hint)");
            });
            const listsBtnX = leftX + pW - 66;
            drawPill(ctx, listsBtnX, ty, 56, 20, node._ltxShotExpanded ? "▲ Fold" : "⚙ Lists", Boolean(node._ltxShotExpanded), "#7c3aed", "#c4b5fd", () => {
                node._ltxShotExpanded = !node._ltxShotExpanded;
                syncShotFolding(node);
            });

            // ═══ RIGHT PANEL: 3D LIGHT SPHERE (DRAG KEY LIGHT) ═══
            drawRoundRect(ctx, rightX, pY, pW, pH, 9);
            ctx.fillStyle = "#0f1522";
            ctx.fill();
            ctx.lineWidth = 1.2;
            ctx.strokeStyle = st.light.enabled ? "#fbbf24" : "#2f3a4f";
            ctx.stroke();

            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.fillStyle = "#e2e8f0";
            ctx.font = "bold 11px sans-serif";
            ctx.fillText("💡 3D LIGHT SPHERE (Drag Key Light)", rightX + 12, pY + 15);

            const lPreset = LIGHT_TEMP_PRESETS.find((p) => p.key === st.light.temp) || LIGHT_TEMP_PRESETS[1];
            const intLabel = st.light.intensity < 0.45 ? "Soft" : st.light.intensity < 0.9 ? "Mid" : "Strong";
            const lHud = st.light.enabled
                ? `Az ${Math.round(st.light.az)}° · El ${Math.round(st.light.elev)}° · ${lPreset.key.toUpperCase()} · ${intLabel}${st.light.rim ? " · RIM" : ""}`
                : "LIGHT: Off (Auto)";
            ctx.textAlign = "right";
            ctx.fillStyle = st.light.enabled ? lPreset.hex : "#94a3b8";
            ctx.font = "10px sans-serif";
            ctx.fillText(lHud, rightX + pW - 12, pY + 15);

            // Sphere geometry
            const spTop = pY + 28;
            const spBot = pY + pH - 34;
            const spR = Math.min(58, (spBot - spTop) * 0.44);
            const scx = rightX + pW * 0.5;
            const scy = (spTop + spBot) * 0.5;
            sphereGeo = { cx: scx, cy: scy, r: spR };

            // Light direction unit vector (front = +Z)
            const azR = (st.light.az * Math.PI) / 180;
            const elR = (st.light.elev * Math.PI) / 180;
            const lx = Math.cos(elR) * Math.sin(azR);
            const ly = -Math.sin(elR);
            const lz = Math.cos(elR) * Math.cos(azR);

            // Subtle ambient frame
            drawRoundRect(ctx, rightX + 6, spTop, pW - 12, spBot - spTop, 6);
            ctx.fillStyle = "#0b101b";
            ctx.fill();

            // Rim halo when enabled
            if (st.light.enabled && st.light.rim) {
                const rimGrad = ctx.createRadialGradient(scx, scy, spR * 0.85, scx, scy, spR * 1.32);
                rimGrad.addColorStop(0, `rgba(${lPreset.rgb[0]},${lPreset.rgb[1]},${lPreset.rgb[2]},0.45)`);
                rimGrad.addColorStop(1, "rgba(0,0,0,0)");
                ctx.beginPath();
                ctx.arc(scx, scy, spR * 1.32, 0, Math.PI * 2);
                ctx.fillStyle = rimGrad;
                ctx.fill();
            }

            // Shaded 3D sphere
            const hx = scx + lx * spR * 0.58;
            const hy = scy + ly * spR * 0.58;
            const grad = ctx.createRadialGradient(hx, hy, spR * 0.08, scx, scy, spR * 1.05);
            if (st.light.enabled) {
                const a = Math.min(1, 0.45 + st.light.intensity * 0.5);
                grad.addColorStop(0, `rgba(${lPreset.rgb[0]},${lPreset.rgb[1]},${lPreset.rgb[2]},${a})`);
                grad.addColorStop(0.55, `rgba(${Math.round(lPreset.rgb[0] * 0.42)},${Math.round(lPreset.rgb[1] * 0.42)},${Math.round(lPreset.rgb[2] * 0.45)},0.96)`);
                grad.addColorStop(1, "#0f172a");
            } else {
                grad.addColorStop(0, "#475569");
                grad.addColorStop(0.6, "#1e293b");
                grad.addColorStop(1, "#090d16");
            }
            ctx.beginPath();
            ctx.arc(scx, scy, spR, 0, Math.PI * 2);
            ctx.fillStyle = grad;
            ctx.fill();
            ctx.lineWidth = 1.2;
            ctx.strokeStyle = st.light.enabled ? "rgba(255,255,255,0.28)" : "rgba(148,163,184,0.2)";
            ctx.stroke();

            // Latitude/longitude guide arcs
            ctx.strokeStyle = "rgba(255,255,255,0.12)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.ellipse(scx, scy, spR, spR * 0.28, 0, 0, Math.PI * 2);
            ctx.stroke();
            ctx.beginPath();
            ctx.ellipse(scx, scy, spR * 0.28, spR, 0, 0, Math.PI * 2);
            ctx.stroke();

            // Draggable Key Light orb
            const ox = scx + lx * spR * 0.96;
            const oy = scy + ly * spR * 0.96;
            const isBack = lz < 0;
            ctx.beginPath();
            ctx.arc(ox, oy, isBack ? 6 : 8.5, 0, Math.PI * 2);
            ctx.fillStyle = st.light.enabled ? lPreset.hex : "#64748b";
            ctx.globalAlpha = isBack ? 0.55 : 1.0;
            ctx.fill();
            ctx.lineWidth = isBack ? 1.5 : 2;
            ctx.strokeStyle = "#ffffff";
            if (isBack) ctx.setLineDash([2, 2]);
            ctx.stroke();
            ctx.setLineDash([]);
            ctx.globalAlpha = 1.0;

            // Orbit compass labels
            ctx.fillStyle = "rgba(148,163,184,0.55)";
            ctx.font = "9px sans-serif";
            ctx.textAlign = "center";
            ctx.fillText("L -90°", scx - spR - 26, scy + 2);
            ctx.fillText("R +90°", scx + spR + 26, scy + 2);
            ctx.fillText("TOP", scx, spTop + 10);

            // Right Bottom Toolbar Pills
            let rx = rightX + 10;
            for (const tp of LIGHT_TEMP_PRESETS) {
                const isOff = tp.key === "off";
                const act = isOff ? !st.light.enabled : st.light.enabled && st.light.temp === tp.key;
                rx = drawPill(ctx, rx, ty, isOff ? 34 : 58, 20, tp.label, act, tp.bg, tp.hex, () => {
                    if (isOff) {
                        st.light.enabled = false;
                    } else {
                        st.active = true;
                        st.light.enabled = true;
                        st.light.temp = tp.key;
                    }
                    saveStage3DState(node, st);
                });
            }
            rx += 4;
            rx = drawPill(ctx, rx, ty, 38, 20, "Rim", st.light.enabled && st.light.rim, "#0ea5e9", "#7dd3fc", () => {
                st.active = true;
                st.light.enabled = true;
                st.light.rim = !st.light.rim;
                saveStage3DState(node, st);
            });
            drawPill(ctx, rx, ty, 52, 20, `Int:${intLabel}`, st.light.enabled, "#475569", "#cbd5e1", () => {
                st.active = true;
                st.light.enabled = true;
                st.light.intensity = st.light.intensity < 0.45 ? 0.75 : st.light.intensity < 0.9 ? 1.05 : 0.35;
                saveStage3DState(node, st);
            });

            // Full-width Live Compiled Prompt Preview Strip
            const barY = pY + pH + 5;
            const barH = 22;
            const barW = lastW - padX * 2;
            drawRoundRect(ctx, leftX, barY, barW, barH, 5);
            ctx.fillStyle = "#0b111e";
            ctx.fill();
            ctx.lineWidth = 1;
            ctx.strokeStyle = st.active ? "rgba(16,185,129,0.5)" : "#2c384d";
            ctx.stroke();
            const previewStr = buildLiveShotPreviewText(node, st);
            ctx.textAlign = "left";
            ctx.textBaseline = "middle";
            ctx.font = "bold 10px sans-serif";
            ctx.fillStyle = "#38bdf8";
            ctx.fillText("📝 Preview:", leftX + 8, barY + barH / 2 + 0.5);
            ctx.font = "10px sans-serif";
            ctx.fillStyle = "#e2e8f0";
            ctx.fillText(previewStr, leftX + 74, barY + barH / 2 + 0.5, barW - 84);

            ctx.restore();
        },
        mouse(event, pos, nd) {
            const px = pos[0];
            const py = pos[1];
            const st = getState();

            if (event.type === "pointerdown") {
                for (const pill of hitPills) {
                    if (px >= pill.x && px <= pill.x + pill.w && py >= pill.y && py <= pill.y + pill.h) {
                        pill.onClick();
                        nd.setDirtyCanvas?.(true, true);
                        app.graph?.setDirtyCanvas?.(true, true);
                        return true;
                    }
                }
                if (stageGeo && px >= stageGeo.left && px <= stageGeo.right && py >= stageGeo.top && py <= stageGeo.bot) {
                    const pA = projectStage(st.camA.az, st.camA.dist);
                    const pB = projectStage(st.camB.az, st.camB.dist);
                    const dA = Math.hypot(px - pA.x, py - pA.y);
                    const dB = Math.hypot(px - pB.x, py - pB.y);
                    dragMode = dB < dA && dB < 24 ? "camB" : dA < 28 ? "camA" : dA <= dB ? "camA" : "camB";
                    const np = unprojectStage(px, py);
                    st.active = true;
                    st[dragMode].az = np.az;
                    st[dragMode].dist = np.dist;
                    saveStage3DState(nd, st);
                    nd.setDirtyCanvas?.(true, true);
                    return true;
                }
                if (sphereGeo && Math.hypot(px - sphereGeo.cx, py - sphereGeo.cy) <= sphereGeo.r + 22) {
                    dragMode = "light";
                    const nx = Math.max(-1, Math.min(1, (px - sphereGeo.cx) / sphereGeo.r));
                    const ny = Math.max(-1, Math.min(1, (py - sphereGeo.cy) / sphereGeo.r));
                    st.active = true;
                    st.light.enabled = true;
                    st.light.elev = Math.round(Math.max(-60, Math.min(80, Math.asin(-ny) * (180 / Math.PI))));
                    st.light.az = Math.round(Math.max(-120, Math.min(120, Math.asin(nx) * (180 / Math.PI) * 1.35)));
                    saveStage3DState(nd, st);
                    nd.setDirtyCanvas?.(true, true);
                    return true;
                }
                return false;
            }

            if (event.type === "pointermove" && dragMode) {
                if ((dragMode === "camA" || dragMode === "camB") && stageGeo) {
                    const np = unprojectStage(px, py);
                    st.active = true;
                    st[dragMode].az = np.az;
                    st[dragMode].dist = np.dist;
                    saveStage3DState(nd, st);
                    nd.setDirtyCanvas?.(true, true);
                    return true;
                }
                if (dragMode === "light" && sphereGeo) {
                    const nx = Math.max(-1, Math.min(1, (px - sphereGeo.cx) / sphereGeo.r));
                    const ny = Math.max(-1, Math.min(1, (py - sphereGeo.cy) / sphereGeo.r));
                    st.active = true;
                    st.light.enabled = true;
                    st.light.elev = Math.round(Math.max(-60, Math.min(80, Math.asin(-ny) * (180 / Math.PI))));
                    st.light.az = Math.round(Math.max(-120, Math.min(120, Math.asin(nx) * (180 / Math.PI) * 1.35)));
                    saveStage3DState(nd, st);
                    nd.setDirtyCanvas?.(true, true);
                    return true;
                }
            }

            if (event.type === "pointerup") {
                if (dragMode) {
                    dragMode = null;
                    saveStage3DState(nd, st);
                    nd.setDirtyCanvas?.(true, true);
                    return true;
                }
            }
            return false;
        },
    };
}


app.registerExtension({
    name: "ComfyUI.LTX25ProStudio.Cockpit",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        const origCreated = nodeType.prototype.onNodeCreated;
        const origConfigure = nodeType.prototype.onConfigure;

        if (nodeData.name === "LTX25StudioPresetDeck") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const presetW = this.widgets?.find((w) => w.name === "preset");
                if (presetW && !this._ltxPresetLedAdded) {
                    this._ltxPresetLedAdded = true;
                    const self = this;
                    const origCb = presetW.callback;
                    presetW.callback = function (...args) {
                        const out = origCb?.apply(this, args);
                        syncPresetFolding(self);
                        return out;
                    };
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_preset_led",
                        PRESET_CARDS,
                        () => getIndexByPrefix(presetW, PRESET_CARDS.length),
                        (idx) => {
                            setWidgetIndex(this, "preset", idx);
                            syncPresetFolding(self);
                        },
                        58
                    );
                    this.widgets.unshift(deck);
                    setTimeout(() => syncPresetFolding(self), 50);
                }
                return res;
            };
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                syncPresetFolding(this);
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioAutoSize") {
            const syncDurationPredictorNodes = (graph, enabled) => {
                if (!graph?._nodes) return;
                const targetMode = enabled ? 0 : 4;
                for (const n of findNodesByExactTag(graph, "[1-6]")) n.mode = targetMode;
                for (const n of findNodesByType(graph, "LTXVDurationPredictor")) n.mode = targetMode;
            };
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const aspectW = this.widgets?.find((w) => w.name === "aspect_preset");
                const durW = this.widgets?.find((w) => w.name === "duration_sec");
                const usePredW = this.widgets?.find((w) => w.name === "use_duration_predictor");
                if (usePredW && !this._ltxDurPredHooked) {
                    this._ltxDurPredHooked = true;
                    const origPredCb = usePredW.callback;
                    usePredW.callback = function (...args) {
                        const out = origPredCb?.apply(this, args);
                        syncDurationPredictorNodes(app.graph, Boolean(usePredW.value));
                        app.graph?.setDirtyCanvas?.(true, true);
                        return out;
                    };
                }
                if (aspectW && !this._ltxAutoSizeLedAdded) {
                    this._ltxAutoSizeLedAdded = true;
                    const durDeck = buildLedRowWidget(
                        this,
                        "__ltx25_dur_led",
                        DUR_CARDS,
                        () => {
                            const cur = Number(durW?.value || 5);
                            return DUR_CARDS.findIndex((c) => c.sec === cur);
                        },
                        (_idx, card) => {
                            setWidgetValue(this, "duration_sec", card.sec);
                        },
                        46
                    );
                    const aspectDeck = buildLedRowWidget(
                        this,
                        "__ltx25_aspect_led",
                        ASPECT_CARDS,
                        () => {
                            const cur = String(aspectW.value || "");
                            const idx = ASPECT_CARDS.findIndex((c) => c.value === cur);
                            return idx >= 0 ? idx : 1;
                        },
                        (_idx, card) => {
                            setWidgetValue(this, "aspect_preset", card.value);
                        },
                        52
                    );
                    this.widgets.unshift(durDeck);
                    this.widgets.unshift(aspectDeck);
                }
                return res;
            };
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                const usePredW = this.widgets?.find((w) => w.name === "use_duration_predictor");
                if (usePredW) {
                    syncDurationPredictorNodes(app.graph, Boolean(usePredW.value));
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioKeyframePrep") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const modeW = this.widgets?.find((w) => w.name === "mode");
                if (modeW && !this._ltxModeLedAdded) {
                    this._ltxModeLedAdded = true;
                    const origModeCb = modeW.callback;
                    modeW.callback = function (...args) {
                        const out = origModeCb?.apply(this, args);
                        const idx = getIndexByPrefix(modeW, MODE_CARDS.length);
                        const card = MODE_CARDS[idx];
                        if (card && !app._ltx25SyncingMode) {
                            app._ltx25SyncingMode = true;
                            try {
                                applyModeToGraph(app.graph, idx, card);
                            } finally {
                                app._ltx25SyncingMode = false;
                            }
                        }
                        return out;
                    };
                    // 8 mode cards arranged in clean 2 rows × 4 columns
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_mode_led",
                        MODE_CARDS,
                        () => getIndexByPrefix(modeW, MODE_CARDS.length),
                        (idx, card) => {
                            app._ltx25SyncingMode = true;
                            try {
                                applyModeToGraph(app.graph, idx, card);
                            } finally {
                                app._ltx25SyncingMode = false;
                            }
                        },
                        94,
                        4
                    );
                    this.widgets.unshift(deck);
                }
                return res;
            };
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                ensureIngredientRouterAlwaysActive(app.graph);
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioIngredientSheet") {
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                const lw = this.widgets?.find((w) => w?.name === "ingredients_lora");
                const vals = lw?.options?.values;
                if (lw && Array.isArray(vals) && !vals.includes(lw.value)) {
                    const match = vals.find((v) => String(v).toLowerCase().includes("ic-lora-ingredients"));
                    const fallback = match || (vals.includes("None (Disabled)") ? "None (Disabled)" : vals[0]);
                    if (fallback !== undefined) {
                        setWidgetValue(this, "ingredients_lora", fallback);
                    }
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioV2VControl") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const ctrlW = this.widgets?.find((w) => w.name === "control_type");
                const modeW = this.widgets?.find((w) => w.name === "mode");
                if (ctrlW && !this._ltxV2VLedAdded) {
                    this._ltxV2VLedAdded = true;
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_v2v_led",
                        V2V_CONTROL_CARDS,
                        () => getIndexByPrefix(ctrlW, V2V_CONTROL_CARDS.length),
                        (idx) => {
                            setWidgetIndex(this, "control_type", idx);
                            const v2vActive = String(modeW?.value || "").startsWith("8:");
                            syncV2VPreprocessors(app.graph, v2vActive);
                        },
                        52
                    );
                    this.widgets.unshift(deck);
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioShotDirector") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const moveW = this.widgets?.find((w) => w.name === "camera_move");
                if (moveW && !this._ltxShotLedAdded) {
                    this._ltxShotLedAdded = true;
                    const self = this;
                    this._ltxShotExpanded = false;
                    this._ltxStageState = loadStage3DState(this);
                    const stage3d = build3DStageLightWidget(this);
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_shot_led",
                        SHOT_MOVE_CARDS,
                        () => SHOT_MOVE_CARDS.findIndex((c) => c.value === moveW.value),
                        (_idx, card) => {
                            setWidgetValue(this, "camera_move", card.value);
                            const st = this._ltxStageState || loadStage3DState(this);
                            if (card.value === "Auto (No Hint)") {
                                st.active = false;
                                st.camA = { az: 0, dist: 2.4, elev: 5 };
                                st.camB = { az: 0, dist: 2.4, elev: 5 };
                                saveStage3DState(this, st);
                            } else if (SHOT_MOVE_PRESETS_3D[card.value]) {
                                const pre = SHOT_MOVE_PRESETS_3D[card.value];
                                st.active = true;
                                st.camA = { ...pre.camA };
                                st.camB = { ...pre.camB };
                                saveStage3DState(this, st);
                            }
                        },
                        52
                    );
                    this.widgets.unshift(stage3d);
                    this.widgets.unshift(deck);
                    setTimeout(() => syncShotFolding(self), 60);
                }
                return res;
            };
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                this._ltxStageState = loadStage3DState(this);
                syncShotFolding(this);
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioStageRouter") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const stageW = this.widgets?.find((w) => w.name === "stage_mode");
                if (stageW && !this._ltxStageLedAdded) {
                    this._ltxStageLedAdded = true;
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_stage_led",
                        STAGE_CARDS,
                        () => getIndexByPrefix(stageW, STAGE_CARDS.length),
                        (idx) => {
                            setWidgetIndex(this, "stage_mode", idx);
                            syncOutputFps(app.graph);
                        }
                    );
                    this.widgets.unshift(deck);
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioAccelRouter") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const accW = this.widgets?.find((w) => w.name === "accel_mode");
                if (accW && !this._ltxAccelLedAdded) {
                    this._ltxAccelLedAdded = true;
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_accel_led",
                        ACCEL_CARDS,
                        () => getIndexByPrefix(accW, ACCEL_CARDS.length),
                        (idx) => {
                            setWidgetIndex(this, "accel_mode", idx);
                        }
                    );
                    this.widgets.unshift(deck);
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioAudioMaster") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const audW = this.widgets?.find((w) => w.name === "audio_mode");
                if (audW && !this._ltxAudLedAdded) {
                    this._ltxAudLedAdded = true;
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_audio_led",
                        AUDIO_CARDS,
                        () => getIndexByPrefix(audW, AUDIO_CARDS.length),
                        (idx, card) => {
                            setWidgetIndex(this, "audio_mode", idx);
                            const g = app.graph;
                            const bgmMode = card.bgmOn ? 0 : 4;
                            for (const tag of ["[D-1]", "[D-2]", "[D-3]", "[D-4]", "[D-5]", "[D-6]", "[D-7]"]) {
                                for (const bn of findNodesByExactTag(g, tag)) bn.mode = bgmMode;
                            }
                            for (const extNode of findNodesByExactTag(g, "[D-8]")) {
                                extNode.mode = card.extOn ? 0 : 4;
                            }
                        }
                    );
                    this.widgets.unshift(deck);
                }
                return res;
            };
        }

        if (nodeData.name === "LTX25StudioDialogueDirector") {
            nodeType.prototype.onNodeCreated = function () {
                const res = origCreated?.apply(this, arguments);
                const spkW = this.widgets?.find((w) => w.name === "speaker_mode");
                if (spkW && !this._ltxSpkLedAdded) {
                    this._ltxSpkLedAdded = true;
                    const self = this;
                    const origCb = spkW.callback;
                    spkW.callback = function (...args) {
                        const out = origCb?.apply(this, args);
                        syncDialogueFolding(self);
                        return out;
                    };
                    const deck = buildLedRowWidget(
                        this,
                        "__ltx25_speaker_led",
                        SPEAKER_CARDS,
                        () => getIndexByPrefix(spkW, SPEAKER_CARDS.length, true),
                        (idx, card) => {
                            setWidgetIndex(this, "speaker_mode", idx);
                            if (card.minDur) {
                                for (const az of findNodesByType(app.graph, "LTX25StudioAutoSize")) {
                                    const dw = az.widgets?.find((item) => item?.name === "duration_sec");
                                    if (dw && Number(dw.value || 0) < card.minDur) {
                                        setWidgetValue(az, "duration_sec", card.minDur);
                                    }
                                }
                            }
                            if (idx === 2) {
                                for (const sd of findNodesByType(app.graph, "LTX25StudioShotDirector")) {
                                    setWidgetValue(sd, "framing_guard", true);
                                }
                            }
                            syncDialogueFolding(self);
                        }
                    );
                    this.widgets.unshift(deck);
                    setTimeout(() => syncDialogueFolding(self), 50);
                }
                return res;
            };
            nodeType.prototype.onConfigure = function () {
                const res = origConfigure?.apply(this, arguments);
                syncDialogueFolding(this);
                return res;
            };
        }
    },
    setup() {
        if (typeof app.queuePrompt === "function" && !app._ltx25CockpitGuardInstalled) {
            app._ltx25CockpitGuardInstalled = true;
            const origQueue = app.queuePrompt;
            app.queuePrompt = async function () {
                try {
                    ensureIngredientRouterAlwaysActive(app.graph);
                    syncOutputFps(app.graph);
                } catch (_err) {}
                return origQueue.apply(app, arguments);
            };
        }
    },
});
