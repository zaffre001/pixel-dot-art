namespace DotRuns
{
    /// <summary>
    /// 푸는 것이 곧 그리는 것인 스프라이트 형식.
    ///
    /// 한 줄은 토큰의 나열이고, 너비를 다 채우면 다음 줄로 넘어간다. 좌표는 순서로 알 수 있으니 저장하지 않는다.
    ///   토큰 1바이트 = 종류(상위 2비트) | 길이-1(하위 6비트)
    ///   Skip: 투명 n칸.  Copy: 뒤따르는 색 번호 n개를 찍는다.  Fill: 뒤따르는 색 번호 1개로 n칸을 칠한다.
    /// 색 번호 0은 투명이고, 팔레트 색은 알파를 미리 곱한 RGBA32(리틀 엔디언)이다.
    /// </summary>
    public static class DotRun
    {
        public const int Skip = 0, Copy = 1, Fill = 2;
        public const int MaxLength = 64;

        /// <summary>
        /// 프레임 하나를 dst 위에 겹쳐 그린다. (x0, y0)은 프레임 왼쪽 위가 놓일 자리이고, dst 밖은 잘린다.
        /// stride가 음수면 아래에서 위로 쓴다(유니티 텍스처의 줄 순서).
        /// </summary>
        public static unsafe void Draw(byte* runs, int width, int height, uint* palette,
                                       uint* dst, int stride, int dstWidth, int dstHeight, int x0, int y0)
        {
            for (int y = 0; y < height; y++)
            {
                int dy = y0 + y;
                if (dy >= dstHeight) return;
                bool visible = dy >= 0;
                uint* row = dst + (visible ? dy : 0) * stride;

                int x = x0, end = x0 + width;
                while (x < end)
                {
                    int token = *runs++;
                    int kind = token >> 6;
                    int next = x + (token & 63) + 1;
                    if (kind != Skip)
                    {
                        int a = x > 0 ? x : 0;
                        int b = next < dstWidth ? next : dstWidth;
                        if (!visible) b = a;

                        if (kind == Copy)
                        {
                            for (int i = a; i < b; i++)
                            {
                                uint c = palette[runs[i - x]];
                                row[i] = c >= 0xFF000000u ? c : Over(c, row[i]);
                            }
                            runs += next - x;
                        }
                        else
                        {
                            uint c = palette[*runs++];
                            if (c >= 0xFF000000u)
                                for (int i = a; i < b; i++) row[i] = c;
                            else
                                for (int i = a; i < b; i++) row[i] = Over(c, row[i]);
                        }
                    }
                    x = next;
                }
            }
        }

        /// <summary>알파를 미리 곱한 색 s를 d 위에 겹친다.</summary>
        public static uint Over(uint s, uint d)
        {
            uint keep = 255 - (s >> 24);
            uint rb = (d & 0x00FF00FFu) * keep + 0x00800080u;
            uint ga = ((d >> 8) & 0x00FF00FFu) * keep + 0x00800080u;
            rb = ((rb + ((rb >> 8) & 0x00FF00FFu)) >> 8) & 0x00FF00FFu;
            ga = (ga + ((ga >> 8) & 0x00FF00FFu)) & 0xFF00FF00u;
            return s + (rb | ga);
        }

        public static uint Premultiply(uint c)
        {
            uint a = c >> 24;
            uint r = ((c & 255) * a + 127) / 255;
            uint g = ((c >> 8 & 255) * a + 127) / 255;
            uint b = ((c >> 16 & 255) * a + 127) / 255;
            return r | g << 8 | b << 16 | a << 24;
        }
    }
}
