using System;
using Unity.Burst;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Jobs;
using UnityEngine;

namespace DotRuns
{
    /// <summary>캐릭터를 이루는 파츠 하나. dx/dy는 캐릭터 기준점에서의 추가 이동(아래쪽이 +)이다.</summary>
    public struct DotPart
    {
        public int frame, palette;
        public short dx, dy;
    }

    /// <summary>
    /// 이번 자세의 그림. left/top은 기준점에서 본 왼쪽 위(아래쪽이 +)이고, 아무것도 안 보이면 width가 0이다.
    /// 픽셀은 slots의 자기 칸 앞부분에 textureWidth * textureHeight 크기로 담겨 있어 그대로 텍스처에 올리면 된다.
    /// </summary>
    public struct DotPicture
    {
        public short left, top, width, height, textureWidth, textureHeight;
        public int vertexCount;
    }

    public struct DotVertex
    {
        public Vector3 position;   // 기준점이 원점, 위쪽이 +, 1픽셀 = 1
        public Vector2 uv;
    }

    /// <summary>
    /// 바뀐 캐릭터만 골라, 파츠를 뒤에서 앞으로 겹쳐 한 장으로 그린다.
    /// 투명 여백은 두 번 뺀다. 그림은 이번 자세가 차지하는 만큼만 만들고,
    /// 화면에 칠할 사각형은 BandHeight줄마다 좌우 끝에 맞춰 자른다.
    /// 캐릭터마다 다른 스레드에서 돌 수 있다. changed에 같은 번호를 두 번 넣으면 안 된다.
    /// </summary>
    [BurstCompile(CompileSynchronously = true)]
    public unsafe struct DrawCharactersJob : IJobParallelFor
    {
        public const int BandHeight = 8;
        const int SizeStep = 16;   // 텍스처를 돌려쓸 수 있게 크기 종류를 줄인다

        [ReadOnly] public NativeArray<byte> runs;
        [ReadOnly] public NativeArray<DotFrame> frames;
        [ReadOnly] public NativeArray<uint> palettes;
        [ReadOnly] public NativeArray<DotPart> parts;   // 캐릭터당 partCount개씩, 뒤 → 앞
        [ReadOnly] public NativeArray<int> changed;     // 이번에 다시 그릴 캐릭터 번호
        public int partCount;

        /// <summary>가장 큰 자세까지 들어가는 범위와 그 왼쪽 위에서 본 기준점. 벗어난 부분은 잘린다.</summary>
        public int slotWidth, slotHeight, anchorX, anchorY;

        [NativeDisableParallelForRestriction] public NativeArray<uint> slots;           // 캐릭터당 SlotPixels
        [NativeDisableParallelForRestriction] public NativeArray<DotVertex> vertices;   // 캐릭터당 SlotVertices
        [NativeDisableParallelForRestriction] public NativeArray<DotPicture> pictures;  // 캐릭터당 1

        public static int SlotPixels(int slotWidth, int slotHeight) => TextureSize(slotWidth) * TextureSize(slotHeight);
        public static int SlotVertices(int slotHeight) => (slotHeight + BandHeight - 1) / BandHeight * 4;
        static int TextureSize(int size) => (size + SizeStep - 1) / SizeStep * SizeStep;

        public void Execute(int i)
        {
            int character = changed[i];

            // 프레임은 이미 여백이 잘려 있으므로, 크기만 합쳐 보면 이번 자세의 범위가 나온다.
            int left = slotWidth, top = slotHeight, right = 0, bottom = 0;
            for (int p = 0; p < partCount; p++)
            {
                DotPart part = parts[character * partCount + p];
                DotFrame f = frames[part.frame];
                if (f.width == 0) continue;
                int x = anchorX + part.dx + f.left, y = anchorY + part.dy + f.top;
                left = Math.Min(left, x); right = Math.Max(right, x + f.width);
                top = Math.Min(top, y); bottom = Math.Max(bottom, y + f.height);
            }
            left = Math.Max(left, 0); right = Math.Min(right, slotWidth);
            top = Math.Max(top, 0); bottom = Math.Min(bottom, slotHeight);
            if (left >= right || top >= bottom) { pictures[character] = default; return; }

            int width = right - left, height = bottom - top;
            int stride = TextureSize(width), rows = TextureSize(height);
            uint* pixels = (uint*)slots.GetUnsafePtr() + (long)character * SlotPixels(slotWidth, slotHeight);
            UnsafeUtility.MemClear(pixels, (long)stride * rows * sizeof(uint));

            byte* run = (byte*)runs.GetUnsafeReadOnlyPtr();
            uint* palette = (uint*)palettes.GetUnsafeReadOnlyPtr();
            uint* topRow = pixels + (height - 1) * stride;   // 유니티 텍스처는 아랫줄이 먼저다
            for (int p = 0; p < partCount; p++)
            {
                DotPart part = parts[character * partCount + p];
                DotFrame f = frames[part.frame];
                DotRun.Draw(run + f.runStart, f.width, f.height, palette + part.palette * 256,
                            topRow, -stride, width, height,
                            anchorX + part.dx + f.left - left, anchorY + part.dy + f.top - top);
            }

            var picture = new DotPicture
            {
                left = (short)(left - anchorX), top = (short)(top - anchorY),
                width = (short)width, height = (short)height,
                textureWidth = (short)stride, textureHeight = (short)rows
            };
            DotVertex* v = (DotVertex*)vertices.GetUnsafePtr() + (long)character * SlotVertices(slotHeight);
            for (int y = 0; y < height; y += BandHeight)
            {
                int end = Math.Min(y + BandHeight, height);
                int a = width, b = 0;
                for (int r = y; r < end; r++)
                {
                    uint* row = topRow - r * stride;
                    int x = 0;
                    while (x < a && row[x] == 0) x++;
                    a = x;
                    x = width;
                    while (x > b && row[x - 1] == 0) x--;
                    b = x;
                }
                if (a >= b) continue;
                Corner(v++, picture, a, end); Corner(v++, picture, a, y);
                Corner(v++, picture, b, y); Corner(v++, picture, b, end);
                picture.vertexCount += 4;
            }
            pictures[character] = picture;
        }

        static void Corner(DotVertex* v, in DotPicture p, int x, int y)
        {
            v->position = new Vector3(p.left + x, -(p.top + y), 0);
            v->uv = new Vector2(x / (float)p.textureWidth, (p.height - y) / (float)p.textureHeight);
        }
    }
}
