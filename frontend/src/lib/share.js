import html2canvas from "html2canvas";
import { slug } from "./rabe";

const download = (blob, name) => {
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = name;
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 3000);
};

const drawStamp = (canvas, s) => {
  const ctx = canvas.getContext("2d");
  ctx.save();
  ctx.translate(s * 300, s * 636);
  ctx.rotate((-9 * Math.PI) / 180);
  ctx.globalAlpha = 0.9;
  ctx.strokeStyle = "#D2261E";
  ctx.fillStyle = "#D2261E";
  ctx.lineWidth = 3.5 * s;
  ctx.strokeRect(-74 * s, -22 * s, 148 * s, 44 * s);
  ctx.lineWidth = 1.2 * s;
  ctx.strokeRect(-80 * s, -28 * s, 160 * s, 56 * s);
  ctx.font = `${26 * s}px "Rozha One"`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText("NOTED", -12 * s, 3 * s);
  ctx.lineWidth = 3.5 * s;
  ctx.lineCap = "round";
  ctx.beginPath();
  ctx.moveTo(40 * s, 0);
  ctx.lineTo(48 * s, 9 * s);
  ctx.lineTo(62 * s, -12 * s);
  ctx.stroke();
  ctx.restore();
};

export async function shareCard(el, dream) {
  await document.fonts.ready;
  await Promise.all([
    document.fonts.load('400 20px "Kalam"'),
    document.fonts.load('700 20px "Kalam"'),
    document.fonts.load('400 30px "Rozha One"'),
  ]);
  const s = 1080 / 405;
  const canvas = await html2canvas(el, { scale: s, width: 405, height: 720, backgroundColor: "#8B7355", logging: false, scrollX: 0, scrollY: 0 });
  drawStamp(canvas, s);
  const blob = await new Promise((r) => canvas.toBlob(r, "image/png"));
  const name = `rabe-gaiter-${slug(dream) || "panna"}.png`;
  const file = new File([blob], name, { type: "image/png" });
  const mobile = window.matchMedia("(pointer: coarse)").matches;
  if (mobile && navigator.canShare?.({ files: [file] })) {
    try {
      await navigator.share({ files: [file], title: "rabe gaiter" });
      return "shared";
    } catch (err) {
      if (err?.name === "AbortError") return "aborted";
    }
  }
  download(blob, name);
  return "downloaded";
}
