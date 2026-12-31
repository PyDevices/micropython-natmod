// SPDX-FileCopyrightText: 2026 Brad Barnett
//
// SPDX-License-Identifier: MIT
//
// A native module with one function, add(a, b), and one type, Counter.
// The kit's natmod_prefix.h is included for you and brings in dynruntime.h.

static mp_obj_t hello_add(mp_obj_t a, mp_obj_t b) {
    return mp_obj_new_int(mp_obj_get_int(a) + mp_obj_get_int(b));
}
static MP_DEFINE_CONST_FUN_OBJ_2(hello_add_obj, hello_add);

typedef struct {
    mp_obj_base_t base;
    mp_int_t count;
} hello_counter_obj_t;

// Filled in by mpy_init, so neither is static or initialized here.
mp_obj_full_type_t hello_counter_type;
mp_map_elem_t hello_counter_locals_table[1];
static MP_DEFINE_CONST_DICT(hello_counter_locals, hello_counter_locals_table);

// Counter(start)
static mp_obj_t hello_counter_make_new(const mp_obj_type_t *type, size_t n_args, size_t n_kw, const mp_obj_t *args) {
    mp_arg_check_num(n_args, n_kw, 1, 1, false);
    hello_counter_obj_t *self = mp_obj_malloc(hello_counter_obj_t, type);
    self->count = mp_obj_get_int(args[0]);
    return MP_OBJ_FROM_PTR(self);
}

// Counter.step(): add one and return the new count.
static mp_obj_t hello_counter_step(mp_obj_t self_in) {
    hello_counter_obj_t *self = MP_OBJ_TO_PTR(self_in);
    return mp_obj_new_int(++self->count);
}
static MP_DEFINE_CONST_FUN_OBJ_1(hello_counter_step_obj, hello_counter_step);

// MicroPython calls this once, on import.
mp_obj_t mpy_init(mp_obj_fun_bc_t *self, size_t n_args, size_t n_kw, mp_obj_t *args) {
    MP_DYNRUNTIME_INIT_ENTRY

    mp_store_global(MP_QSTR_add, MP_OBJ_FROM_PTR(&hello_add_obj));

    hello_counter_type.base.type = &mp_type_type;
    hello_counter_type.flags = MP_TYPE_FLAG_NONE;
    hello_counter_type.name = MP_QSTR_Counter;
    MP_OBJ_TYPE_SET_SLOT(&hello_counter_type, make_new, hello_counter_make_new, 0);
    hello_counter_locals_table[0] = (mp_map_elem_t) {
        MP_OBJ_NEW_QSTR(MP_QSTR_step), MP_OBJ_FROM_PTR(&hello_counter_step_obj)
    };
    MP_OBJ_TYPE_SET_SLOT(&hello_counter_type, locals_dict, (void *)&hello_counter_locals, 1);
    mp_store_global(MP_QSTR_Counter, MP_OBJ_FROM_PTR(&hello_counter_type));

    MP_DYNRUNTIME_INIT_EXIT
}
