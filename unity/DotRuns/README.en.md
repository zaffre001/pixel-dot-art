# Dot Runs

[한국어](README.md)

A Unity package that stores pixel-art characters as **runs of color measured from an anchor point**, and has a Burst job decode them straight into one picture per character. It targets characters built from many layered parts, cutting both the decode-and-upload step (hitches) and the number of overlapping quads (draw calls).

Storage is at most one 8-bit color index per pixel. RGBA32 is used only for the one picture currently on screen, because each part has its own palette and the merged result cannot be expressed as a single index.

The job removes transparent padding. It skips transparent pixels inside parts, makes the picture only as large as the current pose, and trims the on-screen quads to the left and right edges every 8 rows.

## Measuring on a phone

Requires Unity 2021.3+ and Burst 1.8+.

1. Package Manager → **+** → **Add package from disk** → `package.json` in this folder
2. In the same window, open the **Samples** tab and import `Benchmark`
3. In an empty scene, add `DotRunsBenchmark` to an empty object
4. For GPU time, enable Player Settings → Other Settings → **Frame Timing Stats**
5. Build to the phone with **IL2CPP and Development Build off** (do not trust numbers from the editor)

To use your own parts, rename the PNGs to `.bytes` and add them to `Custom Parts`, back to front. All canvases must be the same size, and each part can hold 255 colors plus transparent. The on-screen labels are in Korean.

### Hitches: the numbers at the top

Time to get one never-seen pose on screen. **캔버스** (canvas) is zlib inflate → restore to RGBA32 with padding → upload every part. **런** (runs) is draw directly → upload one picture. Both use Burst, and upload covers main-thread time only. If it does not say `그림 일치: 예` (pictures match: yes), do not trust the numbers. `칠하는 픽셀` (filled pixels) is how many pixels the GPU processes for the default pose, at source size.

### Heat: the buttons below

| Mode | Quads per character | Meaning |
|---|---|---|
| 캔버스 여러 장 (canvases) | one per part | also fills the transparent padding |
| 여백 자른 여러 장 (trimmed) | one per part | the baseline if your game already trims padding |
| 런으로 한 장 (runs) | 1 | redrawn only when the pose changes |

Unplug the charger and run each mode for 10 minutes, letting the phone cool to the same temperature in between. On Android, read the battery temperature over wireless debugging (units of 0.1°C).

```bash
adb shell dumpsys battery | grep temperature
```

Results also go to the log.

```bash
adb logcat -s Unity | grep -A 3 DotRuns
```

## Using it in a game

- `DotEncoder` turns RGBA pictures into frames. Run it at build time and ship only the resulting arrays.
- `DrawCharactersJob` redraws only the characters listed in `changed` and outputs both the picture (`slots`) and quads with the padding removed (`vertices`). Make `slotWidth/Height` large enough for the biggest pose; what a smaller pose leaves unused is neither uploaded nor filled. See `PictureView.cs` in the sample for putting it on screen.
- To recolor, change only `DotPart.palette`. Colors are premultiplied, so draw with `Blend One OneMinusSrcAlpha`.
- The benchmark uses one small texture per character, so there is one draw call per character. To go lower, gather them into a shared atlas with `Graphics.CopyTexture`.

## Limits

- It does not reduce the GPU cost of large translucent effects. Gather those separately and draw them at a lower resolution.
- The picture is split into bands of quads, so rotating a character to an angle may show seams between them.
- The gain shrinks for art whose color changes on every pixel. The sample's `가혹 조건` (stress) set is that case.
- Translucent parts are merged before reaching the screen, so they can differ from separate drawing by 1-2 (out of 255) per channel.
