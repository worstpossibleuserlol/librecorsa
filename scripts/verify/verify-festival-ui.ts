import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";

const root = resolve(process.cwd());
const titleMenu = readFileSync(resolve(root, "src/components/menu/TitleMenu.tsx"), "utf8");
const globalStyles = readFileSync(resolve(root, "src/app/globals.css"), "utf8");

assert.ok(titleMenu.includes('const FESTIVAL_UI_STORAGE_KEY = "bugesera.mobile.ui.theme"'), "TitleMenu shares the Android hub theme preference key");
assert.ok(titleMenu.includes('toggleAttribute("data-festival-ui", enabled)'), "TitleMenu restores the saved theme on mount");
assert.ok(titleMenu.includes('toggleAttribute("data-festival-ui", next)'), "TitleMenu applies the selected theme immediately");
assert.ok(titleMenu.includes('aria-pressed={festivalUi}'), "Theme switch exposes its pressed state to assistive technology");
assert.ok(titleMenu.includes("FESTIVAL UI · ON"), "Theme switch has a clear enabled label");

assert.ok(globalStyles.includes("html[data-festival-ui] {"), "Festival palette is gated behind the opt-in theme attribute");
assert.ok(globalStyles.includes("--color-lc-volt: #ff7836;"), "Festival orange is defined as the action colour");
assert.ok(globalStyles.includes("--color-lc-cyan: #79e3d3;"), "Aqua is defined as the information accent");
assert.ok(globalStyles.includes("html[data-festival-ui] [data-title-menu] [data-rail-id]"), "Festival styling is scoped to the simulator menu");
assert.ok(globalStyles.includes("prefers-reduced-motion: reduce"), "Festival menu transitions respect reduced-motion preferences");

console.log("Festival UI preference, accessible toggle, scoped colour tokens and reduced-motion rules verified.");
