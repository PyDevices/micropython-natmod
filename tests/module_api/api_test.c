// SPDX-FileCopyrightText: 2026 Brad Barnett
//
// SPDX-License-Identifier: MIT
//
// A native module that publishes a table with module_api.h and then looks
// itself up through it, as another module would.

#include "module_api.h"

#define API_TEST_VERSION (1)

typedef struct {
    module_api_head_t head;
    mp_int_t (*add)(mp_int_t a, mp_int_t b);
} api_test_api_t;

static mp_int_t api_test_add(mp_int_t a, mp_int_t b) {
    return a + b;
}

// Filled in by mpy_init: a native module's data holds no relocated pointers.
api_test_api_t api_test_api;

// add(a, b), called through the table found by import.
static mp_obj_t api_test_call(mp_obj_t a, mp_obj_t b) {
    const api_test_api_t *api = module_api_require(MP_QSTR_api_test, API_TEST_VERSION, sizeof(api_test_api_t));
    return mp_obj_new_int(api->add(mp_obj_get_int(a), mp_obj_get_int(b)));
}
static MP_DEFINE_CONST_FUN_OBJ_2(api_test_call_obj, api_test_call);

// The same lookup, asking for a version the table isn't.
static mp_obj_t api_test_wrong_version(void) {
    module_api_require(MP_QSTR_api_test, API_TEST_VERSION + 1, sizeof(api_test_api_t));
    return mp_const_none;
}
static MP_DEFINE_CONST_FUN_OBJ_0(api_test_wrong_version_obj, api_test_wrong_version);

mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    MP_DYNRUNTIME_INIT_ENTRY

    api_test_api.head = (module_api_head_t)MODULE_API_HEAD(api_test_api_t, API_TEST_VERSION);
    api_test_api.add = api_test_add;
    mp_store_global(MP_QSTR__api, mp_obj_new_bytearray_by_ref(sizeof(api_test_api), &api_test_api));
    mp_store_global(MP_QSTR_call, MP_OBJ_FROM_PTR(&api_test_call_obj));
    mp_store_global(MP_QSTR_wrong_version, MP_OBJ_FROM_PTR(&api_test_wrong_version_obj));
    // Named here so the build collects the qstr module_api.h raises with.
    (void)MP_QSTR_ImportError;

    MP_DYNRUNTIME_INIT_EXIT
}
