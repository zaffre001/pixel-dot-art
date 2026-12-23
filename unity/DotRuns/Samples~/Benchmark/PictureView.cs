using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace DotRuns.Benchmark
{
    /// <summary>크기가 같은 텍스처를 캐릭터끼리 돌려쓴다. 자세가 바뀔 때마다 새로 만들지 않기 위한 것이다.</summary>
    sealed class TexturePool : IDisposable
    {
        readonly Dictionary<int, Queue<Texture2D>> free = new Dictionary<int, Queue<Texture2D>>();
        readonly List<Texture2D> all = new List<Texture2D>();

        public Texture2D Get(int width, int height)
        {
            if (free.TryGetValue(width << 16 | height, out var queue) && queue.Count > 0) return queue.Dequeue();
            all.Add(BenchmarkSet.NewTexture(width, height));
            return all[all.Count - 1];
        }

        public void Release(Texture2D texture)
        {
            int key = texture.width << 16 | texture.height;
            if (!free.TryGetValue(key, out var queue)) free.Add(key, queue = new Queue<Texture2D>());
            queue.Enqueue(texture);
        }

        public void Dispose()
        {
            foreach (var texture in all) UnityEngine.Object.Destroy(texture);
        }
    }

    /// <summary>잡이 만든 그림 한 장과 여백을 뺀 메시를 화면에 낸다.</summary>
    sealed class PictureView : IDisposable
    {
        const MeshUpdateFlags Quick = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices;
        static readonly int MainTex = Shader.PropertyToID("_MainTex");

        readonly GameObject gameObject;
        readonly Mesh mesh = new Mesh();
        readonly MeshRenderer renderer;
        readonly MaterialPropertyBlock properties = new MaterialPropertyBlock();
        readonly Bounds bounds;
        Texture2D texture;

        public PictureView(GameObject gameObject, Material material, BenchmarkSet set, int order)
        {
            this.gameObject = gameObject;
            int vertexCount = DrawCharactersJob.SlotVertices(set.slotHeight);
            var indices = new ushort[vertexCount / 4 * 6];
            for (int quad = 0; quad < vertexCount / 4; quad++)
            {
                int i = quad * 6, v = quad * 4;
                indices[i] = indices[i + 3] = (ushort)v;
                indices[i + 1] = (ushort)(v + 1);
                indices[i + 2] = indices[i + 4] = (ushort)(v + 2);
                indices[i + 5] = (ushort)(v + 3);
            }
            mesh.MarkDynamic();
            mesh.SetVertexBufferParams(vertexCount,
                new VertexAttributeDescriptor(VertexAttribute.Position, VertexAttributeFormat.Float32, 3),
                new VertexAttributeDescriptor(VertexAttribute.TexCoord0, VertexAttributeFormat.Float32, 2));
            mesh.SetIndexBufferParams(indices.Length, IndexFormat.UInt16);
            mesh.SetIndexBufferData(indices, 0, 0, indices.Length, Quick);
            bounds = new Bounds(
                new Vector3(set.slotWidth / 2f - set.slotAnchorX, set.slotAnchorY - set.slotHeight / 2f, 0),
                new Vector3(set.slotWidth, set.slotHeight, 1));

            gameObject.AddComponent<MeshFilter>().sharedMesh = mesh;
            renderer = gameObject.AddComponent<MeshRenderer>();
            renderer.sharedMaterial = material;
            renderer.sortingOrder = order;
            renderer.enabled = false;
        }

        public void Show(in DrawCharactersJob job, int character, TexturePool pool)
        {
            DotPicture picture = job.pictures[character];
            renderer.enabled = picture.vertexCount > 0;
            if (picture.vertexCount == 0) return;

            // 새 텍스처를 먼저 받고 옛것을 돌려준다. 가장 오래전에 쓴 것부터 돌려쓰므로 GPU가 읽는 중인 것을 덮어쓸 일이 적다.
            Texture2D next = pool.Get(picture.textureWidth, picture.textureHeight);
            if (texture != null) pool.Release(texture);
            texture = next;
            texture.SetPixelData(BenchmarkSet.Pixels(job, character), 0);
            texture.Apply(false, false);
            properties.SetTexture(MainTex, texture);
            renderer.SetPropertyBlock(properties);

            int start = character * DrawCharactersJob.SlotVertices(job.slotHeight);
            mesh.SetVertexBufferData(job.vertices, start, 0, picture.vertexCount, 0, Quick);
            mesh.SetSubMesh(0, new SubMeshDescriptor(0, picture.vertexCount / 4 * 6) { bounds = bounds }, Quick);
            mesh.bounds = bounds;
        }

        public void Dispose()
        {
            UnityEngine.Object.Destroy(mesh);
            UnityEngine.Object.Destroy(gameObject);
        }
    }
}
