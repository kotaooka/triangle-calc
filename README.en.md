<div align="center">

<img src="icons/icon-512.png" width="112" alt="">

<h1>Triangle Calculator (triangle-calc)</h1>

<p><b>A web tool that finds the remaining sides and angles, the area and more from side lengths, angles or coordinates.</b><br>
It also converts right-triangle slope and taper. Drag a vertex in the figure and the values change to match the shape.</p>

<p>
<a href="https://kotaooka.github.io/triangle-calc/en/"><b>Open the web app</b></a> ·
<a href="https://kotaooka.github.io/qc-workbench/en/"><b>QC Workbench</b></a> ·
<a href="#features"><b>Features</b></a> ·
<a href="#verification"><b>Verification</b></a> ·
<a href="README.md" lang="ja"><b>日本語</b></a>
</p>

<p>
<a href="https://github.com/kotaooka/triangle-calc/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/kotaooka/triangle-calc/test.yml?branch=main&style=flat&label=tests" alt="tests"></a>
<img src="https://img.shields.io/badge/PWA-offline-1d5c96?style=flat" alt="PWA offline">
<a href="LICENSE"><img src="https://img.shields.io/github/license/kotaooka/triangle-calc?style=flat&color=1d5c96" alt="License"></a>
</p>

<p>
<img src="docs/screenshots/en-general.png" width="800" alt="Any triangle tab: a triangle solved from two sides and the included angle">
</p>

</div>

- No installation needed: open it in your browser.
- **Your data and files never leave this device.** All calculations run in your browser.
- The fonts (BIZ UDPGothic, IBM Plex Mono) are loaded from Google Fonts, so opening the page connects to Google's servers.
- Your inputs are saved in this browser and restored the next time you open it.
- Once opened, it **works offline**. You can also add it to your phone or PC as an app.

## Features

Values you enter appear in black, and calculated values in red. Empty fields show the calculated value in light text. Copy results (for Excel) copies the results in a form you can paste straight into Excel.

### Any triangle

Enter three known values out of sides a, b, c and angles A, B, C (side a is opposite angle A). Include at least one side.

| What you enter | How it is solved |
|---|---|
| Three sides (SSS) | Angles from the law of cosines |
| Two sides and the included angle (SAS) | The third side from the law of cosines |
| One side and two angles (ASA, AAS) | Angle sum of 180° and the law of sines |
| Two sides and a non-included angle (SSA) | Law of sines. **When two triangles fit (the ambiguous case), both are shown and you can switch between them** |

It also gives the area, the perimeter, the height to each side, the medians, and the radii of the circumcircle and the incircle.

### Right triangle and slope

Enter two of base x, height y, hypotenuse r, angle θ (between the base and the hypotenuse) and slope % (y ÷ x, rise over run) to get the rest, sin, cos and tan, the slope ratio (1 : n) and the area. You can enter the slope instead of θ.

**Taper**: from three of large diameter D, small diameter d, length L and the taper angle (included angle), it gives the rest, the half angle and the taper ratio (1 : x).

<p>
<img src="docs/screenshots/en-right.png" width="560" alt="Right triangle and slope tab">
<img src="docs/screenshots/en-mobile.png" width="220" alt="Phone screen (dark)">
</p>

### Coordinates

- **Two points**: ΔX, ΔY, distance, direction angle (counterclockwise from the +X direction, 0 to 360°) and slope
- **Three points**: the length of each side, the angle at each point, the area (from the coordinates), the direction angles, and the point order (clockwise or counterclockwise)

![Coordinates tab](docs/screenshots/en-coord.png)

### Drag the figure

Drag a vertex ○ and the fields you filled in are rewritten to match the new shape, and the other values are recalculated. Values are rounded to a convenient step for the size of the figure (0.1 for sides of about 100, and 0.1° for angles).

- Any triangle: all three vertices can be moved. When two solutions exist, the one closer to the dragged shape is chosen
- Right triangle: the vertex at the right angle changes the base, and the other vertex changes the base and the height (the vertex at θ stays fixed)
- Coordinates: the X and Y of the point change directly

### Entering angles

Angles can be entered as 35, 35.5, 35°30′, 35°30′15″, 35 30 15 (degrees, minutes and seconds separated by spaces) or 35度30分15秒. Results also show degrees-minutes-seconds (DMS) and radians.

## Calculation definitions

Angles A, B and C are opposite sides a, b and c.

| Item | Formula |
|---|---|
| Law of cosines | a² = b² + c² − 2bc·cos A (angles from three sides, and the third side from two sides and the included angle) |
| Law of sines | a ÷ sin A = b ÷ sin B = c ÷ sin C = 2R (R is the circumradius) |
| Area | S = ½·b·c·sin A. From coordinates, ½ of the absolute value of the cross product of two side vectors |
| Inradius | r = 2S ÷ (a + b + c) |
| Height | hₐ = 2S ÷ a |
| Median | mₐ = ½·√(2b² + 2c² − a²) |
| Slope | y ÷ x × 100 %. The ratio is 1 : (x ÷ y) |
| Taper | Taper angle (included angle) = 2·atan((D − d) ÷ 2L). The taper ratio (D − d) ÷ L is shown as 1 : L ÷ (D − d) |

## Notes on use

- When there are too few or too many values, the screen tells you how many are needed. Extra values can contradict each other, so enter only the values you know
- You can change the number of decimal places shown in the field at the bottom of the page (calculations use double-precision floating point; only the display is rounded)
- On a phone, the page does not scroll while your finger is on the figure. Touch outside the figure to scroll

## Verification

The calculations are implemented without external libraries and come with tests (`node tests/test.js`, run by GitHub Actions on every push; all 105 checks pass).

- Known values such as the 3-4-5 right triangle and the equilateral triangle
- Cross-checks between methods (the three sides solved from two sides and the included angle are solved again from the three sides and the angles must match; the area from ½bc sin A is compared with Heron's formula, and so on)
- Two solutions, one solution, exactly a right angle, and no solution for two sides and a non-included angle, and detection of input errors
- Taper (such as a 1/50 taper pin), reading angles and carrying in degrees-minutes-seconds, and angles and area from coordinates
- English version: every Japanese string on the page and in the scripts has a translation, the generated English page is in sync with the Japanese page, no Japanese is left in the English page, the placeholders match, and error messages from the calculation are translated

## For developers

File structure, tests and publishing steps are in [docs/development.md](docs/development.md) (in Japanese).

## License

[MIT License](LICENSE)
