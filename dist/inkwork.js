/**
 * for tests and the curious: "state", "who", "go 3 -4 1", "begin 2 0", "next", "solve", "run 5", "seed name", "dark 1", "shot"
 * @param {string} cmd
 * @returns {string}
 */
export function ink(cmd) {
    let deferred2_0;
    let deferred2_1;
    try {
        const retptr = wasm.__wbindgen_add_to_stack_pointer(-16) >>> 0;
        const ptr0 = passStringToWasm0(cmd, wasm.__wbindgen_export, wasm.__wbindgen_export2);
        const len0 = WASM_VECTOR_LEN;
        wasm.ink(retptr, ptr0, len0);
        var r0 = getDataViewMemory0().getInt32(retptr + 4 * 0, true);
        var r1 = getDataViewMemory0().getInt32(retptr + 4 * 1, true);
        deferred2_0 = r0;
        deferred2_1 = r1;
        return getStringFromWasm0(r0, r1);
    } finally {
        wasm.__wbindgen_add_to_stack_pointer(16);
        wasm.__wbindgen_export3(deferred2_0, deferred2_1, 1);
    }
}

export function main() {
    wasm.main();
}
function __wbg_get_imports() {
    const import0 = {
        __proto__: null,
        __wbg___wbindgen_is_falsy_d864b623500ae65d: function(arg0) {
            const ret = !arg0;
            return ret;
        },
        __wbg___wbindgen_is_null_c22311b1cc228e3a: function(arg0) {
            const ret = arg0 === null;
            return ret;
        },
        __wbg___wbindgen_is_undefined_be5b34249ff1fc15: function(arg0) {
            const ret = arg0 === undefined;
            return ret;
        },
        __wbg___wbindgen_string_get_7ce8eee7fd327545: function(arg0, arg1) {
            const obj = arg1;
            const ret = typeof(obj) === 'string' ? obj : undefined;
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg___wbindgen_throw_4c88d8bf264fd984: function(arg0, arg1) {
            throw new Error(getStringFromWasm0(arg0, arg1));
        },
        __wbg__wbg_cb_unref_09736879a3f67559: function(arg0) {
            arg0._wbg_cb_unref();
        },
        __wbg_activeTexture_a8ad8fe5d814b7bf: function(arg0, arg1) {
            arg0.activeTexture(arg1 >>> 0);
        },
        __wbg_addEventListener_56accc998f386b36: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.addEventListener(getStringFromWasm0(arg1, arg2), arg3, arg4);
        },
        __wbg_addEventListener_5af154da2d35231d: function(arg0, arg1, arg2, arg3) {
            document.addEventListener(getStringFromWasm0(arg0, arg1), arg2, arg3 !== 0);
        },
        __wbg_addEventListener_f3a56f3c6c4955a9: function(arg0, arg1, arg2, arg3) {
            arg0.addEventListener(getStringFromWasm0(arg1, arg2), arg3);
        },
        __wbg_appendChild_f70e6de7f4bcb306: function(arg0, arg1) {
            arg0.appendChild(arg1);
        },
        __wbg_arc_02481070924fb49b: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.arc(arg1, arg2, arg3, arg4, arg5);
        },
        __wbg_at_67b5bc2d32ca5b49: function(arg0, arg1) {
            const ret = arg0.at(arg1 >>> 0);
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_attachShader_fd181533c2e7ac86: function(arg0, arg1, arg2) {
            arg0.attachShader(arg1, arg2);
        },
        __wbg_beginPath_66e1078408bda285: function(arg0) {
            arg0.beginPath();
        },
        __wbg_bindBuffer_88eeb64610184152: function(arg0, arg1, arg2) {
            arg0.bindBuffer(arg1 >>> 0, arg2);
        },
        __wbg_bindFramebuffer_8676b6af4d84c790: function(arg0, arg1, arg2) {
            arg0.bindFramebuffer(arg1 >>> 0, arg2);
        },
        __wbg_bindRenderbuffer_1de645728913b4ba: function(arg0, arg1, arg2) {
            arg0.bindRenderbuffer(arg1 >>> 0, arg2);
        },
        __wbg_bindTexture_a5b55723bf0f9d3a: function(arg0, arg1, arg2) {
            arg0.bindTexture(arg1 >>> 0, arg2);
        },
        __wbg_bindVertexArray_bc464b76e49f2bf7: function(arg0, arg1) {
            arg0.bindVertexArray(arg1);
        },
        __wbg_blendEquation_79a58910a5970366: function(arg0, arg1) {
            arg0.blendEquation(arg1 >>> 0);
        },
        __wbg_blendFunc_e7991a3e42e7e86c: function(arg0, arg1, arg2) {
            arg0.blendFunc(arg1 >>> 0, arg2 >>> 0);
        },
        __wbg_blitFramebuffer_9c543fdb280cd0d3: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9, arg10) {
            arg0.blitFramebuffer(arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9 >>> 0, arg10 >>> 0);
        },
        __wbg_borderTopLeftRadius_7b72dfe441c07580: function(arg0, arg1) {
            const ret = arg1.borderTopLeftRadius;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_bufferData_c326816839211777: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.bufferData(arg1 >>> 0, getArrayF32FromWasm0(arg2, arg3), arg4 >>> 0);
        },
        __wbg_bufferData_e409b592cbbc1e99: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.bufferData(arg1 >>> 0, getArrayU32FromWasm0(arg2, arg3), arg4 >>> 0);
        },
        __wbg_cancel_3193b3213e4d5900: function(arg0) {
            arg0.cancel();
        },
        __wbg_classList_7adb70c79c4de64d: function(arg0) {
            const ret = arg0.classList;
            return ret;
        },
        __wbg_clearColor_9b90c1e1e64c91b9: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.clearColor(arg1, arg2, arg3, arg4);
        },
        __wbg_clearRect_e030105a6f1b58e3: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.clearRect(arg1, arg2, arg3, arg4);
        },
        __wbg_clear_b3307139c4c7613e: function(arg0, arg1) {
            arg0.clear(arg1 >>> 0);
        },
        __wbg_clientX_0838215ce2e7cdd7: function(arg0) {
            const ret = arg0.clientX;
            return ret;
        },
        __wbg_clientY_2a0c5cb890985959: function(arg0) {
            const ret = arg0.clientY;
            return ret;
        },
        __wbg_clip_0e8bf83f86e84623: function(arg0) {
            arg0.clip();
        },
        __wbg_closePath_82a0d55d6c62e351: function(arg0) {
            arg0.closePath();
        },
        __wbg_close_b1b3eb1f0b862b89: function() { return handleError(function (arg0) {
            arg0.close();
        }, arguments); },
        __wbg_closest_a570b1ab94a341e8: function(arg0, arg1, arg2) {
            const ret = arg0.closest(getStringFromWasm0(arg1, arg2));
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_compileShader_7f6c2bb205a4c770: function(arg0, arg1) {
            arg0.compileShader(arg1);
        },
        __wbg_createBuffer_bfd0bb2d33d0a695: function(arg0) {
            const ret = arg0.createBuffer();
            return ret;
        },
        __wbg_createElement_d813cce1a77f3201: function(arg0, arg1) {
            const ret = document.createElement(getStringFromWasm0(arg0, arg1));
            return ret;
        },
        __wbg_createFramebuffer_e3a6b14145a4a092: function(arg0) {
            const ret = arg0.createFramebuffer();
            return ret;
        },
        __wbg_createProgram_ad801176136aca88: function(arg0) {
            const ret = arg0.createProgram();
            return ret;
        },
        __wbg_createRenderbuffer_90dc1419c9bc4490: function(arg0) {
            const ret = arg0.createRenderbuffer();
            return ret;
        },
        __wbg_createShader_8f6d8836de50532b: function(arg0, arg1) {
            const ret = arg0.createShader(arg1 >>> 0);
            return ret;
        },
        __wbg_createTexture_2a7891a40017085d: function(arg0) {
            const ret = arg0.createTexture();
            return ret;
        },
        __wbg_createVertexArray_7329eee089fa3e9a: function(arg0) {
            const ret = arg0.createVertexArray();
            return ret;
        },
        __wbg_ctrlKey_ef44f95f49b4cdeb: function(arg0) {
            const ret = arg0.ctrlKey;
            return ret;
        },
        __wbg_data_db85a95249c5b1b2: function(arg0) {
            const ret = arg0.data;
            return ret;
        },
        __wbg_deleteBuffer_ec61db43fad37c8c: function(arg0, arg1) {
            arg0.deleteBuffer(arg1);
        },
        __wbg_deleteTexture_8d50124dc8ec1f9a: function(arg0, arg1) {
            arg0.deleteTexture(arg1);
        },
        __wbg_deleteVertexArray_ff3c54554e975fb7: function(arg0, arg1) {
            arg0.deleteVertexArray(arg1);
        },
        __wbg_deltaY_58075b7c793bba71: function(arg0) {
            const ret = arg0.deltaY;
            return ret;
        },
        __wbg_depthFunc_da1815cc0d7d1c85: function(arg0, arg1) {
            arg0.depthFunc(arg1 >>> 0);
        },
        __wbg_depthMask_45eb7f72ff470446: function(arg0, arg1) {
            arg0.depthMask(arg1 !== 0);
        },
        __wbg_deviceMemory_4614032f4035aac6: function(arg0, arg1) {
            const ret = arg1.deviceMemory;
            getDataViewMemory0().setFloat64((arg0 >>> 0) + 8 * 1, isLikeNone(ret) ? 0 : ret, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, !isLikeNone(ret), true);
        },
        __wbg_devicePixelRatio_f6c0a26b5ef4c1f3: function(arg0) {
            const ret = arg0.devicePixelRatio;
            return ret;
        },
        __wbg_disable_17b50c4a9657c0f6: function(arg0, arg1) {
            arg0.disable(arg1 >>> 0);
        },
        __wbg_documentElement_f7fd6416ceaee5c5: function(arg0) {
            const ret = arg0.documentElement;
            return ret;
        },
        __wbg_document_d48b1c150dbc5caa: function(arg0) {
            const ret = arg0.document;
            return ret;
        },
        __wbg_drawArraysInstanced_740e60b242ba3d09: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.drawArraysInstanced(arg1 >>> 0, arg2, arg3, arg4);
        },
        __wbg_drawArrays_2c60dc58397723d9: function(arg0, arg1, arg2, arg3) {
            arg0.drawArrays(arg1 >>> 0, arg2, arg3);
        },
        __wbg_drawElements_a07b2debdca99dc2: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.drawElements(arg1 >>> 0, arg2, arg3 >>> 0, arg4);
        },
        __wbg_drawImage_b507bc5ee54d42f8: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9) {
            arg0.drawImage(arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9);
        },
        __wbg_enableVertexAttribArray_464f6b1e4c1796c5: function(arg0, arg1) {
            arg0.enableVertexAttribArray(arg1 >>> 0);
        },
        __wbg_enable_de7b8605547bbc46: function(arg0, arg1) {
            arg0.enable(arg1 >>> 0);
        },
        __wbg_error_0c6de56c7ce35ad9: function(arg0, arg1) {
            console.error(getStringFromWasm0(arg0, arg1));
        },
        __wbg_execCommand_37589f4353b3e18b: function(arg0, arg1, arg2, arg3, arg4) {
            const ret = document.execCommand(getStringFromWasm0(arg0, arg1), arg2 !== 0, getStringFromWasm0(arg3, arg4));
            return ret;
        },
        __wbg_fillRect_dd5a1bb5259d0de5: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.fillRect(arg1, arg2, arg3, arg4);
        },
        __wbg_fillText_3d6bb9d0e1aa4c16: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.fillText(getStringFromWasm0(arg1, arg2), arg3, arg4);
        },
        __wbg_fill_9ee254b45c3ac569: function(arg0) {
            arg0.fill();
        },
        __wbg_focus_178961523b042992: function(arg0) {
            arg0.focus();
        },
        __wbg_framebufferRenderbuffer_52220272b4fd18b8: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.framebufferRenderbuffer(arg1 >>> 0, arg2 >>> 0, arg3 >>> 0, arg4);
        },
        __wbg_framebufferTexture2D_69e2b4a66f4c7762: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.framebufferTexture2D(arg1 >>> 0, arg2 >>> 0, arg3 >>> 0, arg4, arg5);
        },
        __wbg_framebufferTextureLayer_f1678bea4be80911: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.framebufferTextureLayer(arg1 >>> 0, arg2 >>> 0, arg3, arg4, arg5);
        },
        __wbg_generateMipmap_9594e46651896883: function(arg0, arg1) {
            arg0.generateMipmap(arg1 >>> 0);
        },
        __wbg_getAttribute_15a5bc40d905cc1a: function(arg0, arg1, arg2, arg3) {
            const ret = arg1.getAttribute(getStringFromWasm0(arg2, arg3));
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_getBoundingClientRect_bd4b71aae03da8e4: function(arg0) {
            const ret = arg0.getBoundingClientRect();
            return ret;
        },
        __wbg_getComputedStyle_588b714a24e1721b: function(arg0) {
            const ret = getComputedStyle(arg0);
            return ret;
        },
        __wbg_getContext_c2f58a8c4e39ccb9: function(arg0, arg1, arg2, arg3) {
            const ret = arg0.getContext(getStringFromWasm0(arg1, arg2), arg3);
            return ret;
        },
        __wbg_getError_8543162fc420dadb: function(arg0) {
            const ret = arg0.getError();
            return ret;
        },
        __wbg_getItem_07f7bdf23a93ac2f: function() { return handleError(function (arg0, arg1, arg2) {
            const ret = localStorage.getItem(getStringFromWasm0(arg1, arg2));
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        }, arguments); },
        __wbg_getProgramInfoLog_3766353f7c4577f1: function(arg0, arg1, arg2) {
            const ret = arg1.getProgramInfoLog(arg2);
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_getProgramParameter_9a981e796b1703de: function(arg0, arg1, arg2) {
            const ret = arg0.getProgramParameter(arg1, arg2 >>> 0);
            return ret;
        },
        __wbg_getShaderInfoLog_3d0a98ccbdb3b784: function(arg0, arg1, arg2) {
            const ret = arg1.getShaderInfoLog(arg2);
            var ptr1 = isLikeNone(ret) ? 0 : passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            var len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_getShaderParameter_ce5f366404cccdf5: function(arg0, arg1, arg2) {
            const ret = arg0.getShaderParameter(arg1, arg2 >>> 0);
            return ret;
        },
        __wbg_getUniformLocation_076465e426d9a17e: function(arg0, arg1, arg2, arg3) {
            const ret = arg0.getUniformLocation(arg1, getStringFromWasm0(arg2, arg3));
            return ret;
        },
        __wbg_getVoices_a7cc52b49f4628db: function(arg0) {
            const ret = arg0.getVoices();
            return ret;
        },
        __wbg_hash_7b1c481fb7aef66e: function(arg0, arg1) {
            const ret = arg1.hash;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_height_59e794687219a203: function(arg0) {
            const ret = arg0.height;
            return ret;
        },
        __wbg_hidden_2e253f8583773d12: function(arg0) {
            const ret = arg0.hidden;
            return ret;
        },
        __wbg_href_1377d42d5a670977: function(arg0, arg1) {
            const ret = arg1.href;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_innerHeight_ae8ab61a3a2ea4b1: function(arg0) {
            const ret = arg0.innerHeight;
            return ret;
        },
        __wbg_innerWidth_c663fb45a296fcc9: function(arg0) {
            const ret = arg0.innerWidth;
            return ret;
        },
        __wbg_insertAdjacentHTML_d82d136ce1160cb2: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.insertAdjacentHTML(getStringFromWasm0(arg1, arg2), getStringFromWasm0(arg3, arg4));
        },
        __wbg_item_7b9bc374a2d7d28a: function(arg0, arg1) {
            const ret = arg0.item(arg1 >>> 0);
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_key_36829b319f0a29a7: function(arg0, arg1) {
            const ret = arg1.key;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_lang_940bbfff6e6f4fbb: function(arg0, arg1) {
            const ret = arg1.lang;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_left_ed46d4e3a13d0d89: function(arg0) {
            const ret = arg0.left;
            return ret;
        },
        __wbg_length_342600ef4739dfaa: function(arg0) {
            const ret = arg0.length;
            return ret;
        },
        __wbg_length_bc2f4ac46ebe51cf: function(arg0) {
            const ret = arg0.length;
            return ret;
        },
        __wbg_lineTo_f8ea74afee4f1503: function(arg0, arg1, arg2) {
            arg0.lineTo(arg1, arg2);
        },
        __wbg_linkProgram_a5025a4ada7ea2e1: function(arg0, arg1) {
            arg0.linkProgram(arg1);
        },
        __wbg_localService_8d5bf0f56da8f55c: function(arg0) {
            const ret = arg0.localService;
            return ret;
        },
        __wbg_location_c681fded2b43bd70: function(arg0) {
            const ret = arg0.location;
            return ret;
        },
        __wbg_matches_84d735d1df833080: function(arg0, arg1, arg2) {
            const ret = arg0.matches(getStringFromWasm0(arg1, arg2));
            return ret;
        },
        __wbg_maxTouchPoints_18dac8f1a9a42d2a: function(arg0) {
            const ret = arg0.maxTouchPoints;
            return ret;
        },
        __wbg_measureText_36bd85ae032b9786: function(arg0, arg1, arg2) {
            const ret = arg0.measureText(getStringFromWasm0(arg1, arg2));
            return ret;
        },
        __wbg_metaKey_bc5815fcb0499c6e: function(arg0) {
            const ret = arg0.metaKey;
            return ret;
        },
        __wbg_moveTo_c2f1e5c318711b39: function(arg0, arg1, arg2) {
            arg0.moveTo(arg1, arg2);
        },
        __wbg_name_45641c2837d6de27: function(arg0, arg1) {
            const ret = arg1.name;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_navigator_0bb4cc8e97bde3e4: function(arg0) {
            const ret = arg0.navigator;
            return ret;
        },
        __wbg_new_22402edc459c2966: function() { return handleError(function (arg0, arg1) {
            const ret = new Worker(getStringFromWasm0(arg0, arg1));
            return ret;
        }, arguments); },
        __wbg_new_48072159d497f36b: function() {
            const ret = new Image();
            return ret;
        },
        __wbg_new_911857773f6b0557: function(arg0, arg1) {
            const ret = new Path2D(getStringFromWasm0(arg0, arg1));
            return ret;
        },
        __wbg_new_f6249db211d0c8a6: function() { return handleError(function (arg0, arg1) {
            const ret = new SpeechSynthesisUtterance(getStringFromWasm0(arg0, arg1));
            return ret;
        }, arguments); },
        __wbg_now_75532d8f3cd75cb5: function() {
            const ret = Date.now();
            return ret;
        },
        __wbg_now_7ecdd223c4ec84ed: function() {
            const ret = performance.now();
            return ret;
        },
        __wbg_opacity_8b920abdf57a0f87: function(arg0, arg1) {
            const ret = arg1.opacity;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_parse_6e005c5f9af074cf: function(arg0, arg1) {
            const ret = JSON.parse(getStringFromWasm0(arg0, arg1));
            return ret;
        },
        __wbg_picture_5a3e6e1f967ae945: function(arg0, arg1, arg2) {
            const ret = picture(getStringFromWasm0(arg0, arg1), arg2 !== 0);
            return ret;
        },
        __wbg_pixelStorei_d2adca833ab9204c: function(arg0, arg1, arg2) {
            arg0.pixelStorei(arg1 >>> 0, arg2);
        },
        __wbg_pointerId_d8b3ed1307ec481b: function(arg0) {
            const ret = arg0.pointerId;
            return ret;
        },
        __wbg_pointerType_52802944cc74ce99: function(arg0, arg1) {
            const ret = arg1.pointerType;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_postMessage_0158a4937675a107: function(arg0, arg1) {
            arg0.postMessage(arg1);
        },
        __wbg_preventDefault_6ac3bc2e7c2322ba: function(arg0) {
            arg0.preventDefault();
        },
        __wbg_quadraticCurveTo_bdc5133e4fd5f2f7: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.quadraticCurveTo(arg1, arg2, arg3, arg4);
        },
        __wbg_querySelectorAll_143cfda81cb2f4f3: function(arg0, arg1, arg2) {
            const ret = arg0.querySelectorAll(getStringFromWasm0(arg1, arg2));
            return ret;
        },
        __wbg_querySelector_887be64fd0eb88bf: function(arg0, arg1, arg2) {
            const ret = arg0.querySelector(getStringFromWasm0(arg1, arg2));
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_querySelector_d84a62900d2e5ac5: function(arg0, arg1) {
            const ret = document.querySelector(getStringFromWasm0(arg0, arg1));
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_random_4d6b40dd1c09b972: function() {
            const ret = Math.random();
            return ret;
        },
        __wbg_rect_3f1aec65585517b7: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.rect(arg1, arg2, arg3, arg4);
        },
        __wbg_reload_fa0e33e989fcddae: function(arg0) {
            arg0.reload();
        },
        __wbg_removeAttribute_fef9f3db03d18db7: function(arg0, arg1, arg2) {
            arg0.removeAttribute(getStringFromWasm0(arg1, arg2));
        },
        __wbg_remove_8ded342a13585688: function(arg0) {
            arg0.remove();
        },
        __wbg_renderbufferStorage_99cd5205e6e66deb: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.renderbufferStorage(arg1 >>> 0, arg2 >>> 0, arg3, arg4);
        },
        __wbg_replaceState_663476928b0f4924: function() { return handleError(function (arg0, arg1, arg2, arg3, arg4) {
            history.replaceState(arg0, getStringFromWasm0(arg1, arg2), getStringFromWasm0(arg3, arg4));
        }, arguments); },
        __wbg_requestAnimationFrame_bc946581bd7aa5cf: function(arg0) {
            requestAnimationFrame(arg0);
        },
        __wbg_restore_d241c61d953b0a0c: function(arg0) {
            arg0.restore();
        },
        __wbg_resume_10d6772a03c22dee: function(arg0) {
            arg0.resume();
        },
        __wbg_rotate_92081c0013a47ffa: function(arg0, arg1) {
            arg0.rotate(arg1);
        },
        __wbg_roundRect_88cc12044fffc971: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.roundRect(arg1, arg2, arg3, arg4, arg5);
        },
        __wbg_save_79001aeb8f7ef2a3: function(arg0) {
            arg0.save();
        },
        __wbg_scale_339796b6adb0ada6: function(arg0, arg1, arg2) {
            arg0.scale(arg1, arg2);
        },
        __wbg_scrollHeight_aaa3169bdf995780: function(arg0) {
            const ret = arg0.scrollHeight;
            return ret;
        },
        __wbg_scrollTop_765b31e4c6df8a20: function(arg0) {
            const ret = arg0.scrollTop;
            return ret;
        },
        __wbg_search_ff889a79196f4a1b: function(arg0, arg1) {
            const ret = arg1.search;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_select_59308948386eb161: function(arg0) {
            arg0.select();
        },
        __wbg_selectionEnd_8dccc6a1fff06bf4: function(arg0) {
            const ret = arg0.selectionEnd;
            return ret;
        },
        __wbg_selectionStart_ce0c90f390ed854a: function(arg0) {
            const ret = arg0.selectionStart;
            return ret;
        },
        __wbg_setAttribute_85a3e0cd5548dbd2: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.setAttribute(getStringFromWasm0(arg1, arg2), getStringFromWasm0(arg3, arg4));
        },
        __wbg_setItem_70dc47498499aaaa: function() { return handleError(function (arg0, arg1, arg2, arg3) {
            localStorage.setItem(getStringFromWasm0(arg0, arg1), getStringFromWasm0(arg2, arg3));
        }, arguments); },
        __wbg_setLineDash_dd9f6c91b6d285a1: function(arg0, arg1, arg2) {
            var v0 = getArrayF64FromWasm0(arg1, arg2).slice();
            wasm.__wbindgen_export3(arg1, arg2 * 8, 8);
            arg0.setLineDash(v0);
        },
        __wbg_setPointerCapture_bc0293d857e55826: function(arg0, arg1) {
            arg0.setPointerCapture(arg1);
        },
        __wbg_setProperty_f60a48cb584a29b2: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.setProperty(getStringFromWasm0(arg1, arg2), getStringFromWasm0(arg3, arg4));
        },
        __wbg_setSelectionRange_6570bfe4ca2c2d72: function(arg0, arg1, arg2) {
            arg0.setSelectionRange(arg1 >>> 0, arg2 >>> 0);
        },
        __wbg_setTimeout_a9df949aba2e870a: function(arg0, arg1) {
            setTimeout(arg0, arg1);
        },
        __wbg_setTransform_38664f009c27485d: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6) {
            arg0.setTransform(arg1, arg2, arg3, arg4, arg5, arg6);
        },
        __wbg_set_className_afea070fa09ea2c9: function(arg0, arg1, arg2) {
            arg0.className = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_fillStyle_436b473f94a811fe: function(arg0, arg1, arg2) {
            arg0.fillStyle = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_font_20581edc94e8f356: function(arg0, arg1, arg2) {
            arg0.font = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_globalAlpha_2c04af5e200d58c6: function(arg0, arg1) {
            arg0.globalAlpha = arg1;
        },
        __wbg_set_height_80f000dcd1312f11: function(arg0, arg1) {
            arg0.height = arg1 >>> 0;
        },
        __wbg_set_innerHTML_bb9f3d55c66e2409: function(arg0, arg1, arg2) {
            arg0.innerHTML = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_lang_44a482016c7ef619: function(arg0, arg1, arg2) {
            arg0.lang = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_lineCap_88ea175031ac3a98: function(arg0, arg1, arg2) {
            arg0.lineCap = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_lineJoin_a949e0cb1871f06e: function(arg0, arg1, arg2) {
            arg0.lineJoin = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_lineWidth_4629e85a1da2ac48: function(arg0, arg1) {
            arg0.lineWidth = arg1;
        },
        __wbg_set_onend_d26d9fad5e69fff7: function(arg0, arg1) {
            arg0.onend = arg1;
        },
        __wbg_set_onerror_d59c54b4a10c7b91: function(arg0, arg1) {
            arg0.onerror = arg1;
        },
        __wbg_set_onerror_f05e07594cf4d9e4: function(arg0, arg1) {
            arg0.onerror = arg1;
        },
        __wbg_set_onload_6d5a96c67ebf0029: function(arg0, arg1) {
            arg0.onload = arg1;
        },
        __wbg_set_onmessage_0551fb97e375736e: function(arg0, arg1) {
            arg0.onmessage = arg1;
        },
        __wbg_set_onstart_e23a504ae8ba4af7: function(arg0, arg1) {
            arg0.onstart = arg1;
        },
        __wbg_set_rate_e425a94f18f70568: function(arg0, arg1) {
            arg0.rate = arg1;
        },
        __wbg_set_scrollTop_bf8f53eff91d489f: function(arg0, arg1) {
            arg0.scrollTop = arg1;
        },
        __wbg_set_shadowBlur_42209c9015a6e91a: function(arg0, arg1) {
            arg0.shadowBlur = arg1;
        },
        __wbg_set_shadowColor_2b89910a6347a798: function(arg0, arg1, arg2) {
            arg0.shadowColor = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_shadowOffsetX_dd55bec396bb110b: function(arg0, arg1) {
            arg0.shadowOffsetX = arg1;
        },
        __wbg_set_shadowOffsetY_2a367f91a036f3a5: function(arg0, arg1) {
            arg0.shadowOffsetY = arg1;
        },
        __wbg_set_src_c29f629d01d8d800: function(arg0, arg1, arg2) {
            arg0.src = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_strokeStyle_edd18f46e82e550b: function(arg0, arg1, arg2) {
            arg0.strokeStyle = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_textAlign_11775ffface90e0d: function(arg0, arg1, arg2) {
            arg0.textAlign = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_textBaseline_edf661f6c26297a0: function(arg0, arg1, arg2) {
            arg0.textBaseline = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_textContent_8c50970f4cf53fbe: function(arg0, arg1, arg2) {
            arg0.textContent = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_value_55eefebcee088c24: function(arg0, arg1, arg2) {
            arg0.value = getStringFromWasm0(arg1, arg2);
        },
        __wbg_set_voice_7411920a32031f5b: function(arg0, arg1) {
            arg0.voice = arg1;
        },
        __wbg_set_width_54d4c90c271b2427: function(arg0, arg1) {
            arg0.width = arg1 >>> 0;
        },
        __wbg_shaderSource_5e07d7ebad390950: function(arg0, arg1, arg2, arg3) {
            arg0.shaderSource(arg1, getStringFromWasm0(arg2, arg3));
        },
        __wbg_shiftKey_8e54a2ac82965bc9: function(arg0) {
            const ret = arg0.shiftKey;
            return ret;
        },
        __wbg_speak_5b7a3bbfb07e392f: function(arg0, arg1) {
            arg0.speak(arg1);
        },
        __wbg_speechSynthesis_87cf3abea75aa21c: function(arg0) {
            const ret = arg0.speechSynthesis;
            return isLikeNone(ret) ? 0 : addToExternrefTable0(ret);
        },
        __wbg_static_accessor_WIN_0e97ea1b4bda71c9: function() {
            const ret = window;
            return ret;
        },
        __wbg_stopPropagation_0c2219e15ef8a748: function(arg0) {
            arg0.stopPropagation();
        },
        __wbg_stroke_43b2ce90774143d1: function(arg0) {
            arg0.stroke();
        },
        __wbg_stroke_6af03b0cd66c92ba: function(arg0, arg1) {
            arg0.stroke(arg1);
        },
        __wbg_style_9fee8630e5cb1cc5: function(arg0) {
            const ret = arg0.style;
            return ret;
        },
        __wbg_target_b747e9f66d622761: function(arg0) {
            const ret = arg0.target;
            return ret;
        },
        __wbg_terminate_a9397b5b84abbce9: function(arg0) {
            arg0.terminate();
        },
        __wbg_texImage2D_c4dcb78f17a30bd6: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6) {
            arg0.texImage2D(arg1 >>> 0, arg2, arg3 >>> 0, arg4 >>> 0, arg5 >>> 0, arg6);
        },
        __wbg_texParameteri_53fee8bcd31de8d7: function(arg0, arg1, arg2, arg3) {
            arg0.texParameteri(arg1 >>> 0, arg2 >>> 0, arg3);
        },
        __wbg_texStorage2D_18e608fb872fdb00: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.texStorage2D(arg1 >>> 0, arg2, arg3 >>> 0, arg4, arg5);
        },
        __wbg_texStorage3D_38dd74f88f9ea853: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6) {
            arg0.texStorage3D(arg1 >>> 0, arg2, arg3 >>> 0, arg4, arg5, arg6);
        },
        __wbg_texSubImage2D_3adcfe418b725612: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9, arg10) {
            arg0.texSubImage2D(arg1 >>> 0, arg2, arg3, arg4, arg5, arg6, arg7 >>> 0, arg8 >>> 0, getArrayU8FromWasm0(arg9, arg10));
        },
        __wbg_texSubImage2D_8d9bf21e6830cf86: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6, arg7, arg8, arg9, arg10) {
            arg0.texSubImage2D(arg1 >>> 0, arg2, arg3, arg4, arg5, arg6, arg7 >>> 0, arg8 >>> 0, getArrayF32FromWasm0(arg9, arg10));
        },
        __wbg_then_be8722c6f7dd492d: function(arg0, arg1, arg2) {
            arg0.then(arg1, arg2);
        },
        __wbg_toggle_98638ea89af7f55a: function(arg0, arg1, arg2, arg3) {
            const ret = arg0.toggle(getStringFromWasm0(arg1, arg2), arg3 !== 0);
            return ret;
        },
        __wbg_top_dd2ec5f6ac095ab4: function(arg0) {
            const ret = arg0.top;
            return ret;
        },
        __wbg_translate_9e1429aba3f01295: function(arg0, arg1, arg2) {
            arg0.translate(arg1, arg2);
        },
        __wbg_uniform1f_fac32920bca5aa5a: function(arg0, arg1, arg2) {
            arg0.uniform1f(arg1, arg2);
        },
        __wbg_uniform1i_2f89b9b3d4a787b7: function(arg0, arg1, arg2) {
            arg0.uniform1i(arg1, arg2);
        },
        __wbg_uniform2f_837eacbec62956b2: function(arg0, arg1, arg2, arg3) {
            arg0.uniform2f(arg1, arg2, arg3);
        },
        __wbg_uniform3f_97aa3506a4cd36a1: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.uniform3f(arg1, arg2, arg3, arg4);
        },
        __wbg_uniform4f_703f3e14e4f093ee: function(arg0, arg1, arg2, arg3, arg4, arg5) {
            arg0.uniform4f(arg1, arg2, arg3, arg4, arg5);
        },
        __wbg_uniform4fv_8eb99864be6f3521: function(arg0, arg1, arg2, arg3) {
            arg0.uniform4fv(arg1, getArrayF32FromWasm0(arg2, arg3));
        },
        __wbg_useProgram_622562458f864550: function(arg0, arg1) {
            arg0.useProgram(arg1);
        },
        __wbg_value_eaf3b0e1416955c2: function(arg0, arg1) {
            const ret = arg1.value;
            const ptr1 = passStringToWasm0(ret, wasm.__wbindgen_export, wasm.__wbindgen_export2);
            const len1 = WASM_VECTOR_LEN;
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 1, len1, true);
            getDataViewMemory0().setInt32((arg0 >>> 0) + 4 * 0, ptr1, true);
        },
        __wbg_vertexAttribDivisor_1096edc13b829a90: function(arg0, arg1, arg2) {
            arg0.vertexAttribDivisor(arg1 >>> 0, arg2 >>> 0);
        },
        __wbg_vertexAttribPointer_e66713b5568a1807: function(arg0, arg1, arg2, arg3, arg4, arg5, arg6) {
            arg0.vertexAttribPointer(arg1 >>> 0, arg2, arg3 >>> 0, arg4 !== 0, arg5, arg6);
        },
        __wbg_viewport_9b8976e102ec7253: function(arg0, arg1, arg2, arg3, arg4) {
            arg0.viewport(arg1, arg2, arg3, arg4);
        },
        __wbg_width_2c22d649c0232677: function(arg0) {
            const ret = arg0.width;
            return ret;
        },
        __wbg_width_7661f055d0d01fa7: function(arg0) {
            const ret = arg0.width;
            return ret;
        },
        __wbg_writeText_d6c58090cf90c86d: function() { return handleError(function (arg0, arg1) {
            const ret = navigator.clipboard.writeText(getStringFromWasm0(arg0, arg1));
            return ret;
        }, arguments); },
        __wbindgen_generic_0000000000000001: function(arg0, arg1) {
            // Cast intrinsic for `Closure(Closure { owned: true, function: Function { arguments: [Externref], shim_idx: 29, ret: Unit, inner_ret: Some(Unit) }, mutable: true }) -> Externref`.
            const ret = makeMutClosure(arg0, arg1, __wasm_bindgen_func_elem_564);
            return ret;
        },
        __wbindgen_generic_0000000000000002: function(arg0, arg1) {
            // Cast intrinsic for `Closure(Closure { owned: true, function: Function { arguments: [F64], shim_idx: 31, ret: Unit, inner_ret: Some(Unit) }, mutable: true }) -> Externref`.
            const ret = makeMutClosure(arg0, arg1, __wasm_bindgen_func_elem_566);
            return ret;
        },
        __wbindgen_generic_0000000000000003: function(arg0, arg1) {
            // Cast intrinsic for `Closure(Closure { owned: true, function: Function { arguments: [], shim_idx: 6, ret: Unit, inner_ret: Some(Unit) }, mutable: true }) -> Externref`.
            const ret = makeMutClosure(arg0, arg1, __wasm_bindgen_func_elem_567);
            return ret;
        },
        __wbindgen_generic_0000000000000004: function(arg0, arg1) {
            // Cast intrinsic for `Ref(String) -> Externref`.
            const ret = getStringFromWasm0(arg0, arg1);
            return ret;
        },
        __wbindgen_init_externref_table: function() {
            const table = wasm.__wbindgen_externrefs;
            table.set(0, undefined);
            table.set(1024, undefined);
            table.set(1025, null);
            table.set(1026, true);
            table.set(1027, false);
        },
    };
    return {
        __proto__: null,
        "./inkwork_bg.js": import0,
    };
}

function __wasm_bindgen_func_elem_567(arg0, arg1) {
    wasm.__wasm_bindgen_func_elem_567(arg0, arg1);
}

function __wasm_bindgen_func_elem_564(arg0, arg1, arg2) {
    wasm.__wasm_bindgen_func_elem_564(arg0, arg1, arg2);
}

function __wasm_bindgen_func_elem_566(arg0, arg1, arg2) {
    wasm.__wasm_bindgen_func_elem_566(arg0, arg1, arg2);
}

function addToExternrefTable0(obj) {
    const idx = wasm.__wbindgen_export4();
    wasm.__wbindgen_externrefs.set(idx, obj);
    return idx;
}

const CLOSURE_DTORS = (typeof FinalizationRegistry === 'undefined')
    ? { register: () => {}, unregister: () => {} }
    : new FinalizationRegistry(state => wasm.__wbindgen_export6(state.a, state.b));

function getArrayF32FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getFloat32ArrayMemory0().subarray(ptr / 4, ptr / 4 + len);
}

function getArrayF64FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getFloat64ArrayMemory0().subarray(ptr / 8, ptr / 8 + len);
}

function getArrayU32FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getUint32ArrayMemory0().subarray(ptr / 4, ptr / 4 + len);
}

function getArrayU8FromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return getUint8ArrayMemory0().subarray(ptr / 1, ptr / 1 + len);
}

let cachedDataViewMemory0 = null;
function getDataViewMemory0() {
    if (cachedDataViewMemory0 === null || cachedDataViewMemory0.buffer.detached === true || (cachedDataViewMemory0.buffer.detached === undefined && cachedDataViewMemory0.buffer !== wasm.memory.buffer)) {
        cachedDataViewMemory0 = new DataView(wasm.memory.buffer);
    }
    return cachedDataViewMemory0;
}

let cachedFloat32ArrayMemory0 = null;
function getFloat32ArrayMemory0() {
    if (cachedFloat32ArrayMemory0 === null || cachedFloat32ArrayMemory0.byteLength === 0) {
        cachedFloat32ArrayMemory0 = new Float32Array(wasm.memory.buffer);
    }
    return cachedFloat32ArrayMemory0;
}

let cachedFloat64ArrayMemory0 = null;
function getFloat64ArrayMemory0() {
    if (cachedFloat64ArrayMemory0 === null || cachedFloat64ArrayMemory0.byteLength === 0) {
        cachedFloat64ArrayMemory0 = new Float64Array(wasm.memory.buffer);
    }
    return cachedFloat64ArrayMemory0;
}

function getStringFromWasm0(ptr, len) {
    ptr = ptr >>> 0;
    return decodeText(getUint8ArrayMemory0().subarray(ptr, ptr + len));
}

let cachedUint32ArrayMemory0 = null;
function getUint32ArrayMemory0() {
    if (cachedUint32ArrayMemory0 === null || cachedUint32ArrayMemory0.byteLength === 0) {
        cachedUint32ArrayMemory0 = new Uint32Array(wasm.memory.buffer);
    }
    return cachedUint32ArrayMemory0;
}

let cachedUint8ArrayMemory0 = null;
function getUint8ArrayMemory0() {
    if (cachedUint8ArrayMemory0 === null || cachedUint8ArrayMemory0.byteLength === 0) {
        cachedUint8ArrayMemory0 = new Uint8Array(wasm.memory.buffer);
    }
    return cachedUint8ArrayMemory0;
}

function handleError(f, args) {
    try {
        return f.apply(this, args);
    } catch (e) {
        const idx = addToExternrefTable0(e);
        wasm.__wbindgen_export5(idx);
    }
}

function isLikeNone(x) {
    return x === undefined || x === null;
}

function makeMutClosure(arg0, arg1, f) {
    const state = { a: arg0, b: arg1, cnt: 1 };
    const real = (...args) => {

        // First up with a closure we increment the internal reference
        // count. This ensures that the Rust closure environment won't
        // be deallocated while we're invoking it.
        state.cnt++;
        const a = state.a;
        state.a = 0;
        try {
            return f(a, state.b, ...args);
        } finally {
            state.a = a;
            real._wbg_cb_unref();
        }
    };
    real._wbg_cb_unref = () => {
        if (--state.cnt === 0) {
            wasm.__wbindgen_export6(state.a, state.b);
            state.a = 0;
            CLOSURE_DTORS.unregister(state);
        }
    };
    CLOSURE_DTORS.register(real, state, state);
    return real;
}

function passStringToWasm0(arg, malloc, realloc) {
    if (realloc === undefined) {
        const buf = cachedTextEncoder.encode(arg);
        const ptr = malloc(buf.length, 1) >>> 0;
        getUint8ArrayMemory0().subarray(ptr, ptr + buf.length).set(buf);
        WASM_VECTOR_LEN = buf.length;
        return ptr;
    }

    let len = arg.length;
    let ptr = malloc(len, 1) >>> 0;

    const mem = getUint8ArrayMemory0();

    let offset = 0;

    for (; offset < len; offset++) {
        const code = arg.charCodeAt(offset);
        if (code > 0x7F) break;
        mem[ptr + offset] = code;
    }
    if (offset !== len) {
        if (offset !== 0) {
            arg = arg.slice(offset);
        }
        ptr = realloc(ptr, len, len = offset + arg.length * 3, 1) >>> 0;
        const view = getUint8ArrayMemory0().subarray(ptr + offset, ptr + len);
        const ret = cachedTextEncoder.encodeInto(arg, view);

        offset += ret.written;
        ptr = realloc(ptr, len, offset, 1) >>> 0;
    }

    WASM_VECTOR_LEN = offset;
    return ptr;
}

let cachedTextDecoder = new TextDecoder('utf-8', { ignoreBOM: true });
cachedTextDecoder.decode();
const MAX_SAFARI_DECODE_BYTES = 2146435072;
let numBytesDecoded = 0;
function decodeText(bytes) {
    numBytesDecoded += bytes.length;
    if (numBytesDecoded >= MAX_SAFARI_DECODE_BYTES) {
        cachedTextDecoder = new TextDecoder('utf-8', { ignoreBOM: true });
        cachedTextDecoder.decode();
        numBytesDecoded = bytes.length;
    }
    return cachedTextDecoder.decode(bytes);
}

const cachedTextEncoder = new TextEncoder();

if (!('encodeInto' in cachedTextEncoder)) {
    cachedTextEncoder.encodeInto = function (arg, view) {
        const buf = cachedTextEncoder.encode(arg);
        view.set(buf);
        return {
            read: arg.length,
            written: buf.length
        };
    };
}

let WASM_VECTOR_LEN = 0;

let wasmModule, wasmInstance, wasm;
function __wbg_finalize_init(instance, module) {
    wasmInstance = instance;
    wasm = instance.exports;
    wasmModule = module;
    cachedDataViewMemory0 = null;
    cachedFloat32ArrayMemory0 = null;
    cachedFloat64ArrayMemory0 = null;
    cachedUint32ArrayMemory0 = null;
    cachedUint8ArrayMemory0 = null;
    wasm.__wbindgen_start();
    return wasm;
}

async function __wbg_load(module, imports) {
    if (typeof Response === 'function' && module instanceof Response) {
        if (!module.ok) {
            throw new Error(`failed to fetch Wasm: ${module.status} ${module.statusText} fetching '${module.url}'`);
        }

        if (typeof WebAssembly.instantiateStreaming === 'function') {
            try {
                return await WebAssembly.instantiateStreaming(module, imports);
            } catch (e) {
                const validResponse = expectedResponseType(module.type);

                if (validResponse && module.headers.get('Content-Type') !== 'application/wasm') {
                    console.warn("`WebAssembly.instantiateStreaming` failed because your server does not serve Wasm with `application/wasm` MIME type. Falling back to `WebAssembly.instantiate` which is slower. Original error:\n", e);

                } else { throw e; }
            }
        }

        const bytes = await module.arrayBuffer();
        return await WebAssembly.instantiate(bytes, imports);
    } else {
        const instance = await WebAssembly.instantiate(module, imports);

        if (instance instanceof WebAssembly.Instance) {
            return { instance, module };
        } else {
            return instance;
        }
    }

    function expectedResponseType(type) {
        switch (type) {
            case 'basic': case 'cors': case 'default': return true;
        }
        return false;
    }
}

function initSync(module) {
    if (wasm !== undefined) return wasm;


    if (module !== undefined) {
        if (Object.getPrototypeOf(module) === Object.prototype) {
            ({module} = module)
        } else {
            console.warn('using deprecated parameters for `initSync()`; pass a single object instead')
        }
    }

    const imports = __wbg_get_imports();
    if (!(module instanceof WebAssembly.Module)) {
        module = new WebAssembly.Module(module);
    }
    const instance = new WebAssembly.Instance(module, imports);
    return __wbg_finalize_init(instance, module);
}

let __wbg_init_promise;
async function __wbg_init(module_or_path) {
    if (wasm !== undefined) return wasm;
    if (__wbg_init_promise === undefined) {
        __wbg_init_promise = __wbg_init_once(module_or_path);
        __wbg_init_promise.catch(() => { __wbg_init_promise = undefined; });
    }
    return __wbg_init_promise;
}

async function __wbg_init_once(module_or_path) {

    if (module_or_path !== undefined) {
        if (Object.getPrototypeOf(module_or_path) === Object.prototype) {
            ({module_or_path} = module_or_path)
        } else {
            console.warn('using deprecated parameters for the initialization function; pass a single object instead')
        }
    }

    if (module_or_path === undefined) {
        module_or_path = new URL('inkwork_bg.wasm', import.meta.url);
    }
    const imports = __wbg_get_imports();

    if (typeof module_or_path === 'string' || (typeof Request === 'function' && module_or_path instanceof Request) || (typeof URL === 'function' && module_or_path instanceof URL)) {
        module_or_path = fetch(module_or_path);
    }

    const { instance, module } = await __wbg_load(await module_or_path, imports);

    return __wbg_finalize_init(instance, module);
}

export { initSync, __wbg_init as default };
