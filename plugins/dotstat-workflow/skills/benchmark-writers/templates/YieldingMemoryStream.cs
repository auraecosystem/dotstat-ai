namespace DotStatServices.Test.Benchmarks._Generated
{
    // Wraps a MemoryStream but forces every WriteAsync to genuinely yield (Task.Yield) before
    // completing, instead of finishing synchronously like a plain MemoryStream does. This stands in
    // for a real Kestrel response stream, where an async write can actually cross into the
    // kernel/scheduler rather than complete inline. A plain MemoryStream hides the exact kind of
    // overhead most writer changes in this codebase touch (StreamWriter/Utf8JsonWriter async write
    // paths invoked once per row vs once per batch), because MemoryStream.WriteAsync always
    // completes synchronously - always benchmark through this, not a raw MemoryStream.
    internal class YieldingMemoryStream(Stream inner) : Stream
    {
        public override bool CanRead => false;
        public override bool CanSeek => false;
        public override bool CanWrite => true;
        public override long Length => inner.Length;
        public override long Position { get => inner.Position; set => throw new NotSupportedException(); }

        public override async ValueTask WriteAsync(ReadOnlyMemory<byte> buffer, CancellationToken cancellationToken = default)
        {
            await Task.Yield();
            await inner.WriteAsync(buffer, cancellationToken);
        }

        public override Task WriteAsync(byte[] buffer, int offset, int count, CancellationToken cancellationToken) =>
            WriteAsync(new ReadOnlyMemory<byte>(buffer, offset, count), cancellationToken).AsTask();

        public override void Write(byte[] buffer, int offset, int count) => throw new InvalidOperationException(
            "Synchronous operations are disallowed. Call WriteAsync instead.");

        public override void Flush() => inner.Flush();
        public override Task FlushAsync(CancellationToken cancellationToken) => inner.FlushAsync(cancellationToken);
        public override long Seek(long offset, SeekOrigin origin) => throw new NotSupportedException();
        public override void SetLength(long value) => throw new NotSupportedException();
        public override int Read(byte[] buffer, int offset, int count) => throw new NotSupportedException();
    }
}
