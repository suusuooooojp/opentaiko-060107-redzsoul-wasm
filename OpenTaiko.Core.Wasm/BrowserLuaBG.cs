using System.Runtime.CompilerServices;
using System.Runtime.InteropServices;
using System.Text;

namespace OpenTaiko;

/// <summary>
/// Native Lua 5.4.7 bridge for ScriptBG on .NET 10 browser-wasm interpreter mode.
/// Uses [UnmanagedCallersOnly] callbacks directly with liblua54.a instead of
/// NLua's Marshal.GetFunctionPointerForDelegate (which lacks reverse-P/Invoke
/// stubs in interpreter mode). Executes real RedzSoul Script.lua files natively.
/// </summary>
internal sealed unsafe class BrowserLuaBG : IDisposable {
    private static readonly Dictionary<IntPtr, ScriptBGFunc> _instances = new();

    private IntPtr _L;
    private readonly ScriptBGFunc _func;

    #region Native lua54 P/Invokes
    [DllImport("lua54", EntryPoint = "luaL_newstate")]
    private static extern IntPtr luaL_newstate();

    [DllImport("lua54", EntryPoint = "luaL_openlibs")]
    private static extern void luaL_openlibs(IntPtr L);

    [DllImport("lua54", EntryPoint = "luaL_loadbufferx")]
    private static extern int luaL_loadbufferx(IntPtr L, byte* buff, nuint sz, byte* name, IntPtr mode);

    [DllImport("lua54", EntryPoint = "lua_pcallk")]
    private static extern int lua_pcallk(IntPtr L, int nargs, int nresults, int errfunc, IntPtr ctx, IntPtr k);

    [DllImport("lua54", EntryPoint = "lua_close")]
    private static extern void lua_close(IntPtr L);

    [DllImport("lua54", EntryPoint = "lua_getglobal")]
    private static extern int lua_getglobal(IntPtr L, string name);

    [DllImport("lua54", EntryPoint = "lua_setglobal")]
    private static extern void lua_setglobal(IntPtr L, string name);

    [DllImport("lua54", EntryPoint = "lua_createtable")]
    private static extern void lua_createtable(IntPtr L, int narr, int nrec);

    [DllImport("lua54", EntryPoint = "lua_setfield")]
    private static extern void lua_setfield(IntPtr L, int idx, string k);

    [DllImport("lua54", EntryPoint = "lua_pushcclosure")]
    private static extern void lua_pushcclosure(IntPtr L, delegate* unmanaged[Cdecl]<IntPtr, int> fn, int n);

    [DllImport("lua54", EntryPoint = "lua_pushnumber")]
    private static extern void lua_pushnumber(IntPtr L, double n);

    [DllImport("lua54", EntryPoint = "lua_pushboolean")]
    private static extern void lua_pushboolean(IntPtr L, int b);

    [DllImport("lua54", EntryPoint = "lua_pushstring")]
    private static extern IntPtr lua_pushstring(IntPtr L, string s);

    [DllImport("lua54", EntryPoint = "lua_settop")]
    private static extern void lua_settop(IntPtr L, int idx);

    [DllImport("lua54", EntryPoint = "lua_type")]
    private static extern int lua_type(IntPtr L, int idx);

    [DllImport("lua54", EntryPoint = "lua_tonumberx")]
    private static extern double lua_tonumberx(IntPtr L, int idx, out int isnum);

    [DllImport("lua54", EntryPoint = "lua_tolstring")]
    private static extern IntPtr lua_tolstring(IntPtr L, int idx, out nuint len);

    private static string GetString(IntPtr L, int idx) {
        IntPtr p = lua_tolstring(L, idx, out nuint len);
        if (p == IntPtr.Zero || len == 0) return "";
        return Marshal.PtrToStringUTF8(p, (int)len) ?? "";
    }

    private static double GetNumber(IntPtr L, int idx) => lua_tonumberx(L, idx, out _);
    private static ScriptBGFunc? GetFunc(IntPtr L) => _instances.TryGetValue(L, out var f) ? f : null;
    #endregion

    #region UnmanagedCallersOnly Lua C callbacks for `func:*`
    // Note: in Lua `func:Method(a, b)` passes `self` (the table) at stack index 1,
    // so the first real argument is at stack index 2.
    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_AddGraph(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.AddGraph(GetString(L, 2));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:AddGraph] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawGraph(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawGraph(GetNumber(L, 2), GetNumber(L, 3), GetString(L, 4));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawGraph] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawRectGraph(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawRectGraph(GetNumber(L, 2), GetNumber(L, 3), (int)GetNumber(L, 4), (int)GetNumber(L, 5), (int)GetNumber(L, 6), (int)GetNumber(L, 7), GetString(L, 8));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawRectGraph] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawGraphCenter(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawGraphCenter(GetNumber(L, 2), GetNumber(L, 3), GetString(L, 4));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawGraphCenter] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawGraphRectCenter(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawGraphRectCenter(GetNumber(L, 2), GetNumber(L, 3), (int)GetNumber(L, 4), (int)GetNumber(L, 5), (int)GetNumber(L, 6), (int)GetNumber(L, 7), GetString(L, 8));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawGraphRectCenter] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_SetOpacity(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.SetOpacity(GetNumber(L, 2), GetString(L, 3));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:SetOpacity] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_SetScale(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.SetScale(GetNumber(L, 2), GetNumber(L, 3), GetString(L, 4));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:SetScale] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_SetRotation(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.SetRotation(GetNumber(L, 2), GetString(L, 3));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:SetRotation] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_SetColor(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.SetColor(GetNumber(L, 2), GetNumber(L, 3), GetNumber(L, 4), GetString(L, 5));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:SetColor] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_SetBlendMode(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.SetBlendMode(GetString(L, 2), GetString(L, 3));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:SetBlendMode] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawText(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawText(GetNumber(L, 2), GetNumber(L, 3), GetString(L, 4));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawText] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_DrawNum(IntPtr L) {
        try {
            var f = GetFunc(L);
            if (f != null) f.DrawNum(GetNumber(L, 2), GetNumber(L, 3), GetNumber(L, 4));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:DrawNum] " + ex.Message); }
        return 0;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_GetTextureWidth(IntPtr L) {
        double w = -1;
        try {
            var f = GetFunc(L);
            if (f != null) w = f.GetTextureWidth(GetString(L, 2));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:GetTextureWidth] " + ex.Message); }
        lua_pushnumber(L, w);
        return 1;
    }

    [UnmanagedCallersOnly(CallConvs = new[] { typeof(CallConvCdecl) })]
    private static int Lua_GetTextureHeight(IntPtr L) {
        double h = -1;
        try {
            var f = GetFunc(L);
            if (f != null) h = f.GetTextureHeight(GetString(L, 2));
        } catch (Exception ex) { Console.Error.WriteLine("[LuaBG:GetTextureHeight] " + ex.Message); }
        lua_pushnumber(L, h);
        return 1;
    }
    #endregion

    public bool IsValid => _L != IntPtr.Zero;

    public BrowserLuaBG(ScriptBGFunc func, string scriptSource, string chunkName) {
        _func = func;
        _L = luaL_newstate();
        luaL_openlibs(_L);
        _instances[_L] = _func;

        // Register `func` table with UnmanagedCallersOnly Lua C closures
        lua_createtable(_L, 0, 14);
        RegisterMethod("AddGraph", &Lua_AddGraph);
        RegisterMethod("DrawGraph", &Lua_DrawGraph);
        RegisterMethod("DrawRectGraph", &Lua_DrawRectGraph);
        RegisterMethod("DrawGraphCenter", &Lua_DrawGraphCenter);
        RegisterMethod("DrawGraphRectCenter", &Lua_DrawGraphRectCenter);
        RegisterMethod("SetOpacity", &Lua_SetOpacity);
        RegisterMethod("SetScale", &Lua_SetScale);
        RegisterMethod("SetRotation", &Lua_SetRotation);
        RegisterMethod("SetColor", &Lua_SetColor);
        RegisterMethod("SetBlendMode", &Lua_SetBlendMode);
        RegisterMethod("DrawText", &Lua_DrawText);
        RegisterMethod("DrawNum", &Lua_DrawNum);
        RegisterMethod("GetTextureWidth", &Lua_GetTextureWidth);
        RegisterMethod("GetTextureHeight", &Lua_GetTextureHeight);
        lua_setglobal(_L, "func");

        byte[] code = Encoding.UTF8.GetBytes(scriptSource);
        byte[] name = Encoding.UTF8.GetBytes(chunkName + "\0");
        fixed (byte* pCode = code)
        fixed (byte* pName = name) {
            int rc = luaL_loadbufferx(_L, pCode, (nuint)code.Length, pName, IntPtr.Zero);
            if (rc == 0) {
                rc = lua_pcallk(_L, 0, 0, 0, IntPtr.Zero, IntPtr.Zero);
            }
            if (rc != 0) {
                Console.Error.WriteLine($"[BrowserLuaBG] Error loading {chunkName}: {GetString(_L, -1)}");
                Dispose();
            } else {
                Console.WriteLine($"[BrowserLuaBG] Loaded real Lua 5.4 script: {chunkName}");
            }
        }
    }

    private void RegisterMethod(string name, delegate* unmanaged[Cdecl]<IntPtr, int> fn) {
        lua_pushcclosure(_L, fn, 0);
        lua_setfield(_L, -2, name);
    }

    [DllImport("lua54", EntryPoint = "lua_pushnil")]
    private static extern void lua_pushnil(IntPtr L);

    [DllImport("lua54", EntryPoint = "lua_seti")]
    private static extern void lua_seti(IntPtr L, int idx, long n);

    private void PushDefaultBoolTable(int count, bool value) {
        lua_createtable(_L, count, 0);
        for (int i = 0; i < count; i++) {
            lua_pushboolean(_L, value ? 1 : 0);
            lua_seti(_L, -2, i);
        }
    }

    private void PushDefaultNumberTable(int count, double value) {
        lua_createtable(_L, count, 0);
        for (int i = 0; i < count; i++) {
            lua_pushnumber(_L, value);
            lua_seti(_L, -2, i);
        }
    }

    private void PushDefaultStringTable(int count, string value) {
        lua_createtable(_L, count, 0);
        for (int i = 0; i < count; i++) {
            lua_pushstring(_L, value);
            lua_seti(_L, -2, i);
        }
    }

    public void SetConstValues(int playerCount, bool p1IsBlue, string lang, bool simpleMode) {
        if (_L == IntPtr.Zero) return;
        string safeLang = lang ?? "en";
        lua_pushnumber(_L, playerCount); lua_setglobal(_L, "playerCount");
        lua_pushboolean(_L, p1IsBlue ? 1 : 0); lua_setglobal(_L, "p1IsBlue");
        lua_pushstring(_L, safeLang); lua_setglobal(_L, "lang");
        lua_pushboolean(_L, simpleMode ? 1 : 0); lua_setglobal(_L, "simpleMode");
        lua_pushboolean(_L, simpleMode ? 1 : 0); lua_setglobal(_L, "simplemode");
        int t = lua_getglobal(_L, "setConstValues");
        if (t == 6 /* LUA_TFUNCTION */) {
            lua_pushnumber(_L, playerCount);
            lua_pushboolean(_L, p1IsBlue ? 1 : 0);
            lua_pushstring(_L, safeLang);
            lua_pushboolean(_L, simpleMode ? 1 : 0);
            PushDefaultStringTable(5, "Common");
            PushDefaultStringTable(5, "Common");
            int rc = lua_pcallk(_L, 6, 0, 0, IntPtr.Zero, IntPtr.Zero);
            if (rc != 0) {
                Console.Error.WriteLine($"[BrowserLuaBG] Error in setConstValues(): {GetString(_L, -1)}");
                lua_settop(_L, 0);
            }
        } else {
            lua_settop(_L, 0);
        }
    }

    public void UpdateValues(double deltaTime, double fps) {
        if (_L == IntPtr.Zero) return;
        lua_pushnumber(_L, deltaTime); lua_setglobal(_L, "deltaTime");
        lua_pushnumber(_L, fps); lua_setglobal(_L, "fps");
        int t = lua_getglobal(_L, "updateValues");
        if (t == 6 /* LUA_TFUNCTION */) {
            lua_pushnumber(_L, deltaTime);
            lua_pushnumber(_L, fps);
            PushDefaultBoolTable(5, false);
            lua_pushnumber(_L, 0);
            lua_pushnumber(_L, 0);
            lua_pushboolean(_L, 0);
            PushDefaultNumberTable(5, 0);
            PushDefaultNumberTable(5, 120);
            PushDefaultBoolTable(5, false);
            lua_pushnumber(_L, -1);
            int rc = lua_pcallk(_L, 10, 0, 0, IntPtr.Zero, IntPtr.Zero);
            if (rc != 0) {
                Console.Error.WriteLine($"[BrowserLuaBG] Error in updateValues(): {GetString(_L, -1)}");
                lua_settop(_L, 0);
            }
        } else {
            lua_settop(_L, 0);
        }
    }

    public void CallGlobal(string fnName) {
        if (_L == IntPtr.Zero) return;
        int t = lua_getglobal(_L, fnName);
        if (t != 6 /* LUA_TFUNCTION */) {
            lua_settop(_L, 0);
            return;
        }
        int rc = lua_pcallk(_L, 0, 0, 0, IntPtr.Zero, IntPtr.Zero);
        if (rc != 0) {
            Console.Error.WriteLine($"[BrowserLuaBG] Error in {fnName}(): {GetString(_L, -1)}");
            lua_settop(_L, 0);
        }
    }

    public void Dispose() {
        if (_L != IntPtr.Zero) {
            _instances.Remove(_L);
            lua_close(_L);
            _L = IntPtr.Zero;
        }
    }
}
