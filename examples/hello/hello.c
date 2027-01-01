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

// The kit reads these tables to generate storage and fill it in at import.
#if !MICROPY_ENABLE_DYNRUNTIME
static const mp_rom_map_elem_t hello_counter_locals_table[] = {
    { MP_ROM_QSTR(MP_QSTR_step), MP_ROM_PTR(&hello_counter_step_obj) },
};
static MP_DEFINE_CONST_DICT(hello_counter_locals, hello_counter_locals_table);
MP_DEFINE_CONST_OBJ_TYPE(
    hello_counter_type,
    MP_QSTR_Counter,
    MP_TYPE_FLAG_NONE,
    make_new, hello_counter_make_new,
    locals_dict, &hello_counter_locals
);

static const mp_rom_map_elem_t hello_module_globals_table[] = {
    { MP_ROM_QSTR(MP_QSTR_add), MP_ROM_PTR(&hello_add_obj) },
    { MP_ROM_QSTR(MP_QSTR_Counter), MP_ROM_PTR(&hello_counter_type) },
};
#else
#include "natmod_init.c"
#endif
