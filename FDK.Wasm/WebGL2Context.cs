using System.Runtime.InteropServices;
using Silk.NET.Core.Contexts;

namespace FDK;

/// <summary>
/// Real WebGL2 / OpenGL ES 3.0 IGLContext backed by Emscripten 3.1.56
/// (native/webgl2_bridge.c: otk_webgl2_init / otk_gl_get_proc_address).
/// </summary>
public sealed class WebGL2Context : IGLContext {
    [DllImport("webgl2_bridge", EntryPoint = "otk_webgl2_init")]
    private static extern int NativeInit(string canvasSelector, int antialias, int alpha);

    [DllImport("webgl2_bridge", EntryPoint = "otk_webgl2_make_current")]
    private static extern int NativeMakeCurrent();

    [DllImport("webgl2_bridge", EntryPoint = "otk_webgl2_get_handle")]
    private static extern int NativeGetHandle();

    [DllImport("webgl2_bridge", EntryPoint = "otk_webgl2_destroy")]
    private static extern void NativeDestroy();

    [DllImport("webgl2_bridge", EntryPoint = "otk_gl_get_proc_address")]
    private static extern IntPtr NativeGetProcAddress(string name);

    public nint Handle { get; private set; }
    public IGLContextSource? Source => null;
    public bool IsCurrent { get; private set; }

    public WebGL2Context(string canvasSelector = "#canvas", bool antialias = true, bool alpha = false) {
        int ctx = NativeInit(canvasSelector, antialias ? 1 : 0, alpha ? 1 : 0);
        if (ctx <= 0) {
            throw new InvalidOperationException($"Failed to initialize WebGL2 context on '{canvasSelector}' (code={ctx}).");
        }
        Handle = (nint)ctx;
        IsCurrent = true;
    }

    public nint GetProcAddress(string proc, int? slot = null) {
        var addr = NativeGetProcAddress(proc);
        if (addr == 0) Console.WriteLine("[gl-null] " + proc);
        return addr;
    }

    public bool TryGetProcAddress(string proc, out nint addr, int? slot = null) {
        addr = NativeGetProcAddress(proc);
        if (addr == 0) Console.WriteLine("[gl-null] " + proc);
        return addr != 0;
    }

    public void SwapInterval(int interval) {
        // Browser VSync is governed by requestAnimationFrame
    }

    public void SwapBuffers() {
        // WebGL2 swaps automatically at end of requestAnimationFrame callback
    }

    public void MakeCurrent() {
        NativeMakeCurrent();
        IsCurrent = true;
    }

    public void Clear() {
        IsCurrent = false;
    }

    public void Dispose() {
        if (Handle != 0) {
            NativeDestroy();
            Handle = 0;
            IsCurrent = false;
        }
    }
}
