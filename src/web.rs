//! The few browser calls the game needs, declared by hand: WebGL2, the page, pictures, storage and a worker.
use wasm_bindgen::prelude::*;

#[wasm_bindgen]
extern "C" {
    #[derive(Clone)] pub type Gl;
    #[wasm_bindgen(method, js_name = createShader)] pub fn create_shader(t: &Gl, k: u32) -> JsValue;
    #[wasm_bindgen(method, js_name = shaderSource)] pub fn shader_source(t: &Gl, s: &JsValue, src: &str);
    #[wasm_bindgen(method, js_name = compileShader)] pub fn compile_shader(t: &Gl, s: &JsValue);
    #[wasm_bindgen(method, js_name = getShaderParameter)] pub fn shader_ok(t: &Gl, s: &JsValue, k: u32) -> JsValue;
    #[wasm_bindgen(method, js_name = getShaderInfoLog)] pub fn shader_log(t: &Gl, s: &JsValue) -> Option<String>;
    #[wasm_bindgen(method, js_name = createProgram)] pub fn create_program(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = attachShader)] pub fn attach_shader(t: &Gl, p: &JsValue, s: &JsValue);
    #[wasm_bindgen(method, js_name = linkProgram)] pub fn link_program(t: &Gl, p: &JsValue);
    #[wasm_bindgen(method, js_name = getProgramParameter)] pub fn program_ok(t: &Gl, p: &JsValue, k: u32) -> JsValue;
    #[wasm_bindgen(method, js_name = getProgramInfoLog)] pub fn program_log(t: &Gl, p: &JsValue) -> Option<String>;
    #[wasm_bindgen(method, js_name = useProgram)] pub fn use_program(t: &Gl, p: &JsValue);
    #[wasm_bindgen(method, js_name = getUniformLocation)] pub fn uniform_location(t: &Gl, p: &JsValue, n: &str) -> JsValue;
    #[wasm_bindgen(method, js_name = uniform1i)] pub fn uniform1i(t: &Gl, l: &JsValue, a: i32);
    #[wasm_bindgen(method, js_name = uniform1f)] pub fn uniform1f(t: &Gl, l: &JsValue, a: f32);
    #[wasm_bindgen(method, js_name = uniform2f)] pub fn uniform2f(t: &Gl, l: &JsValue, a: f32, b: f32);
    #[wasm_bindgen(method, js_name = uniform3f)] pub fn uniform3f(t: &Gl, l: &JsValue, a: f32, b: f32, c: f32);
    #[wasm_bindgen(method, js_name = uniform4f)] pub fn uniform4f(t: &Gl, l: &JsValue, a: f32, b: f32, c: f32, d: f32);
    #[wasm_bindgen(method, js_name = uniform4fv)] pub fn uniform4fv(t: &Gl, l: &JsValue, a: &[f32]);
    #[wasm_bindgen(method, js_name = createTexture)] pub fn create_texture(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = deleteTexture)] pub fn delete_texture(t: &Gl, x: &JsValue);
    #[wasm_bindgen(method, js_name = bindTexture)] pub fn bind_texture(t: &Gl, k: u32, x: &JsValue);
    #[wasm_bindgen(method, js_name = activeTexture)] pub fn active_texture(t: &Gl, u: u32);
    #[wasm_bindgen(method, js_name = texParameteri)] pub fn tex_parameteri(t: &Gl, k: u32, p: u32, v: i32);
    #[wasm_bindgen(method, js_name = texStorage2D)] pub fn tex_storage_2d(t: &Gl, k: u32, levels: i32, f: u32, w: i32, h: i32);
    #[wasm_bindgen(method, js_name = texStorage3D)] pub fn tex_storage_3d(t: &Gl, k: u32, levels: i32, f: u32, w: i32, h: i32, d: i32);
    #[wasm_bindgen(method, js_name = texImage2D)] pub fn tex_image_from(t: &Gl, k: u32, l: i32, i: u32, f: u32, ty: u32, src: &JsValue);
    #[wasm_bindgen(method, js_name = texSubImage2D)] pub fn tex_sub_u8(t: &Gl, k: u32, l: i32, x: i32, y: i32, w: i32, h: i32, f: u32, ty: u32, d: &[u8]);
    #[wasm_bindgen(method, js_name = texSubImage2D)] pub fn tex_sub_f32(t: &Gl, k: u32, l: i32, x: i32, y: i32, w: i32, h: i32, f: u32, ty: u32, d: &[f32]);
    #[wasm_bindgen(method, js_name = generateMipmap)] pub fn generate_mipmap(t: &Gl, k: u32);
    #[wasm_bindgen(method, js_name = pixelStorei)] pub fn pixel_storei(t: &Gl, k: u32, v: i32);
    #[wasm_bindgen(method, js_name = createFramebuffer)] pub fn create_framebuffer(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = bindFramebuffer)] pub fn bind_framebuffer(t: &Gl, k: u32, f: &JsValue);
    #[wasm_bindgen(method, js_name = framebufferTexture2D)] pub fn framebuffer_texture_2d(t: &Gl, k: u32, a: u32, tk: u32, x: &JsValue, l: i32);
    #[wasm_bindgen(method, js_name = framebufferTextureLayer)] pub fn framebuffer_texture_layer(t: &Gl, k: u32, a: u32, x: &JsValue, l: i32, layer: i32);
    #[wasm_bindgen(method, js_name = createRenderbuffer)] pub fn create_renderbuffer(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = bindRenderbuffer)] pub fn bind_renderbuffer(t: &Gl, k: u32, r: &JsValue);
    #[wasm_bindgen(method, js_name = renderbufferStorage)] pub fn renderbuffer_storage(t: &Gl, k: u32, f: u32, w: i32, h: i32);
    #[wasm_bindgen(method, js_name = framebufferRenderbuffer)] pub fn framebuffer_renderbuffer(t: &Gl, k: u32, a: u32, rk: u32, r: &JsValue);
    #[wasm_bindgen(method, js_name = blitFramebuffer)] pub fn blit_framebuffer(t: &Gl, a: i32, b: i32, c: i32, d: i32, e: i32, f: i32, g: i32, h: i32, m: u32, fl: u32);
    #[wasm_bindgen(method, js_name = createBuffer)] pub fn create_buffer(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = deleteBuffer)] pub fn delete_buffer(t: &Gl, b: &JsValue);
    #[wasm_bindgen(method, js_name = bindBuffer)] pub fn bind_buffer(t: &Gl, k: u32, b: &JsValue);
    #[wasm_bindgen(method, js_name = bufferData)] pub fn buffer_f32(t: &Gl, k: u32, d: &[f32], u: u32);
    #[wasm_bindgen(method, js_name = bufferData)] pub fn buffer_u32(t: &Gl, k: u32, d: &[u32], u: u32);
    #[wasm_bindgen(method, js_name = createVertexArray)] pub fn create_vertex_array(t: &Gl) -> JsValue;
    #[wasm_bindgen(method, js_name = deleteVertexArray)] pub fn delete_vertex_array(t: &Gl, v: &JsValue);
    #[wasm_bindgen(method, js_name = bindVertexArray)] pub fn bind_vertex_array(t: &Gl, v: &JsValue);
    #[wasm_bindgen(method, js_name = enableVertexAttribArray)] pub fn enable_attrib(t: &Gl, i: u32);
    #[wasm_bindgen(method, js_name = vertexAttribPointer)] pub fn attrib_pointer(t: &Gl, i: u32, n: i32, ty: u32, norm: bool, stride: i32, off: i32);
    #[wasm_bindgen(method, js_name = vertexAttribDivisor)] pub fn attrib_divisor(t: &Gl, i: u32, d: u32);
    #[wasm_bindgen(method, js_name = vertexAttrib4f)] pub fn attrib4f(t: &Gl, i: u32, a: f32, b: f32, c: f32, d: f32);
    #[wasm_bindgen(method, js_name = drawArrays)] pub fn draw_arrays(t: &Gl, k: u32, a: i32, n: i32);
    #[wasm_bindgen(method, js_name = drawArraysInstanced)] pub fn draw_arrays_instanced(t: &Gl, k: u32, a: i32, n: i32, m: i32);
    #[wasm_bindgen(method, js_name = drawElements)] pub fn draw_elements(t: &Gl, k: u32, n: i32, ty: u32, off: i32);
    #[wasm_bindgen(method)] pub fn enable(t: &Gl, k: u32);
    #[wasm_bindgen(method)] pub fn disable(t: &Gl, k: u32);
    #[wasm_bindgen(method, js_name = blendFunc)] pub fn blend_func(t: &Gl, a: u32, b: u32);
    #[wasm_bindgen(method, js_name = blendEquation)] pub fn blend_equation(t: &Gl, a: u32);
    #[wasm_bindgen(method, js_name = depthFunc)] pub fn depth_func(t: &Gl, a: u32);
    #[wasm_bindgen(method, js_name = depthMask)] pub fn depth_mask(t: &Gl, a: bool);
    #[wasm_bindgen(method, js_name = colorMask)] pub fn color_mask(t: &Gl, a: bool, b: bool, c: bool, d: bool);
    #[wasm_bindgen(method)] pub fn viewport(t: &Gl, x: i32, y: i32, w: i32, h: i32);
    #[wasm_bindgen(method, js_name = clearColor)] pub fn clear_color(t: &Gl, a: f32, b: f32, c: f32, d: f32);
    #[wasm_bindgen(method)] pub fn clear(t: &Gl, k: u32);
    #[wasm_bindgen(method, js_name = getError)] pub fn get_error(t: &Gl) -> u32;
    #[wasm_bindgen(method, js_name = getParameter)] pub fn get_parameter(t: &Gl, k: u32) -> JsValue;
    #[wasm_bindgen(method, js_name = readPixels)] pub fn read_pixels(t: &Gl, x: i32, y: i32, w: i32, h: i32, f: u32, ty: u32, d: &mut [u8]);

    /// any element of the page
    #[derive(Clone)] pub type El;
    #[wasm_bindgen(js_namespace = document, js_name = createElement)] pub fn create_element(t: &str) -> El;
    #[wasm_bindgen(js_namespace = document, js_name = querySelector)] pub fn query(t: &str) -> Option<El>;
    #[wasm_bindgen(js_namespace = document, js_name = addEventListener)] pub fn on_document(t: &str, f: &JsValue, o: bool);
    #[wasm_bindgen(method, js_name = querySelector)] pub fn query(t: &El, s: &str) -> Option<El>;
    #[wasm_bindgen(method, js_name = querySelectorAll)] pub fn query_all(t: &El, s: &str) -> List;
    #[wasm_bindgen(method)] pub fn closest(t: &El, s: &str) -> Option<El>;
    #[wasm_bindgen(method)] pub fn matches(t: &El, s: &str) -> bool;
    #[wasm_bindgen(method, js_name = appendChild)] pub fn append(t: &El, c: &El);
    #[wasm_bindgen(method)] pub fn remove(t: &El);
    #[wasm_bindgen(method)] pub fn focus(t: &El);
    #[wasm_bindgen(method, js_name = insertAdjacentHTML)] pub fn insert_html(t: &El, at: &str, html: &str);
    #[wasm_bindgen(method, getter, js_name = scrollTop)] pub fn scroll_top(t: &El) -> i32;
    #[wasm_bindgen(method, setter, js_name = scrollTop)] pub fn set_scroll_top(t: &El, v: i32);
    #[wasm_bindgen(method)] pub fn blur(t: &El);
    #[wasm_bindgen(method)] pub fn select(t: &El);
    #[wasm_bindgen(method, js_name = setAttribute)] pub fn set_attr(t: &El, k: &str, v: &str);
    #[wasm_bindgen(method, js_name = getAttribute)] pub fn attr(t: &El, k: &str) -> Option<String>;
    #[wasm_bindgen(method, js_name = removeAttribute)] pub fn remove_attr(t: &El, k: &str);
    #[wasm_bindgen(method, js_name = addEventListener)] pub fn on(t: &El, k: &str, f: &JsValue, o: &JsValue);
    #[wasm_bindgen(method, js_name = setPointerCapture)] pub fn capture(t: &El, id: i32);
    #[wasm_bindgen(method, js_name = getBoundingClientRect)] pub fn rect(t: &El) -> Rect;
    #[wasm_bindgen(method, setter, js_name = innerHTML)] pub fn set_html(t: &El, s: &str);
    #[wasm_bindgen(method, getter, js_name = innerHTML)] pub fn html(t: &El) -> String;
    #[wasm_bindgen(method, setter, js_name = textContent)] pub fn set_text(t: &El, s: &str);
    #[wasm_bindgen(method, setter, js_name = className)] pub fn set_class(t: &El, s: &str);
    #[wasm_bindgen(method, setter, js_name = value)] pub fn set_value(t: &El, s: &str);
    #[wasm_bindgen(method, getter, js_name = value)] pub fn value(t: &El) -> String;
    #[wasm_bindgen(method, setter, js_name = width)] pub fn set_width(t: &El, s: u32);
    #[wasm_bindgen(method, setter, js_name = height)] pub fn set_height(t: &El, s: u32);
    #[wasm_bindgen(method, getter, js_name = selectionStart)] pub fn sel_start(t: &El) -> u32;
    #[wasm_bindgen(method, getter, js_name = selectionEnd)] pub fn sel_end(t: &El) -> u32;
    #[wasm_bindgen(method, js_name = setSelectionRange)] pub fn set_sel(t: &El, a: u32, b: u32);
    #[wasm_bindgen(method, getter, js_name = scrollHeight)] pub fn scroll_height(t: &El) -> i32;
    #[wasm_bindgen(method, getter, js_name = isConnected)] pub fn connected(t: &El) -> bool;
    #[wasm_bindgen(method, getter, js_name = classList)] pub fn classes(t: &El) -> Classes;
    #[wasm_bindgen(method, getter)] pub fn style(t: &El) -> Style;
    #[wasm_bindgen(method, js_name = getContext)] pub fn context(t: &El, k: &str, o: &JsValue) -> JsValue;
    #[wasm_bindgen(method, js_name = toDataURL)] pub fn data_url(t: &El) -> String;
    pub type List;
    #[wasm_bindgen(method, getter)] pub fn length(t: &List) -> u32;
    #[wasm_bindgen(method)] pub fn item(t: &List, i: u32) -> Option<El>;
    pub type Classes;
    #[wasm_bindgen(method)] pub fn toggle(t: &Classes, k: &str, on: bool) -> bool;
    pub type Style;
    #[wasm_bindgen(method, js_name = setProperty)] pub fn set(t: &Style, k: &str, v: &str);
    pub type Rect;
    #[wasm_bindgen(method, getter)] pub fn left(t: &Rect) -> f64;
    #[wasm_bindgen(method, getter)] pub fn top(t: &Rect) -> f64;
    #[wasm_bindgen(method, getter)] pub fn width(t: &Rect) -> f64;
    #[wasm_bindgen(method, getter)] pub fn height(t: &Rect) -> f64;
    #[wasm_bindgen(js_name = getComputedStyle)] pub fn computed(e: &El) -> Computed;
    pub type Computed;
    #[wasm_bindgen(method, getter)] pub fn opacity(t: &Computed) -> String;
    #[wasm_bindgen(method, getter, js_name = borderTopLeftRadius)] pub fn radius(t: &Computed) -> String;
    #[wasm_bindgen(method, js_name = getPropertyValue)] pub fn property(t: &Computed, k: &str) -> String;

    /// every kind of event, read loosely
    pub type Evt;
    #[wasm_bindgen(method, js_name = preventDefault)] pub fn stop(t: &Evt);
    #[wasm_bindgen(method, js_name = stopPropagation)] pub fn halt(t: &Evt);
    #[wasm_bindgen(method, getter)] pub fn target(t: &Evt) -> El;
    #[wasm_bindgen(method, getter, js_name = clientX)] pub fn x(t: &Evt) -> f64;
    #[wasm_bindgen(method, getter, js_name = clientY)] pub fn y(t: &Evt) -> f64;
    #[wasm_bindgen(method, getter, js_name = pointerId)] pub fn id(t: &Evt) -> i32;
    #[wasm_bindgen(method, getter, js_name = pointerType)] pub fn pointer(t: &Evt) -> String;
    #[wasm_bindgen(method, getter, js_name = deltaY)] pub fn dy(t: &Evt) -> f64;
    #[wasm_bindgen(method, getter, js_name = ctrlKey)] pub fn ctrl(t: &Evt) -> bool;
    #[wasm_bindgen(method, getter, js_name = metaKey)] pub fn meta(t: &Evt) -> bool;
    #[wasm_bindgen(method, getter, js_name = shiftKey)] pub fn shift(t: &Evt) -> bool;
    #[wasm_bindgen(method, getter)] pub fn key(t: &Evt) -> String;
    #[wasm_bindgen(method, getter)] pub fn data(t: &Evt) -> JsValue;
    #[wasm_bindgen(method, getter)] pub fn message(t: &Evt) -> JsValue;

    pub fn picture(u: &str, half: bool) -> Wait;
    #[derive(Clone)] pub type Bitmap; #[wasm_bindgen(method, catch)] pub fn close(t: &Bitmap) -> Result<(), JsValue>;
    #[wasm_bindgen(js_name = Image)] #[derive(Clone)] pub type Img;
    #[wasm_bindgen(constructor, js_class = "Image")] pub fn new() -> Img;
    #[wasm_bindgen(method, setter)] pub fn set_src(t: &Img, s: &str);
    #[wasm_bindgen(method)] pub fn decode(t: &Img) -> Wait;
    pub type Wait;
    #[wasm_bindgen(method, js_name = then)] pub fn then(t: &Wait, ok: &JsValue, no: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onload(t: &Img, f: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onerror(t: &Img, f: &JsValue);
    #[wasm_bindgen(method, setter, js_name = crossOrigin)] pub fn set_cross(t: &Img, s: &str);

    #[wasm_bindgen(js_name = Worker)] #[derive(Clone)] pub type Work;
    #[wasm_bindgen(constructor, js_class = "Worker", catch)] pub fn new(u: &str) -> Result<Work, JsValue>;
    #[wasm_bindgen(method, js_name = postMessage)] pub fn post(t: &Work, m: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onmessage(t: &Work, f: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onerror(t: &Work, f: &JsValue);
    #[wasm_bindgen(method)] pub fn terminate(t: &Work);

    /// the browser's own voice
    #[derive(Clone)] pub type Speech;
    #[wasm_bindgen(method, getter, js_name = speechSynthesis)] fn speech(t: &Win) -> Option<Speech>;
    #[wasm_bindgen(method)] pub fn speak(t: &Speech, u: &Utter);
    #[wasm_bindgen(method)] pub fn cancel(t: &Speech);
    #[wasm_bindgen(method)] pub fn resume(t: &Speech);
    #[wasm_bindgen(method, js_name = getVoices)] pub fn voices(t: &Speech) -> Voices;
    pub type Voices;
    #[wasm_bindgen(method, getter, js_name = length)] pub fn len(t: &Voices) -> u32;
    #[wasm_bindgen(method, js_name = at)] pub fn at(t: &Voices, i: u32) -> Option<Voice>;
    #[derive(Clone)] pub type Voice;
    #[wasm_bindgen(method, getter)] pub fn name(t: &Voice) -> String;
    #[wasm_bindgen(method, getter)] pub fn lang(t: &Voice) -> String;
    #[wasm_bindgen(method, getter, js_name = localService)] pub fn near(t: &Voice) -> bool;
    #[wasm_bindgen(js_name = SpeechSynthesisUtterance)] pub type Utter;
    #[wasm_bindgen(constructor, js_class = "SpeechSynthesisUtterance", catch)] pub fn new(s: &str) -> Result<Utter, JsValue>;
    #[wasm_bindgen(method, setter)] pub fn set_voice(t: &Utter, v: &Voice);
    #[wasm_bindgen(method, setter)] pub fn set_lang(t: &Utter, s: &str);
    #[wasm_bindgen(method, setter)] pub fn set_rate(t: &Utter, v: f64);
    #[wasm_bindgen(method, setter)] pub fn set_onstart(t: &Utter, f: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onend(t: &Utter, f: &JsValue);
    #[wasm_bindgen(method, setter)] pub fn set_onerror(t: &Utter, f: &JsValue);

    type Win;
    #[wasm_bindgen(thread_local_v2, js_name = window)] static WIN: Win;
    #[wasm_bindgen(method, getter, js_name = innerWidth)] fn w(t: &Win) -> f64;
    #[wasm_bindgen(method, getter, js_name = innerHeight)] fn h(t: &Win) -> f64;
    #[wasm_bindgen(method, getter, js_name = devicePixelRatio)] fn dpr(t: &Win) -> f64;
    #[wasm_bindgen(method, js_name = addEventListener)] fn listen(t: &Win, k: &str, f: &JsValue);
    type Loc;
    #[wasm_bindgen(method, getter, structural)] fn location(t: &Win) -> Loc;
    #[wasm_bindgen(method, getter)] fn hash(t: &Loc) -> String;
    #[wasm_bindgen(method, getter)] fn search(t: &Loc) -> String;
    #[wasm_bindgen(method, getter)] fn href(t: &Loc) -> String;
    #[wasm_bindgen(method)] fn reload(t: &Loc);
    type Nav;
    #[wasm_bindgen(method, getter, structural)] fn navigator(t: &Win) -> Nav;
    #[wasm_bindgen(method, getter, js_name = deviceMemory)] fn memory(t: &Nav) -> Option<f64>;
    #[wasm_bindgen(method, getter, js_name = maxTouchPoints)] fn touch(t: &Nav) -> f64;
    type Doc;
    #[wasm_bindgen(method, getter, structural)] fn document(t: &Win) -> Doc;
    #[wasm_bindgen(method, getter)] fn hidden(t: &Doc) -> bool;
    #[wasm_bindgen(method, getter, js_name = documentElement)] fn root(t: &Doc) -> El;
    #[wasm_bindgen(js_namespace = history, js_name = replaceState, catch)] fn replace_state(a: &JsValue, b: &str, u: &str) -> Result<(), JsValue>;
    #[wasm_bindgen(js_namespace = localStorage, js_name = getItem, catch)] fn get_item(k: &str) -> Result<Option<String>, JsValue>;
    #[wasm_bindgen(js_namespace = localStorage, js_name = setItem, catch)] fn set_item(k: &str, v: &str) -> Result<(), JsValue>;
    #[wasm_bindgen(js_namespace = ["navigator", "clipboard"], js_name = writeText, catch)] pub fn copy_text(s: &str) -> Result<JsValue, JsValue>;
    #[wasm_bindgen(js_namespace = document, js_name = execCommand)] pub fn exec(k: &str, ui: bool, v: &str) -> bool;
    #[wasm_bindgen(js_namespace = performance)] pub fn now() -> f64;
    #[wasm_bindgen(js_namespace = Math)] pub fn random() -> f64;
    #[wasm_bindgen(js_namespace = Date, js_name = now)] pub fn date() -> f64;
    #[wasm_bindgen(js_name = requestAnimationFrame)] pub fn raf(f: &JsValue);
    #[wasm_bindgen(js_name = setTimeout)] pub fn set_timeout(f: &JsValue, ms: i32);
    #[wasm_bindgen(js_namespace = console, js_name = log)] pub fn log(s: &str);
    #[wasm_bindgen(js_namespace = console, js_name = error)] pub fn error(s: &str);
    #[wasm_bindgen(js_namespace = JSON, js_name = parse)] pub fn js_parse(s: &str) -> JsValue;
    #[wasm_bindgen(js_namespace = JSON, js_name = stringify)] pub fn js_text(s: &JsValue) -> Option<String>;

    /// drawing by hand on a small canvas
    #[derive(Clone)] pub type Ctx;
    #[wasm_bindgen(method, js_name = beginPath)] pub fn begin(t: &Ctx);
    #[wasm_bindgen(method, js_name = moveTo)] pub fn move_to(t: &Ctx, x: f64, y: f64);
    #[wasm_bindgen(method, js_name = lineTo)] pub fn line_to(t: &Ctx, x: f64, y: f64);
    #[wasm_bindgen(method, js_name = quadraticCurveTo)] pub fn quad_to(t: &Ctx, a: f64, b: f64, x: f64, y: f64);
    #[wasm_bindgen(method)] pub fn arc(t: &Ctx, x: f64, y: f64, r: f64, a: f64, b: f64);
    #[wasm_bindgen(method, js_name = closePath)] pub fn close(t: &Ctx);
    #[wasm_bindgen(method)] pub fn fill(t: &Ctx);
    #[wasm_bindgen(method)] pub fn stroke(t: &Ctx);
    #[wasm_bindgen(method)] pub fn clip(t: &Ctx);
    #[wasm_bindgen(js_name = Path2D)] pub type Path2D;
    #[wasm_bindgen(constructor, js_class = "Path2D")] pub fn new(d: &str) -> Path2D;
    #[wasm_bindgen(method, js_name = stroke)] pub fn stroke_path(t: &Ctx, p: &Path2D);
    #[wasm_bindgen(method)] pub fn scale(t: &Ctx, x: f64, y: f64);
    #[wasm_bindgen(method)] pub fn save(t: &Ctx);
    #[wasm_bindgen(method)] pub fn restore(t: &Ctx);
    #[wasm_bindgen(method, js_name = setTransform)] pub fn set_transform(t: &Ctx, a: f64, b: f64, c: f64, d: f64, e: f64, f: f64);
    #[wasm_bindgen(method)] pub fn translate(t: &Ctx, x: f64, y: f64);
    #[wasm_bindgen(method)] pub fn rotate(t: &Ctx, a: f64);
    #[wasm_bindgen(method, js_name = clearRect)] pub fn clear_rect(t: &Ctx, x: f64, y: f64, w: f64, h: f64);
    #[wasm_bindgen(method, js_name = fillRect)] pub fn fill_rect(t: &Ctx, x: f64, y: f64, w: f64, h: f64);
    #[wasm_bindgen(method, js_name = fillText)] pub fn fill_text(t: &Ctx, s: &str, x: f64, y: f64);
    #[wasm_bindgen(method, js_name = measureText)] pub fn measure(t: &Ctx, s: &str) -> Measure;
    #[wasm_bindgen(method, js_name = setLineDash)] pub fn dash(t: &Ctx, d: Vec<f64>);
    #[wasm_bindgen(method, js_name = drawImage)] pub fn draw_image(t: &Ctx, i: &JsValue, sx: f64, sy: f64, sw: f64, sh: f64, x: f64, y: f64, w: f64, h: f64);
    #[wasm_bindgen(method, js_name = getImageData)] pub fn image_data(t: &Ctx, x: i32, y: i32, w: i32, h: i32) -> Pixels;
    #[wasm_bindgen(method, js_name = putImageData)] pub fn put_image(t: &Ctx, d: &Pixels, x: i32, y: i32);
    #[wasm_bindgen(method, setter, js_name = fillStyle)] pub fn set_fill(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = strokeStyle)] pub fn set_stroke(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = lineWidth)] pub fn set_line(t: &Ctx, w: f64);
    #[wasm_bindgen(method, setter, js_name = lineCap)] pub fn set_cap(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = lineJoin)] pub fn set_join(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = shadowColor)] pub fn set_shadow(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = shadowBlur)] pub fn set_blur(t: &Ctx, v: f64);
    #[wasm_bindgen(method, setter, js_name = shadowOffsetX)] pub fn set_shadow_x(t: &Ctx, v: f64);
    #[wasm_bindgen(method, setter, js_name = shadowOffsetY)] pub fn set_shadow_y(t: &Ctx, v: f64);
    #[wasm_bindgen(method, js_name = roundRect)] pub fn round_rect(t: &Ctx, x: f64, y: f64, w: f64, h: f64, r: f64);
    #[wasm_bindgen(method, js_name = rect)] pub fn rect(t: &Ctx, x: f64, y: f64, w: f64, h: f64);
    #[wasm_bindgen(method, setter, js_name = globalAlpha)] pub fn set_alpha(t: &Ctx, a: f64);
    #[wasm_bindgen(method, setter)] pub fn set_font(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = textAlign)] pub fn set_align(t: &Ctx, s: &str);
    #[wasm_bindgen(method, setter, js_name = textBaseline)] pub fn set_baseline(t: &Ctx, s: &str);
    pub type Measure;
    #[wasm_bindgen(method, getter)] pub fn width(t: &Measure) -> f64;
    #[wasm_bindgen(js_name = ImageData)] pub type Pixels;
    #[wasm_bindgen(constructor, js_class = "ImageData")] pub fn new(d: wasm_bindgen::Clamped<&[u8]>, w: u32, h: u32) -> Pixels;
}

pub fn size() -> (f64, f64) { WIN.with(|w| (w.w().max(1.0), w.h().max(1.0))) }
pub fn dpr() -> f64 { WIN.with(|w| w.dpr()).max(0.5) }
pub fn speech() -> Option<Speech> { WIN.with(|w| w.speech()) }
pub fn hidden() -> bool { WIN.with(|w| w.document().hidden()) }
pub fn root() -> El { WIN.with(|w| w.document().root()) }
pub fn hash() -> String { WIN.with(|w| w.location().hash()) }
pub fn search() -> String { WIN.with(|w| w.location().search()) }
pub fn href() -> String { WIN.with(|w| w.location().href()) }
pub fn reload() { WIN.with(|w| w.location().reload()) }
pub fn set_hash(h: &str) { let _ = replace_state(&JsValue::NULL, "", h); }
pub fn touch() -> bool { WIN.with(|w| w.navigator().touch()) > 0.0 }
pub fn memory() -> f64 { WIN.with(|w| w.navigator().memory()).unwrap_or(8.0) }
/// an option from the page address, for tests: ?name=value
pub fn option(k: &str) -> Option<String> { let s = WIN.with(|w| w.location().search()); s.trim_start_matches('?').split('&').find_map(|p| { let (a, b) = p.split_once('=').unwrap_or((p, "")); (a == k).then(|| b.to_string()) }) }
pub fn stored(k: &str) -> Option<String> { get_item(k).ok().flatten() }
pub fn store(k: &str, v: &str) { let _ = set_item(k, v); }
/// a Rust closure the page can keep calling
pub fn call(f: impl FnMut(Evt) + 'static) -> JsValue { let mut f = f; Closure::wrap(Box::new(move |e: JsValue| f(e.unchecked_into())) as Box<dyn FnMut(JsValue)>).into_js_value() }
pub fn listen(k: &str, f: impl FnMut(Evt) + 'static) { WIN.with(|w| w.listen(k, &call(f))); }
pub fn later(ms: i32, f: impl FnOnce() + 'static) { set_timeout(&Closure::once_into_js(f), ms); }
pub fn frame(f: impl FnOnce(f64) + 'static) { raf(&Closure::once_into_js(f)); }

/// text made safe to put inside HTML
pub fn esc(s: &str) -> String { let mut o = String::with_capacity(s.len() + 8); for c in s.chars() { match c { '&' => o.push_str("&amp;"), '<' => o.push_str("&lt;"), '>' => o.push_str("&gt;"), '"' => o.push_str("&quot;"), c => o.push(c) } } o }
