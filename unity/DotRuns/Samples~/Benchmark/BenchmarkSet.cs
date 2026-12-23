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

        public DrawCharactersJob NewDrawJob(NativeArray<DotPart> parts, NativeArray<int> changed, NativeArray<uint> slots) =>
            new DrawCharactersJob
            {
                runs = runs, frames = nativeFrames, palettes = palettes, parts = parts, changed = changed, slots = slots,
                partCount = partCount, slotWidth = slotWidth, slotHeight = slotHeight,
                anchorX = slotAnchorX, anchorY = slotAnchorY
            };

        /// <summary>애니메이션 흉내: 홀수 번째 파츠가 한 틱마다 1픽셀씩 오르내린다.</summary>
        public static int Bob(int part, int tick) => part & tick & 1;

        public void SetParts(NativeArray<DotPart> parts, int character, int tick)
        {
            for (int p = 0; p < partCount; p++)
                parts[character * partCount + p] = new DotPart { frame = p, palette = p, dy = (short)Bob(p, tick) };
        }

        /// <summary>캔버스들을 차례로 겹친 그림과 런으로 그린 칸이 한 픽셀도 다르지 않은지 확인한다.</summary>
        public bool PicturesMatch()
        {
            using var parts = new NativeArray<DotPart>(partCount, Allocator.TempJob);
            using var changed = new NativeArray<int>(1, Allocator.TempJob);
            using var slot = new NativeArray<uint>(slotWidth * slotHeight, Allocator.TempJob);
            for (int tick = 0; tick < 2; tick++)
            {
                SetParts(parts, 0, tick);
                NewDrawJob(parts, changed, slot).Run(1);
                for (int y = 0; y < slotHeight; y++)
                    for (int x = 0; x < slotWidth; x++)
                    {
                        uint expected = 0;
                        for (int p = 0; p < partCount; p++)
                        {
                            int cx = x - slotAnchorX + canvasAnchorX, cy = y - Bob(p, tick) - slotAnchorY + canvasAnchorY;
                            if (cy >= 0)
                                expected = DotRun.Over(canvases[p][(canvasHeight - 1 - cy) * canvasWidth + cx], expected);
                        }
                        if (slot[(slotHeight - 1 - y) * slotWidth + x] != expected) return false;
                    }
            }
            return true;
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
