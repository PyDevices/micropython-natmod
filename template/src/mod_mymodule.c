// SPDX-FileCopyrightText: 2026 Brad Barnett
//
// SPDX-License-Identifier: MIT
//
// mymodule: replace double() with your module's functions.

static mp_obj_t mymodule_double(mp_obj_t x) {
    return mp_obj_new_int(2 * mp_obj_get_int(x));
}
static MP_DEFINE_CONST_FUN_OBJ_1(mymodule_double_obj, mymodule_double);

// MicroPython calls this once, on import. Store each name the module has.
mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    MP_DYNRUNTIME_INIT_ENTRY
    mp_store_global(MP_QSTR_double, MP_OBJ_FROM_PTR(&mymodule_double_obj));
    MP_DYNRUNTIME_INIT_EXIT
}
