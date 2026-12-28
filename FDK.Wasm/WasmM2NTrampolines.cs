using System.Runtime.InteropServices;

namespace FDK;

/// <summary>
/// Registers native calling-convention signatures with .NET 10 browser-wasm's
/// ManagedToNativeGenerator so Silk.NET.OpenGLES dynamic calli/pinvoke trampolines
/// (e.g. glClearColor -> VFFFF) are always present in wasm_m2n_invoke.g.h.
/// </summary>
internal static class WasmM2NTrampolines {
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void V();
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VF(float a);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFF(float a, float b);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFFF(float a, float b, float c);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFFFF(float a, float b, float c, float d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFI(float a, int b);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFFI(float a, float b, int c);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFFFI(float a, float b, float c, int d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VFFFFI(float a, float b, float c, float d, int e);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VI(int a);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIF(int a, float b);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIFF(int a, float b, float c);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIFFF(int a, float b, float c, float d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIFFFF(int a, float b, float c, float d, float e);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIFI(int a, float b, int c);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIF(int a, int b, float c);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIFF(int a, int b, float c, float d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIFFF(int a, int b, float c, float d, float e);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIFFFF(int a, int b, float c, float d, float e, float f);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIF(int a, int b, int c, float d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIFF(int a, int b, int c, float d, float e);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIFFF(int a, int b, int c, float d, float e, float f);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIFFFF(int a, int b, int c, float d, float e, float f, float g);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIII(int a, int b, int c, int d, int e);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIIII(int a, int b, int c, int d, int e, int f);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIIIII(int a, int b, int c, int d, int e, int f, int g);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIIIIII(int a, int b, int c, int d, int e, int f, int g, int h);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIIIIIII(int a, int b, int c, int d, int e, int f, int g, int h, int i);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate void VIIIIIIIIII(int a, int b, int c, int d, int e, int f, int g, int h, int i, int j);

    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIIIII(int a, int b, int c, int d, int e);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIIIIII(int a, int b, int c, int d, int e, int f);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIIIIIII(int a, int b, int c, int d, int e, int f, int g);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIIIIIIII(int a, int b, int c, int d, int e, int f, int g, int h);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIIIF(int a, int b, int c, float d);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IIF(int a, float b);
    [UnmanagedFunctionPointer(CallingConvention.Cdecl)] internal delegate int IF(float a);

    // Keep types rooted for ManagedToNativeGenerator
    internal static readonly Type[] Signatures = [
        typeof(V), typeof(VF), typeof(VFF), typeof(VFFF), typeof(VFFFF),
        typeof(VFI), typeof(VFFI), typeof(VFFFI), typeof(VFFFFI),
        typeof(VI), typeof(VIF), typeof(VIFF), typeof(VIFFF), typeof(VIFFFF),
        typeof(VIFI), typeof(VIIF), typeof(VIIFF), typeof(VIIFFF), typeof(VIIFFFF),
        typeof(VIIIF), typeof(VIIIFF), typeof(VIIIFFF), typeof(VIIIFFFF),
        typeof(VIIIII), typeof(VIIIIII), typeof(VIIIIIII), typeof(VIIIIIIII),
        typeof(VIIIIIIIII), typeof(VIIIIIIIIII),
        typeof(IIIIII), typeof(IIIIIII), typeof(IIIIIIII), typeof(IIIIIIIII),
        typeof(IIIIF), typeof(IIF), typeof(IF),
    ];
}
