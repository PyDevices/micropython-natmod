// SPDX-License-Identifier: MIT

#if !MICROPY_ENABLE_DYNRUNTIME
static const mp_rom_map_elem_t import_check_module_globals_table[] = {
    { MP_ROM_QSTR(MP_QSTR_answer), MP_ROM_INT(42) },
};
#endif

static inline const char *check_import(void) {
    mp_obj_t allowed = mp_import_name(MP_QSTR_natmod_import_probe, mp_const_none, MP_OBJ_NEW_SMALL_INT(0));
    return allowed == mp_const_true ? NULL : "import_check.mpy rejected by probe";
}
#define NATMOD_IMPORT_CHECK check_import
#include "natmod_init.c"
