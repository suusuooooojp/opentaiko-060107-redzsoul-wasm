#include <emscripten.h>
#include <emscripten/html5.h>
#include <emscripten/html5_webgl.h>
#include <EGL/egl.h>
#include <GLES3/gl3.h>
#include <string.h>
#include <stdio.h>

static EMSCRIPTEN_WEBGL_CONTEXT_HANDLE g_webgl_ctx = 0;

int otk_webgl2_init(const char* canvas_selector, int antialias, int alpha) {
    if (g_webgl_ctx > 0) {
        emscripten_webgl_make_context_current(g_webgl_ctx);
        return (int)g_webgl_ctx;
    }

    EmscriptenWebGLContextAttributes attrs;
    emscripten_webgl_init_context_attributes(&attrs);
    attrs.majorVersion = 2;
    attrs.minorVersion = 0;
    attrs.alpha = alpha ? EM_TRUE : EM_FALSE;
    attrs.depth = EM_TRUE;
    attrs.stencil = EM_TRUE;
    attrs.antialias = antialias ? EM_TRUE : EM_FALSE;
    attrs.preserveDrawingBuffer = EM_TRUE;
    attrs.enableExtensionsByDefault = EM_TRUE;
    attrs.premultipliedAlpha = EM_TRUE;
    attrs.failIfMajorPerformanceCaveat = EM_FALSE;

    const char* target = (canvas_selector && canvas_selector[0]) ? canvas_selector : "#canvas";
    g_webgl_ctx = emscripten_webgl_create_context(target, &attrs);
    if (g_webgl_ctx <= 0) {
        fprintf(stderr, "[otk_webgl2] Failed to create WebGL2 context on %s (err=%d)\n", target, (int)g_webgl_ctx);
        return (int)g_webgl_ctx;
    }

    EMSCRIPTEN_RESULT res = emscripten_webgl_make_context_current(g_webgl_ctx);
    if (res != EMSCRIPTEN_RESULT_SUCCESS) {
        fprintf(stderr, "[otk_webgl2] Failed to make WebGL2 context current (err=%d)\n", (int)res);
        return -1;
    }

    const char* gl_version = (const char*)glGetString(GL_VERSION);
    const char* gl_renderer = (const char*)glGetString(GL_RENDERER);
    printf("[otk_webgl2] Initialized WebGL2 context=%d version='%s' renderer='%s'\n",
           (int)g_webgl_ctx,
           gl_version ? gl_version : "unknown",
           gl_renderer ? gl_renderer : "unknown");
    return (int)g_webgl_ctx;
}

int otk_webgl2_make_current(void) {
    if (g_webgl_ctx <= 0) return -1;
    return (int)emscripten_webgl_make_context_current(g_webgl_ctx);
}

int otk_webgl2_get_handle(void) {
    return (int)g_webgl_ctx;
}

void otk_webgl2_destroy(void) {
    if (g_webgl_ctx > 0) {
        emscripten_webgl_destroy_context(g_webgl_ctx);
        g_webgl_ctx = 0;
    }
}

void* otk_gl_get_proc_address(const char* name) {
    if (!name || !name[0]) return NULL;
    return (void*)eglGetProcAddress(name);
}

const char* otk_webgl2_get_version(void) {
    if (g_webgl_ctx <= 0) return "";
    const char* v = (const char*)glGetString(GL_VERSION);
    return v ? v : "";
}

const char* otk_webgl2_get_renderer(void) {
    if (g_webgl_ctx <= 0) return "";
    const char* r = (const char*)glGetString(GL_RENDERER);
    return r ? r : "";
}
