using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using Unity.Burst;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Jobs;
using UnityEngine;

namespace DotRuns.Benchmark
{
    /// <summary>비교 대상: 색 번호를 투명 여백까지 되살린 RGBA32 캔버스로 푼다.</summary>
    [BurstCompile(CompileSynchronously = true)]
    unsafe struct RestoreCanvasJob : IJob
    {
        [ReadOnly] public NativeArray<byte> index;
        [ReadOnly] public NativeArray<uint> palettes;
        public int palette, width, height, x0, y0, canvasWidth, canvasHeight;
        public NativeArray<uint> canvas;

        public void Execute()
        {
            uint* dst = (uint*)canvas.GetUnsafePtr();
            uint* colors = (uint*)palettes.GetUnsafeReadOnlyPtr() + palette * 256;
            byte* src = (byte*)index.GetUnsafeReadOnlyPtr();
            UnsafeUtility.MemClear(dst, (long)canvas.Length * sizeof(uint));
            for (int y = 0; y < height; y++)
            {
                uint* row = dst + (canvasHeight - 1 - y0 - y) * canvasWidth + x0;
                for (int x = 0; x < width; x++) row[x] = colors[src[y * width + x]];
            }
        }
    }

    /// <summary>파츠 묶음 하나를 두 방식(런 / 압축된 색 번호 + 캔버스)으로 준비해 둔다.</summary>
    sealed class BenchmarkSet : IDisposable
    {
        /// <summary>위에서 아래 순서의 RGBA 그림과, 그 안에서의 기준점</summary>
        public struct Source
        {
            public uint[] rgba;
            public int width, height, anchorX, anchorY;
        }

        public readonly string name;
        public readonly int partCount;
        public readonly DotFrame[] frames;
        public readonly int slotWidth, slotHeight, slotAnchorX, slotAnchorY;
        public readonly int canvasWidth, canvasHeight, canvasAnchorX, canvasAnchorY;
        public readonly Texture2D[] canvasTextures;
        public NativeArray<byte> runs;
        public NativeArray<DotFrame> nativeFrames;
        public NativeArray<uint> palettes;

        /// <summary>공격 흉내: 맨 앞 파츠가 12틱 중 2틱 동안 옆으로 뻗어, 자세에 따라 캐릭터 크기가 달라진다.</summary>
        const int Reach = 60;

        readonly byte[][] compressedIndex;
        readonly byte[] inflated;
        readonly NativeArray<byte>[] index;
        readonly NativeArray<uint>[] canvases;

        public BenchmarkSet(string name, IList<Source> sources)
        {
            this.name = name;
            partCount = sources.Count;
            var encoder = new DotEncoder();
            foreach (var s in sources)
                encoder.AddFrame(s.rgba, s.width, s.height, s.anchorX, s.anchorY, encoder.AddPalette());
            frames = encoder.Frames.ToArray();
            runs = new NativeArray<byte>(encoder.Runs.ToArray(), Allocator.Persistent);
            nativeFrames = new NativeArray<DotFrame>(frames, Allocator.Persistent);
            palettes = new NativeArray<uint>(encoder.Palettes.ToArray(), Allocator.Persistent);

            int left = int.MaxValue, top = int.MaxValue, right = int.MinValue, bottom = int.MinValue, largest = 1;
            foreach (var f in frames)
            {
                left = Math.Min(left, f.left); right = Math.Max(right, f.left + f.width);
                top = Math.Min(top, f.top); bottom = Math.Max(bottom, f.top + f.height);
                largest = Math.Max(largest, f.width * f.height);
            }
            bottom++;   // 애니메이션 흉내로 파츠가 1픽셀 내려간다
            right = Math.Max(right, frames[partCount - 1].left + Reach + frames[partCount - 1].width);
            slotWidth = right - left; slotHeight = bottom - top;
            slotAnchorX = -left; slotAnchorY = -top;
            canvasWidth = Math.Max(256, slotWidth); canvasHeight = Math.Max(256, slotHeight);
            canvasAnchorX = slotAnchorX + (canvasWidth - slotWidth) / 2;
            canvasAnchorY = slotAnchorY + (canvasHeight - slotHeight) / 2;

            inflated = new byte[largest];
            compressedIndex = new byte[partCount][];
            index = new NativeArray<byte>[partCount];
            canvases = new NativeArray<uint>[partCount];
            canvasTextures = new Texture2D[partCount];
            for (int p = 0; p < partCount; p++)
            {
                compressedIndex[p] = Deflate(TrimmedIndex(sources[p], frames[p], encoder.Palettes, p));
                index[p] = new NativeArray<byte>(frames[p].width * frames[p].height, Allocator.Persistent);
                canvases[p] = new NativeArray<uint>(canvasWidth * canvasHeight, Allocator.Persistent);
                canvasTextures[p] = NewTexture(canvasWidth, canvasHeight);
            }
            DecodeCanvases();
            UploadCanvases();
        }

        public long RunBytes => runs.Length;
        public long CanvasBytes => 4L * canvasWidth * canvasHeight * partCount;

        public static Texture2D NewTexture(int width, int height) =>
            new Texture2D(width, height, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point, wrapMode = TextureWrapMode.Clamp };

        public void DecodeCanvases()
        {
            for (int p = 0; p < partCount; p++)
            {
                DotFrame f = frames[p];
                int size = f.width * f.height;
                using (var stream = new DeflateStream(new MemoryStream(compressedIndex[p]), CompressionMode.Decompress))
                    for (int n = 0; n < size;)
                    {
                        int got = stream.Read(inflated, n, size - n);
                        if (got == 0) throw new EndOfStreamException();
                        n += got;
                    }
                NativeArray<byte>.Copy(inflated, 0, index[p], 0, size);
                new RestoreCanvasJob
                {
                    index = index[p], palettes = palettes, palette = p, width = f.width, height = f.height,
                    x0 = canvasAnchorX + f.left, y0 = canvasAnchorY + f.top,
                    canvasWidth = canvasWidth, canvasHeight = canvasHeight, canvas = canvases[p]
                }.Run();
            }
        }

        public void UploadCanvases()
        {
            for (int p = 0; p < partCount; p++)
            {
                canvasTextures[p].SetPixelData(canvases[p], 0);
                canvasTextures[p].Apply(false, false);
            }
        }

        /// <summary>캐릭터 count명을 런으로 그리는 데 필요한 배열을 만들어 잡에 담는다. 다 쓰면 DisposeJob을 부른다.</summary>
        public DrawCharactersJob NewDrawJob(int count) =>
            new DrawCharactersJob
            {
                runs = runs, frames = nativeFrames, palettes = palettes, partCount = partCount,
                slotWidth = slotWidth, slotHeight = slotHeight, anchorX = slotAnchorX, anchorY = slotAnchorY,
                parts = new NativeArray<DotPart>(count * partCount, Allocator.Persistent),
                changed = new NativeArray<int>(count, Allocator.Persistent),
                slots = new NativeArray<uint>(count * DrawCharactersJob.SlotPixels(slotWidth, slotHeight), Allocator.Persistent),
                vertices = new NativeArray<DotVertex>(count * DrawCharactersJob.SlotVertices(slotHeight), Allocator.Persistent),
                pictures = new NativeArray<DotPicture>(count, Allocator.Persistent)
            };

        public static void DisposeJob(DrawCharactersJob job)
        {
            job.parts.Dispose(); job.changed.Dispose(); job.slots.Dispose(); job.vertices.Dispose(); job.pictures.Dispose();
        }

        /// <summary>애니메이션 흉내: 홀수 번째 파츠는 한 틱마다 1픽셀씩 오르내린다.</summary>
        public static int MoveDown(int part, int tick) => part & tick & 1;
        public int MoveRight(int part, int tick) => part == partCount - 1 && tick % 12 >= 10 ? Reach : 0;

        public void SetParts(NativeArray<DotPart> parts, int character, int tick)
        {
            for (int p = 0; p < partCount; p++)
                parts[character * partCount + p] = new DotPart
                {
                    frame = p, palette = p, dx = (short)MoveRight(p, tick), dy = (short)MoveDown(p, tick)
                };
        }

        public static NativeArray<uint> Pixels(in DrawCharactersJob job, int character)
        {
            DotPicture picture = job.pictures[character];
            return job.slots.GetSubArray(character * DrawCharactersJob.SlotPixels(job.slotWidth, job.slotHeight),
                                         picture.textureWidth * picture.textureHeight);
        }

        /// <summary>캔버스들을 차례로 겹친 그림과 런으로 그린 그림이 한 픽셀도 다르지 않은지 확인한다.</summary>
        public bool PicturesMatch()
        {
            DrawCharactersJob job = NewDrawJob(1);
            try
            {
                foreach (int tick in new[] { 0, 1, 10, 11 })
                {
                    SetParts(job.parts, 0, tick);
                    job.Run(1);
                    DotPicture picture = job.pictures[0];
                    for (int y = 0; y < slotHeight; y++)
                        for (int x = 0; x < slotWidth; x++)
                        {
                            uint expected = 0;
                            for (int p = 0; p < partCount; p++)
                            {
                                int cx = x - MoveRight(p, tick) - slotAnchorX + canvasAnchorX;
                                int cy = y - MoveDown(p, tick) - slotAnchorY + canvasAnchorY;
                                if (cx >= 0 && cy >= 0)
                                    expected = DotRun.Over(canvases[p][(canvasHeight - 1 - cy) * canvasWidth + cx], expected);
                            }
                            int px = x - slotAnchorX - picture.left, py = y - slotAnchorY - picture.top;
                            bool inside = px >= 0 && py >= 0 && px < picture.width && py < picture.height;
                            uint actual = inside ? job.slots[(picture.height - 1 - py) * picture.textureWidth + px] : 0;
                            if (actual != expected) return false;
                        }
                }
                return true;
            }
            finally { DisposeJob(job); }
        }

        /// <summary>기본 자세에서 GPU가 칠하는 픽셀 수(원본 크기 기준): 캔버스, 여백 자름, 런</summary>
        public (int canvas, int trimmed, int runs) FilledPixels()
        {
            DrawCharactersJob job = NewDrawJob(1);
            SetParts(job.parts, 0, 0);
            job.Run(1);
            float area = 0;
            for (int v = 0; v < job.pictures[0].vertexCount; v += 4)
            {
                Vector3 a = job.vertices[v].position, b = job.vertices[v + 2].position;
                area += (b.x - a.x) * (b.y - a.y);
            }
            DisposeJob(job);
            int trimmed = 0;
            foreach (var f in frames) trimmed += f.width * f.height;
            return (canvasWidth * canvasHeight * partCount, trimmed, Mathf.RoundToInt(area));
        }

        public void Dispose()
        {
            runs.Dispose(); nativeFrames.Dispose(); palettes.Dispose();
            for (int p = 0; p < partCount; p++)
            {
                index[p].Dispose(); canvases[p].Dispose();
                UnityEngine.Object.Destroy(canvasTextures[p]);
            }
        }

        static byte[] TrimmedIndex(Source s, DotFrame f, List<uint> palettes, int palette)
        {
            var lookup = new Dictionary<uint, byte>();
            for (int i = 1; i < 256; i++)
            {
                uint c = palettes[palette * 256 + i];
                if (c != 0) lookup[c] = (byte)i;
            }
            var result = new byte[f.width * f.height];
            for (int y = 0; y < f.height; y++)
                for (int x = 0; x < f.width; x++)
                {
                    uint c = s.rgba[(s.anchorY + f.top + y) * s.width + s.anchorX + f.left + x];
                    if (c >> 24 != 0) result[y * f.width + x] = lookup[DotRun.Premultiply(c)];
                }
            return result;
        }

        static byte[] Deflate(byte[] data)
        {
            var memory = new MemoryStream();
            using (var stream = new DeflateStream(memory, System.IO.Compression.CompressionLevel.Optimal))
                stream.Write(data, 0, data.Length);
            return memory.ToArray();
        }

        // ---- 재료 ----

        static readonly string[] ExampleNames = { "knight", "slime", "chest", "potion", "mushroom", "apple" };

        /// <summary>이 저장소의 예제 도트를 조금씩 어긋나게 겹친 파츠 12개. 작고 불투명하며 색이 적다.</summary>
        public static List<Source> Examples()
        {
            var random = new System.Random(7);
            var list = new List<Source>();
            for (int p = 0; p < 12; p++)
            {
                string file = "DotRuns/" + ExampleNames[p % ExampleNames.Length];
                Source s = FromPng(Resources.Load<TextAsset>(file).bytes);
                s.anchorX = s.width / 2 + random.Next(-20, 21);
                s.anchorY = s.height + random.Next(-20, 21);
                list.Add(s);
            }
            return list;
        }

        /// <summary>런에 가장 불리한 재료: 100x120, 픽셀마다 색이 바뀌는 255색, 다섯 중 하나는 반투명.</summary>
        public static List<Source> Stress()
        {
            const int w = 100, h = 120;
            var random = new System.Random(11);
            var list = new List<Source>();
            for (int p = 0; p < 12; p++)
            {
                var rgba = new uint[w * h];
                for (int y = 0; y < h; y++)
                    for (int x = 0; x < w; x++)
                    {
                        float ex = (x - w / 2f) / (w / 2f), ey = (y - h / 2f) / (h / 2f);
                        if (ex * ex + ey * ey > 1) continue;
                        uint k = (uint)random.Next(1, 256);
                        rgba[y * w + x] = k | (255 - k) << 8 | (uint)(p * 20) << 16 | (k % 5 == 0 ? 128u : 255u) << 24;
                    }
                list.Add(new Source { rgba = rgba, width = w, height = h, anchorX = w / 2 + random.Next(-20, 21), anchorY = h + random.Next(-20, 21) });
            }
            return list;
        }

        public static Source FromPng(byte[] png)
        {
            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            if (!texture.LoadImage(png)) throw new InvalidDataException("PNG를 읽지 못했습니다.");
            int w = texture.width, h = texture.height;
            Color32[] pixels = texture.GetPixels32();
            UnityEngine.Object.Destroy(texture);
            var rgba = new uint[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    Color32 c = pixels[(h - 1 - y) * w + x];
                    rgba[y * w + x] = c.r | (uint)c.g << 8 | (uint)c.b << 16 | (uint)c.a << 24;
                }
            return new Source { rgba = rgba, width = w, height = h, anchorX = w / 2, anchorY = h };
        }
    }
}
