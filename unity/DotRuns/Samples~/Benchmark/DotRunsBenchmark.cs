using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using Unity.Collections;
using Unity.Jobs;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace DotRuns.Benchmark
{
    /// <summary>빈 씬의 빈 오브젝트에 붙여 폰에 빌드한다. 결과는 화면과 로그([DotRuns])에 나온다.</summary>
    public sealed class DotRunsBenchmark : MonoBehaviour
    {
        enum Mode { Canvas, Trimmed, Runs }
        static readonly string[] ModeNames = { "캔버스 여러 장", "여백 자른 여러 장", "런으로 한 장" };
        static readonly int[] CharacterCounts = { 16, 64, 128 };

        [Tooltip("내 파츠 PNG. 확장자를 .bytes로 바꿔 뒤 → 앞 순서로 넣는다. 캔버스 크기가 모두 같아야 한다.")]
        public TextAsset[] customParts = new TextAsset[0];
        [Tooltip("내 파츠 캔버스에서의 기준점. 왼쪽 위가 (0,0), 오른쪽 아래가 (1,1)")]
        public Vector2 customAnchor = new Vector2(0.5f, 1f);
        public float animationFps = 12;

        const int Warmup = 10, Samples = 120, ViewHeight = 360;

        readonly List<BenchmarkSet> sets = new List<BenchmarkSet>();
        readonly List<UnityEngine.Object> created = new List<UnityEngine.Object>();
        readonly FrameTiming[] timing = new FrameTiming[1];
        Material material;
        string cpuReport = "", liveReport = "";
        bool ready;

        BenchmarkSet set;
        Mode mode = Mode.Runs;
        int countIndex = 1, count;
        GameObject stage;
        Transform[] partTransforms;
        Texture2D[] slotTextures;
        int[] ticks;
        NativeArray<DotPart> parts;
        NativeArray<int> changed;
        NativeArray<uint> slots;

        float modeStart, windowStart;
        int windowFrames;
        double workSum, workMax, frameMax, gpuSum;

        IEnumerator Start()
        {
            Application.targetFrameRate = 60;
            QualitySettings.vSyncCount = 0;
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            material = new Material(Resources.Load<Shader>("DotRuns/DotRunsPremultiplied"));
            var cam = Camera.main;
            if (cam == null) cam = new GameObject("Camera") { tag = "MainCamera" }.AddComponent<Camera>();
            cam.transform.position = new Vector3(0, 0, -10);
            cam.orthographic = true;
            cam.orthographicSize = ViewHeight / 2f;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.2f, 0.22f, 0.28f);

            sets.Add(new BenchmarkSet("예제 도트", BenchmarkSet.Examples()));
            sets.Add(new BenchmarkSet("가혹 조건", BenchmarkSet.Stress()));
            if (customParts.Length > 0) sets.Add(new BenchmarkSet("내 파츠", CustomSources()));

            foreach (var s in sets) yield return MeasurePreparation(s);
            Show(sets[sets.Count - 1]);
            ready = true;
        }

        List<BenchmarkSet.Source> CustomSources()
        {
            var list = new List<BenchmarkSet.Source>();
            foreach (var asset in customParts)
            {
                var s = BenchmarkSet.FromPng(asset.bytes);
                if (list.Count > 0 && (s.width != list[0].width || s.height != list[0].height))
                    throw new InvalidOperationException($"{asset.name}: 파츠의 캔버스 크기가 서로 다릅니다.");
                s.anchorX = Mathf.RoundToInt(s.width * customAnchor.x);
                s.anchorY = Mathf.RoundToInt(s.height * customAnchor.y);
                list.Add(s);
            }
            return list;
        }

        // ---- 1. 처음 보는 동작 하나를 준비하는 시간 (끊김) ----

        IEnumerator MeasurePreparation(BenchmarkSet s)
        {
            bool match = s.PicturesMatch();
            var canvasDecode = new List<double>(); var canvasUpload = new List<double>();
            var runsDraw = new List<double>(); var runsUpload = new List<double>();
            var oneParts = new NativeArray<DotPart>(s.partCount, Allocator.Persistent);
            var oneChanged = new NativeArray<int>(1, Allocator.Persistent);
            var oneSlot = new NativeArray<uint>(s.slotWidth * s.slotHeight, Allocator.Persistent);
            var texture = BenchmarkSet.NewTexture(s.slotWidth, s.slotHeight);
            try
            {
                for (int i = 0; i < Warmup + Samples; i++)
                {
                    long t0 = Stopwatch.GetTimestamp();
                    s.DecodeCanvases();
                    long t1 = Stopwatch.GetTimestamp();
                    s.UploadCanvases();
                    long t2 = Stopwatch.GetTimestamp();
                    s.SetParts(oneParts, 0, i);
                    s.NewDrawJob(oneParts, oneChanged, oneSlot).Run(1);
                    long t3 = Stopwatch.GetTimestamp();
                    texture.SetPixelData(oneSlot, 0);
                    texture.Apply(false, false);
                    long t4 = Stopwatch.GetTimestamp();
                    if (i >= Warmup)
                    {
                        canvasDecode.Add(Ms(t1 - t0)); canvasUpload.Add(Ms(t2 - t1));
                        runsDraw.Add(Ms(t3 - t2)); runsUpload.Add(Ms(t4 - t3));
                    }
                    if (i % 4 == 3) yield return null;
                }
            }
            finally
            {
                oneParts.Dispose(); oneChanged.Dispose(); oneSlot.Dispose();
                Destroy(texture);
            }
            string report =
                $"[{s.name}] 파츠 {s.partCount}개, 그림 일치: {(match ? "예" : "아니오 (결과를 믿지 마세요)")}\n" +
                $"  캔버스: 해제 {Stats(canvasDecode)} + 업로드 {Stats(canvasUpload)}, {s.CanvasBytes / 1024f:F0}KB\n" +
                $"  런: 그리기 {Stats(runsDraw)} + 업로드 {Stats(runsUpload)}, 칸 {4f * s.slotWidth * s.slotHeight / 1024:F0}KB, 저장 {s.RunBytes / 1024f:F1}KB\n";
            cpuReport += report;
            Debug.Log("[DotRuns] " + report);
        }

        static double Ms(long ticks) => ticks * 1000.0 / Stopwatch.Frequency;

        static string Stats(List<double> values)
        {
            var sorted = values.OrderBy(v => v).ToArray();
            return $"{sorted[sorted.Length / 2]:F3}ms (최악 {sorted[sorted.Length - 1]:F3})";
        }

        // ---- 2. 계속 그리는 부하 (발열) ----

        void Show(BenchmarkSet next)
        {
            Clear();
            set = next;
            count = CharacterCounts[countIndex];
            int slotSize = set.slotWidth * set.slotHeight;
            parts = new NativeArray<DotPart>(count * set.partCount, Allocator.Persistent);
            changed = new NativeArray<int>(count, Allocator.Persistent);
            slots = new NativeArray<uint>(count * slotSize, Allocator.Persistent);
            ticks = Enumerable.Repeat(-1, count).ToArray();
            stage = new GameObject("Stage");

            var random = new System.Random(3);
            int halfWidth = ViewHeight / 2 * Screen.width / Screen.height;
            var positions = Enumerable.Range(0, count)
                .Select(_ => new Vector3(random.Next(-halfWidth, halfWidth), random.Next(-ViewHeight / 2, ViewHeight / 4), 0))
                .OrderByDescending(p => p.y).ToArray();   // 위쪽(뒤)부터 그린다

            if (mode == Mode.Runs)
            {
                slotTextures = new Texture2D[count];
                for (int c = 0; c < count; c++)
                {
                    slotTextures[c] = Track(BenchmarkSet.NewTexture(set.slotWidth, set.slotHeight));
                    var rect = new Rect(0, 0, set.slotWidth, set.slotHeight);
                    NewRenderer(slotTextures[c], rect, set.slotAnchorX, set.slotAnchorY, positions[c], c);
                }
            }
            else
            {
                partTransforms = new Transform[count * set.partCount];
                for (int p = 0; p < set.partCount; p++)
                {
                    // 두 방식은 같은 텍스처를 쓰고, 화면에 칠하는 사각형 크기만 다르다.
                    DotFrame f = set.frames[p];
                    bool trim = mode == Mode.Trimmed && f.width > 0;
                    int left = trim ? f.left : -set.canvasAnchorX, top = trim ? f.top : -set.canvasAnchorY;
                    int w = trim ? f.width : set.canvasWidth, h = trim ? f.height : set.canvasHeight;
                    var rect = new Rect(set.canvasAnchorX + left, set.canvasHeight - set.canvasAnchorY - top - h, w, h);
                    Sprite sprite = null;
                    for (int c = 0; c < count; c++)
                    {
                        var r = NewRenderer(set.canvasTextures[p], rect, -left, -top, positions[c], c * set.partCount + p, sprite);
                        sprite = r.sprite;
                        partTransforms[c * set.partCount + p] = r.transform;
                    }
                }
            }
            modeStart = Time.realtimeSinceStartup;
            ResetWindow();
        }

        SpriteRenderer NewRenderer(Texture2D texture, Rect rect, int anchorX, int anchorY, Vector3 position, int order, Sprite sprite = null)
        {
            if (sprite == null)
                sprite = Track(Sprite.Create(texture, rect, new Vector2(anchorX / rect.width, 1 - anchorY / rect.height), 1, 0, SpriteMeshType.FullRect));
            var r = new GameObject("Dot").AddComponent<SpriteRenderer>();
            r.transform.SetParent(stage.transform, false);
            r.transform.localPosition = position;
            r.sharedMaterial = material;
            r.sprite = sprite;
            r.sortingOrder = order;
            return r;
        }

        T Track<T>(T o) where T : UnityEngine.Object { created.Add(o); return o; }

        void Update()
        {
            if (!ready) return;
            long start = Stopwatch.GetTimestamp();

            // 캐릭터마다 박자를 어긋나게 해서, 다시 그리는 일이 한 프레임에 몰리지 않게 한다.
            int n = 0;
            for (int c = 0; c < count; c++)
            {
                int tick = Mathf.FloorToInt(Time.time * animationFps + c / (float)count);
                if (tick == ticks[c]) continue;
                if (mode == Mode.Runs) { set.SetParts(parts, c, tick); changed[n++] = c; }
                else
                    for (int p = 0; p < set.partCount; p++)
                    {
                        int move = BenchmarkSet.Bob(p, tick) - (ticks[c] < 0 ? 0 : BenchmarkSet.Bob(p, ticks[c]));
                        if (move != 0) partTransforms[c * set.partCount + p].localPosition += Vector3.down * move;
                    }
                ticks[c] = tick;
            }
            if (n > 0)
            {
                set.NewDrawJob(parts, changed, slots).Schedule(n, 1).Complete();
                int size = set.slotWidth * set.slotHeight;
                for (int i = 0; i < n; i++)
                {
                    Texture2D texture = slotTextures[changed[i]];
                    texture.SetPixelData(slots.GetSubArray(changed[i] * size, size), 0);
                    texture.Apply(false, false);
                }
            }
            Record(Ms(Stopwatch.GetTimestamp() - start));
        }

        void Record(double work)
        {
            FrameTimingManager.CaptureFrameTimings();
            if (Time.realtimeSinceStartup - modeStart < 1) { ResetWindow(); return; }   // 방식을 바꾸는 순간의 끊김은 뺀다
            if (FrameTimingManager.GetLatestTimings(1, timing) > 0) gpuSum += timing[0].gpuFrameTime;
            windowFrames++;
            workSum += work;
            workMax = Math.Max(workMax, work);
            frameMax = Math.Max(frameMax, Time.unscaledDeltaTime * 1000);
            float now = Time.realtimeSinceStartup, elapsed = now - windowStart;
            if (elapsed < 2) return;

            string gpu = gpuSum > 0 ? $"{gpuSum / windowFrames:F2}ms" : "측정 안 됨 (README 참고)";
            var total = TimeSpan.FromSeconds(now - modeStart);
            liveReport = $"[{set.name} / {ModeNames[(int)mode]} / {count}명] {total:mm\\:ss} 경과\n" +
                         $"  {windowFrames / elapsed:F1}fps, 가장 느린 프레임 {frameMax:F1}ms, GPU {gpu}\n" +
                         $"  애니메이션 갱신(CPU) 평균 {workSum / windowFrames:F2}ms, 최악 {workMax:F2}ms";
            Debug.Log("[DotRuns] " + liveReport);
            ResetWindow();
        }

        void ResetWindow()
        {
            windowStart = Time.realtimeSinceStartup;
            windowFrames = 0;
            workSum = workMax = frameMax = gpuSum = 0;
        }

        void OnGUI()
        {
            float scale = Mathf.Max(1, Mathf.Min(Screen.width, Screen.height) / 400f);
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1));
            GUILayout.Label(ready ? cpuReport : cpuReport + "측정 중...");
            if (!ready) return;
            GUILayout.BeginHorizontal();
            foreach (var s in sets)
                if (GUILayout.Button(s.name, GUILayout.Height(32))) Show(s);
            if (GUILayout.Button($"{count}명", GUILayout.Height(32)))
            {
                countIndex = (countIndex + 1) % CharacterCounts.Length;
                Show(set);
            }
            GUILayout.EndHorizontal();
            GUILayout.BeginHorizontal();
            for (int m = 0; m < ModeNames.Length; m++)
                if (GUILayout.Button(ModeNames[m], GUILayout.Height(32))) { mode = (Mode)m; Show(set); }
            GUILayout.EndHorizontal();
            GUILayout.Label(liveReport);
        }

        void Clear()
        {
            if (stage != null) Destroy(stage);
            foreach (var o in created) Destroy(o);
            created.Clear();
            if (parts.IsCreated) parts.Dispose();
            if (changed.IsCreated) changed.Dispose();
            if (slots.IsCreated) slots.Dispose();
        }

        void OnDestroy()
        {
            ready = false;
            Clear();
            foreach (var s in sets) s.Dispose();
            if (material != null) Destroy(material);
        }
    }
}
