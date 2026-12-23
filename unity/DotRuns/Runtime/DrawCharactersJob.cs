using Unity.Burst;
using Unity.Collections;
using Unity.Collections.LowLevel.Unsafe;
using Unity.Jobs;

namespace DotRuns
{
    /// <summary>캐릭터를 이루는 파츠 하나. dx/dy는 캐릭터 기준점에서의 추가 이동(아래쪽이 +)이다.</summary>
    public struct DotPart
    {
        public int frame, palette;
        public short dx, dy;
    }

    /// <summary>
    /// 바뀐 캐릭터만 골라, 파츠를 뒤에서 앞으로 겹쳐 자기 칸(slot)에 한 장으로 그린다.
    /// 칸끼리 겹치지 않으므로 캐릭터마다 다른 스레드에서 돌 수 있다. changed에 같은 번호를 두 번 넣으면 안 된다.
    /// </summary>
    [BurstCompile(CompileSynchronously = true)]
    public unsafe struct DrawCharactersJob : IJobParallelFor
    {
        [ReadOnly] public NativeArray<byte> runs;
        [ReadOnly] public NativeArray<DotFrame> frames;
        [ReadOnly] public NativeArray<uint> palettes;
        [ReadOnly] public NativeArray<DotPart> parts;   // 캐릭터당 partCount개씩, 뒤 → 앞
        [ReadOnly] public NativeArray<int> changed;     // 이번에 다시 그릴 캐릭터 번호
        public int partCount;
        public int slotWidth, slotHeight, anchorX, anchorY;   // 칸 왼쪽 위에서 본 기준점

        [NativeDisableParallelForRestriction] public NativeArray<uint> slots;   // 캐릭터당 slotWidth * slotHeight

        public void Execute(int i)
        {
            int character = changed[i];
            int size = slotWidth * slotHeight;
            uint* slot = (uint*)slots.GetUnsafePtr() + (long)character * size;
            UnsafeUtility.MemClear(slot, (long)size * sizeof(uint));

            byte* run = (byte*)runs.GetUnsafeReadOnlyPtr();
            uint* palette = (uint*)palettes.GetUnsafeReadOnlyPtr();
            uint* topRow = slot + (slotHeight - 1) * slotWidth;   // 유니티 텍스처는 아랫줄이 먼저다
            for (int p = 0; p < partCount; p++)
            {
                DotPart part = parts[character * partCount + p];
                DotFrame f = frames[part.frame];
                DotRun.Draw(run + f.runStart, f.width, f.height, palette + part.palette * 256,
                            topRow, -slotWidth, slotWidth, slotHeight,
                            anchorX + part.dx + f.left, anchorY + part.dy + f.top);
            }
        }
    }
}
