using System;
using System.Collections.Generic;

namespace DotRuns
{
    /// <summary>프레임 하나. left/top은 기준점에서 본 왼쪽 위 좌표이고, 아래쪽이 +이다.</summary>
    public struct DotFrame
    {
        public int runStart, runLength;
        public short left, top, width, height;
    }

    /// <summary>
    /// RGBA 그림을 DotRun 형식으로 바꾼다. 실행 중이 아니라 빌드할 때 쓰는 것이 목적이다.
    /// 팔레트는 항상 256칸이라 paletteId * 256이 시작 위치다. 같은 그림에 다른 팔레트를 주면 염색이 된다.
    /// </summary>
    public sealed class DotEncoder
    {
        public readonly List<byte> Runs = new List<byte>();
        public readonly List<DotFrame> Frames = new List<DotFrame>();
        public readonly List<uint> Palettes = new List<uint>();
        readonly List<Dictionary<uint, byte>> lookups = new List<Dictionary<uint, byte>>();

        public int AddPalette()
        {
            lookups.Add(new Dictionary<uint, byte>());
            Palettes.AddRange(new uint[256]);
            return lookups.Count - 1;
        }

        /// <param name="rgba">위에서 아래 순서의 일반(알파를 곱하지 않은) RGBA32 픽셀</param>
        /// <returns>프레임 번호</returns>
        public int AddFrame(uint[] rgba, int width, int height, int anchorX, int anchorY, int paletteId)
        {
            int x0 = width, y0 = height, x1 = 0, y1 = 0;
            for (int y = 0; y < height; y++)
                for (int x = 0; x < width; x++)
                    if (rgba[y * width + x] >> 24 != 0)
                    {
                        x0 = Math.Min(x0, x); x1 = Math.Max(x1, x + 1);
                        y0 = Math.Min(y0, y); y1 = Math.Max(y1, y + 1);
                    }
            if (x1 == 0) { x0 = y0 = 0; }

            // 색이 넘치면 반쪽짜리 프레임이 남지 않도록, 색 번호를 모두 구한 뒤에 저장한다.
            int w = x1 - x0, h = y1 - y0;
            var index = new byte[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                    index[y * w + x] = IndexOf(rgba[(y0 + y) * width + x0 + x], paletteId);

            int start = Runs.Count;
            for (int y = 0; y < h; y++) EncodeRow(index, y * w, w);
            Frames.Add(new DotFrame
            {
                runStart = start, runLength = Runs.Count - start,
                left = checked((short)(x0 - anchorX)), top = checked((short)(y0 - anchorY)),
                width = checked((short)w), height = checked((short)h)
            });
            return Frames.Count - 1;
        }

        byte IndexOf(uint color, int paletteId)
        {
            if (color >> 24 == 0) return 0;
            uint c = DotRun.Premultiply(color);
            var lookup = lookups[paletteId];
            if (lookup.TryGetValue(c, out byte i)) return i;
            if (lookup.Count == 255)
                throw new InvalidOperationException(
                    "팔레트 하나에 255색(+투명)까지만 들어갑니다. 색을 줄이거나 이펙트를 다른 레이어로 나누세요.");
            i = (byte)(lookup.Count + 1);
            lookup.Add(c, i);
            Palettes[paletteId * 256 + i] = c;
            return i;
        }

        void EncodeRow(byte[] index, int row, int width)
        {
            int x = 0;
            while (x < width)
            {
                int same = SameLength(index, row, x, width);
                if (index[row + x] == 0)
                {
                    Token(DotRun.Skip, same);
                    x += same;
                }
                else if (same >= 3)
                {
                    Token(DotRun.Fill, same);
                    Runs.Add(index[row + x]);
                    x += same;
                }
                else
                {
                    int n = 0;
                    while (x + n < width && n < DotRun.MaxLength && index[row + x + n] != 0
                           && SameLength(index, row, x + n, width) < 3) n++;
                    Token(DotRun.Copy, n);
                    for (int i = 0; i < n; i++) Runs.Add(index[row + x + i]);
                    x += n;
                }
            }
        }

        static int SameLength(byte[] index, int row, int x, int width)
        {
            int n = 1;
            while (x + n < width && n < DotRun.MaxLength && index[row + x + n] == index[row + x]) n++;
            return n;
        }

        void Token(int kind, int length) => Runs.Add((byte)(kind << 6 | (length - 1)));
    }
}
